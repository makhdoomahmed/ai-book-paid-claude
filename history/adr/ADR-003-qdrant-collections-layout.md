# ADR-003: Qdrant Collections Layout & Versioning Strategy

**Status**: Accepted
**Date**: 2026-01-03
**Review Date**: 2026-04-03

---

## Context

Module 1 content will be indexed into Qdrant Cloud (free tier). Collection organization impacts:
- **Data isolation**: Separate collections enable independent versioning, rollback, and multi-language support (Constitution VII: i18n ready)
- **Query performance**: Filtering within a single collection vs. querying separate collections; Qdrant supports metadata filtering efficiently
- **Cost**: Free tier quota is shared across all collections; total vector limit ~1M
- **Scalability**: Future modules (2, 3, 4) and language variants (English, Urdu, Hindi) need clean isolation
- **Release management**: Book version updates (1.0.0 → 1.0.1) may require re-indexing; versioning strategy must enable clean rollback

**Constraints**:
- Qdrant free tier: up to ~1M vectors across all collections
- Module 1 estimate: 200–400 vectors per language
- Planned languages: English (en), Urdu (ur) in Phase 1; Hindi (hi) in future
- Book versioning: semantic versioning (1.0.0, 1.0.1, 2.0.0) with migration scripts

---

## Decision

**Create two separate Qdrant collections for Module 1 (English + Urdu)**:
1. `book_v1_module1_en` — Module 1, English content, version 1.x (HNSW index, cosine distance)
2. `book_v1_module1_ur` — Module 1, Urdu content, version 1.x (same schema)

**Versioning**:
- Collection name encodes book version (`v1`) and module (`module1`)
- Metadata payload includes `book_version` (e.g., "1.0.0") and `content_hash` (SHA256 of indexed content)
- Major version bump (1.x → 2.0) creates new collection (`book_v2_module1_en`); old collection archived
- Minor updates (1.0 → 1.0.1) use idempotent indexing: re-index entire collection; swap collection pointer at API layer

**Implementation**:
- Collection schema (fixed for all):
  ```json
  {
    "vectors": {
      "size": 1536,
      "distance": "Cosine"
    },
    "hnsw": {
      "m": 16,
      "ef_construct": 200,
      "ef_search": 200
    },
    "payload": {
      "module": {"type": "integer"},
      "chapter": {"type": "integer"},
      "section": {"type": "string"},
      "concepts": {"type": "array", "items": {"type": "string"}},
      "line_range": {"type": "array", "items": {"type": "integer"}},
      "citation": {"type": "string"},
      "language": {"type": "string"},
      "book_version": {"type": "string"},
      "content_hash": {"type": "string"}
    }
  }
  ```
- API layer: Dynamically select collection based on user language preference + current book version
- Indexing: Idempotent script `scripts/index-module-1.py` with `--language en|ur|hi --version 1.0.0`

**Rationale**:
- Separation by language enables independent indexing (translations can lag main content; vector space differs per language)
- Version in collection name provides clear rollback path (revert API to use `book_v1_module1_en` if `book_v2_module1_en` has issues)
- Idempotent re-indexing enables zero-downtime updates (index new collection, then switch pointer)
- Aligns with "Modular RAG" principle (Constitution VI: layers decouple; retrieval layer independent of content layer)

---

## Consequences

**Positive**:
- **Clear isolation**: Language variants don't interfere; queries always use correct language
- **Simple rollback**: If book 1.0.1 has errors, revert API to `book_v1_module1_en` (old version pointer)
- **i18n-ready**: Foundation for multi-language expansion without schema redesign
- **Maintainable**: Collection names are self-documenting (book version + module + language explicit)
- **Free-tier safe**: 4 collections (v1 en/ur, future v2 en/ur) uses ~1600 vectors; well under 1M limit
- **Independent language updates**: Urdu translation can be updated without re-indexing English

**Negative**:
- **Collection proliferation**: Future modules + languages = 4 collections × 4 modules = 16 collections (manageable but not trivial)
- **API complexity**: Routing logic required (select collection based on user language + API version header)
- **Versioning overhead**: Major version bump requires full re-indexing (~1–2 hours for large books)
- **Initial setup cost**: Must initialize 2 collections instead of 1 (minimal; ~10 minutes)

**Risk**: If book updates very frequently (daily), re-indexing becomes bottleneck. Mitigation: implement incremental indexing (ADR-004 future enhancement) or batch updates (weekly release cycles).

---

## Alternatives Considered

