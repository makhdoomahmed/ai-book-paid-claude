# ADR-002: RAG Chunking & Re-Ranking Strategy

**Status**: Accepted
**Date**: 2026-01-03
**Review Date**: 2026-04-03

---

## Context

Module 1 content must be indexed into Qdrant for RAG-powered chatbot retrieval. Chunking strategy directly impacts:
- **Retrieval accuracy**: Smaller chunks = more precise matches but more vectors (quota pressure); larger chunks = fewer vectors but less precision
- **Citation quality**: Citations must map to exact textbook locations (Constitution I: Content Grounding requires `[Chapter X, Section Y.Z, lines NN–MM]`)
- **Latency**: Re-ranking adds latency; trade-off between accuracy and speed (Constitution: Performance SLO <500ms p95)
- **Free-tier quotas**: Qdrant free tier supports ~1M vectors; Module 1 estimate = 200–400 vectors (safe margin)

**Constraints**:
- Spec requires 512–1024 tokens/chunk (fixed range from clarification Q3)
- Citation format must be human-readable and traceable
- Re-ranking must preserve citation accuracy (cannot lose source references)
- Free-tier latency constraints: vector search <200ms

---

## Decision

**Chunk Size: 768 tokens (mid-range of 512–1024); Overlap: 128 tokens; Re-Ranking: Initial top-k=8 → MMR re-rank to k=4**

**Implementation**:
1. **Chunking**: Split chapters at H2 headings; merge smaller sections if <512 tokens; split large sections (>1024) on sentence boundaries to maintain coherence
2. **Token Count**: Use `tiktoken` encoder (`cl100k_base` for OpenAI models) to verify chunk size
3. **Metadata Payload**:
   ```json
   {
     "id": "chunk-001-001-003-001",
     "content": "...",  // 768 tokens
     "metadata": {
       "module": 1,
       "chapter": 1,
       "section": "1.3",
       "heading": "ROS 2 as Nervous System",
       "line_range": [45, 67],
       "citation": "[Chapter 1, Section 1.3, lines 45–67]",
       "concepts": ["ros2-positioning", "distributed-systems"],
       "language": "en",
       "book_version": "1.0.0",
       "content_hash": "sha256:abc123..."  // for versioning
     },
     "embedding": [...1536 dims...]  // OpenAI text-embedding-3-small
   }
   ```
4. **Re-Ranking**: Retrieve top-8 via cosine similarity; apply MMR (Maximal Marginal Relevance) to reduce redundancy; return top-4 to context window
5. **Citation Enforcement**: Each returned chunk includes metadata; chatbot response must cite source using `[Chapter X, Section Y.Z, lines NN–MM]` format

**Rationale**:
- 768 tokens balances precision (smaller chunks) with vector quota efficiency (fewer vectors)
- 128-token overlap preserves semantic coherence at chunk boundaries
- Top-k=8 → MMR re-rank=4 reduces redundancy without sacrificing diversity
- Metadata payload enables both citation generation and content-level filtering (per-concept searches)
- Content hash enables idempotent re-indexing and rollback (if book updated)

---

## Consequences

**Positive**:
- Chunk size aligns with typical LLM context windows (4K–8K token limits)
- 200–400 vectors for Module 1 = ~40% of free-tier quota (safe margin for growth)
- Citation accuracy: exact line ranges match textbook source
- MMR re-ranking reduces near-duplicate results (common with overlapping chunks)
- Metadata filtering enables concept-level search refinement (e.g., "show only ROS 2 topics examples")
- Content versioning via hash enables clean rollback if book updated

**Negative**:
- Overlap (128 tokens) slightly increases vector count (~5–10% overhead)
- Re-ranking adds latency (~50ms; acceptable within 500ms p95 budget)
- Manual fine-tuning required if content structure changes (e.g., chapters get longer)
- Line range tracking requires coordination between authoring and indexing pipeline (process overhead)

**Risk**: If book chapters significantly grow (>20% increase), re-chunking required. Mitigation: monitor average chunk token count quarterly; re-chunk if drift >10%.

---

## Alternatives Considered

### Alt A: Semantic Chunking (No Fixed Token Size)
- **Approach**: Use sentence segmentation + semantic similarity to auto-detect chunk boundaries
- **Pros**: Optimal chunk coherence; no manual heading-based tuning
- **Cons**: Non-deterministic (varies with model); harder to maintain consistent line ranges; higher latency (ML inference per chapter)
- **Rejected**: Too complex for MVP; adds dependency on external chunking library; citation accuracy at risk

### Alt B: Larger Chunks (1024 tokens)
- **Approach**: Merge more sections; reduce overlap to 64 tokens
- **Pros**: Fewer vectors (quota savings); faster re-ranking
- **Cons**: Less precise matches; longer context windows (may hit LLM limits); harder to cite specific sections
- **Rejected**: Hurts citation granularity; violates "grounding" principle