### Alt A: Single Collection with Language Filter
- **Approach**: One Qdrant collection `book_v1_module1`; filter queries by `language == "en"`
- **Pros**: Fewer collections; simpler API
- **Cons**: Single language mismatch could contaminate all results; harder to rollback language-specific updates; less clear ownership per language
- **Rejected**: Violates i18n principle; risks cross-language contamination

### Alt B: Per-Chapter Collections
- **Approach**: Create collection per chapter per language (e.g., `book_v1_module1_ch1_en`, `book_v1_module1_ch2_en`)
- **Pros**: Fine-grained versioning; easy to re-index single chapter
- **Cons**: Too many collections (16 for Module 1 alone); query federation complexity; doesn't scale beyond 4 modules
- **Rejected**: Over-granular; violates Simplicity principle

### Alt C: Single Collection with Namespace/Partition
- **Approach**: Use Qdrant payload partition key for module/chapter/language
- **Pros**: Managed as single collection; partition metadata transparent
- **Cons**: Filtering performance unclear at scale; rollback more complex (partial collection swap)
- **Rejected**: Qdrant doesn't natively support partitions; workaround adds complexity

---

## References

- **Spec**: `specs/001-ros2-fundamentals/spec.md` — RR-001 ("module, chapter, concept" metadata tags)
- **Plan**: `specs/001-ros2-fundamentals/plan.md` — Design & Data Model; Qdrant Cloud setup; i18n future roadmap
- **Constitution**: Articles IV (Data Rules), VI (Modular RAG), VII (i18n readiness), IX (Simplicity)
- **External**: Qdrant Collections: https://qdrant.tech/documentation/concepts/collections/

---

## Implementation Notes

1. **Collection Initialization** (Terraform or script):
   ```python
   from qdrant_client import QdrantClient

   client = QdrantClient(
       url="https://YOUR_QDRANT_CLUSTER.qdrant.io",
       api_key=os.getenv("QDRANT_API_KEY")
   )

   for language in ["en", "ur"]:
       collection_name = f"book_v1_module1_{language}"
       client.recreate_collection(
           collection_name=collection_name,
           vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
           hnsw_config=HnswConfigDiff(m=16, ef_construct=200)
       )
   ```

2. **Indexing Pipeline** (`scripts/index-module-1.py`):
   ```bash
   python scripts/index-module-1.py \
       --chapter-dir ./textbook/docs/module-1 \
       --language en \
       --version 1.0.0 \
       --collection-name book_v1_module1_en
   ```

3. **API Routing** (FastAPI):
   ```python
   async def get_collection_name(language: str, book_version: str) -> str:
       """Select Qdrant collection based on language + book version."""
       return f"book_v{book_version.split('.')[0]}_module1_{language}"

   @app.post("/api/v1/chat")
   async def chat(request: ChatRequest):
       # request.language = "en" (default) or "ur"
       collection = await get_collection_name(request.language, API_VERSION)
       results = qdrant.search(collection_name=collection, ...)
   ```

4. **Versioning Metadata**:
   - Store `book_version` in Qdrant payload (e.g., "1.0.0", "1.0.1")
   - Store `content_hash` (SHA256 of indexed chapter) for detecting stale vectors
   - In API response, include `indexed_at` timestamp for transparency

5. **Rollback Procedure**:
   - If book 1.0.1 has errors, keep both collections available:
     - `book_v1_module1_en` (v1.0.0, active by default)
     - Archive `book_v1_module1_en_backup` (v1.0.1, for emergency rollback)
   - Update API config: set `ACTIVE_BOOK_VERSION = "1.0.0"` to revert

6. **Validation in CI/CD**:
   - Script: `scripts/validate-collections.py` checks both collections exist + have correct schema
   - Log collection stats: count of vectors, avg payload size
   - Fail if schema mismatch

---

## Sunset/Review

**Next Review**: 2026-04-03 (3 months)
**Conditions to Revisit**:
- New language variant added (Hindi, Arabic, etc.): create corresponding collection
- Book major version bump (v2.0): create `book_v2_module1_en` + migration ADR
- Collection performance degrades (latency >200ms): investigate index parameters or re-chunk
- Total vector count approaches 50% of free-tier limit: plan upgrade strategy

---

## Acceptance Criteria

- ✅ Collections `book_v1_module1_en` and `book_v1_module1_ur` created with correct schema
- ✅ Indexing script is idempotent (safe to re-run; updates vectors by `content_hash`)
- ✅ API correctly selects collection based on user language preference
- ✅ Rollback procedure documented and tested (revert API to use archived collection)
- ✅ Metadata includes `book_version` and `content_hash` for all vectors
- ✅ Collection validation script passes in CI/CD