### Alt C: Sliding Window Chunking (No Heading Boundaries)
- **Approach**: Fixed 768-token chunks with 128-token stride, regardless of content structure
- **Pros**: Fully deterministic; no manual tuning
- **Cons**: Chunks may split sentences mid-way (poor readability); section metadata less accurate
- **Rejected**: Violates pedagogical coherence; citations become ambiguous

### Alt D: No Re-Ranking (Direct Top-k=4)
- **Approach**: Skip MMR; return top-4 most similar vectors directly
- **Pros**: Simplest; saves ~50ms latency
- **Cons**: May return near-duplicates (e.g., overlapping chunks of same section); lower result diversity
- **Rejected**: Worse UX; learned from RAG literature that MMR significantly improves ranking

---

## References

- **Spec**: `specs/001-ros2-fundamentals/spec.md` — Success Criteria: SC-006 ("90% RAG accuracy"), RR-001 ("512–1024 tokens")
- **Plan**: `specs/001-ros2-fundamentals/plan.md` — Design & Data Model section; Performance Goals; Testing Strategy
- **Constitution**: Articles I (Content Grounding), V (Performance), VIII (Observability)
- **External**: Qdrant Best Practices: https://qdrant.tech/documentation/concepts/vectors/; MMR paper: https://arxiv.org/abs/2211.13892

---

## Implementation Notes

1. **Chunking Script** (`scripts/index-content.py`):
   ```python
   from tiktoken import get_encoding
   import re

   enc = get_encoding("cl100k_base")

   def chunk_chapter(mdx_content, max_tokens=1024, min_tokens=512):
       sections = re.split(r'^## ', mdx_content, flags=re.MULTILINE)
       chunks = []
       for section in sections:
           tokens = enc.encode(section)
           if len(tokens) <= max_tokens:
               chunks.append((section, len(tokens)))
           else:
               # Split on sentences
               sentences = re.split(r'(?<=[.!?])\s+', section)
               current_chunk = ""
               for sent in sentences:
                   if len(enc.encode(current_chunk + sent)) <= max_tokens:
                       current_chunk += sent + " "
                   else:
                       chunks.append((current_chunk, len(enc.encode(current_chunk))))
                       current_chunk = sent + " "
               if current_chunk:
                   chunks.append((current_chunk, len(enc.encode(current_chunk))))
       return chunks
   ```

2. **Metadata Extraction** (in indexing pipeline):
   - Parse YAML frontmatter: `module`, `chapter` from filename
   - Extract section heading from `## Section Title` (H2)
   - Track line numbers (line_range) during parsing
   - Generate citation: `f"[Chapter {chapter}, Section {section}, lines {start}–{end}]"`
   - Compute content_hash: `hashlib.sha256(content.encode()).hexdigest()`

3. **Re-Ranking Implementation** (in RAG retriever):
   ```python
   from qdrant_client.models import PointStruct

   async def retrieve_and_rerank(query: str, k_initial=8, k_final=4):
       # Step 1: Initial vector search
       query_embedding = await embed(query)
       results = qdrant.search(
           collection_name="ros2_module1_en",
           query_vector=query_embedding,
           limit=k_initial,
           score_threshold=0.35  # Align with refusal threshold (ADR-005)
       )

       # Step 2: MMR re-ranking
       reranked = mmr_rerank(results, query_embedding, k_final)
       return reranked
   ```

4. **Validation in CI/CD**:
   - Script: `scripts/validate-chunks.py` checks all chunks are 512–1024 tokens
   - Fail if any chunk out of range; report violations
   - Log chunk count and average token size

5. **Citation Verification**:
   - Add test: For each chunk in Qdrant, verify metadata.citation format matches regex `\[Chapter \d+, Section [\d.]+, lines \d+–\d+\]`
   - Fail if malformed or missing

---

## Sunset/Review

**Next Review**: 2026-04-03 (3 months)
**Conditions to Revisit**:
- Qdrant retrieval accuracy drops below 90% (investigate chunking impact)
- Average chunk size drift >10% (drift > ±77 tokens)
- User feedback: chunks too large/small for citations
- New content structure (Modules 2+) requires re-tuning

---

## Acceptance Criteria

- ✅ All chapters chunked: 512–1024 tokens per chunk (validated via script)
- ✅ All chunks indexed into Qdrant with metadata (module, chapter, section, line_range, citation)
- ✅ Re-ranking (MMR) implemented in retrieval service
- ✅ RAG accuracy test: 90% of top-5 results relevant for 20+ known queries
- ✅ Citations generated correctly: `[Chapter X, Section Y.Z, lines NN–MM]` format
- ✅ Latency test: <500ms p95 for full retrieve + re-rank pipeline
