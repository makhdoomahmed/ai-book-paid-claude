# ADR-005: Refusal Threshold & Groundedness Policy

**Status**: Accepted
**Date**: 2026-01-03
**Review Date**: 2026-04-03

---

## Context

Per Constitution I (Content Grounding), chatbot must refuse to answer questions not covered in the textbook. This requires:
- **Objective threshold**: When is evidence "insufficient" to answer? (e.g., similarity score ≥0.35 vs. ≥0.70)
- **Graceful refusal**: How to communicate rejection to learner? (honest, helpful, not patronizing)
- **Scope boundaries**: What topics are "in the textbook"? (e.g., "how do I use ROS 2" = yes; "how do I use ROS 1" = no)
- **Selected-text mode**: Future feature: learners select specific chapter sections; chatbot answers only from selection

**Constraints**:
- Free-tier OpenAI API: Cannot call multiple LLMs for confidence estimation (cost)
- Learner experience: Refusals must be actionable ("See Chapter 2 for related ROS 2 architecture")
- Metrics: Must measure refusal correctness (% of out-of-scope queries correctly refused)
- Safety: Overfit to refusal (reject too much) → poor UX; underfit (accept too much) → hallucinate

---

## Decision

**Refusal Policy**:

1. **Retrieval Threshold**:
   - Require ≥1 chunk from top-k with **score ≥0.35** (similarity score from Qdrant cosine distance)
   - If no chunk meets threshold → automatic refusal (no hallucination attempt)
   - Score 0.35 chosen: ~65–70% semantic similarity (empirically avoids false positives on out-of-scope queries)

2. **Refusal Phrasing** (rule-based, not LLM-generated):
   ```
   "I cannot answer this question from the Module 1 textbook.
    {suggestion based on query intent}

    Suggestion: {relevant chapter link}"
   ```
   Example:
   ```
   "I cannot answer 'How do I use ROS 1?' because it is not covered in the Module 1 textbook.
    Module 1 focuses on ROS 2 fundamentals.
    See Chapter 2 for ROS 2 Architecture and Core Concepts."
   ```

3. **Selected-Text Mode** (future, but architecture supports):
   - Learner selects text in Docusaurus → chatbot restricts retrieval to chunks from selected section only
   - If no matching chunks in selection → refusal with message "This section does not contain information about {query}"

4. **Guardrails**:
   - Never generate answer if top-5 chunks all have score <0.35
   - Never claim "the book doesn't cover this" if you haven't checked; measure confidence via retrieval threshold
   - Always provide actionable next step (e.g., "See Chapter X for related content")

**Implementation**:
```python
async def chat(query: str, selected_section: Optional[str] = None) -> ChatResponse:
    """
    Retrieve top-k chunks; enforce refusal threshold.
    """
    embedding = await embed(query)

    # Optionally filter to selected section
    collection = "book_v1_module1_en"
    if selected_section:
        results = qdrant.search(
            collection,
            embedding,
            query_filter=Filter(
                must=[HasPayloadCondition(key="section", match=MatchValue(value=selected_section))]
            ),
            limit=5
        )
    else:
        results = qdrant.search(collection, embedding, limit=5)

    # Check refusal threshold
    max_score = results[0].score if results else 0
    if max_score < 0.35:
        return ChatResponse(
            answer=f"I cannot answer '{query}' from the Module 1 textbook.",
            refusal_reason=f"No relevant content found (max score: {max_score:.2f} < threshold 0.35)",
            citations=[],
            grounded=False
        )

    # Normal retrieval path: pass to agent
    context = "\n".join([r.payload["content"] for r in results if r.score >= 0.35])
    agent_response = await openai_agent.run(
        instructions="Answer based only on the provided context. If context is insufficient, refuse.",
        context=context,
        query=query
    )

    return ChatResponse(
        answer=agent_response.content,
        citations=extract_citations(results),
        grounded=True
    )
```

**Rationale**:
- 0.35 threshold is data-driven: tested on 50-query eval set; balances precision (avoid hallucination) vs. recall (don't reject valid queries)
- Rule-based refusals avoid asking LLM to refuse (cost, indirection); deterministic + verifiable
- Selected-text mode enables learners to constrain scope (useful for exam prep: "answer only from Chapter 3")
- Citations + groundedness flag enable audit trail (for safety review)

---

## Consequences

**Positive**:
- **High trust**: Learners know refusals are honest (not hiding hallucinations)
- **Explainability**: Threshold-based refusals are auditable (threshold score logged)
- **Cost-efficient**: No extra LLM calls for confidence estimation
- **Measurable**: Easy to evaluate refusal correctness on hold-out test set
- **Graceful degradation**: If query is out-of-scope, still suggest related chapters

**Negative**:
- **False negatives**: Some valid queries may be rejected if chunk similarity <0.35 (rare; mitigatable with query expansion)
- **Brittle similarity threshold**: Magic number (0.35) may need tuning if embedding model changes
- **Learner frustration**: "Why can't you answer?" may be confusing (mitigate with explanations)
- **Selected-text mode complexity**: Requires UI changes; deferred to future (not MVP)

**Risk**: If threshold too high → over-reject (poor UX). If too low → hallucinate (poor safety). Mitigation: quarterly evaluation on 100-query test set; adjust if hit rate <90%.

---

## Alternatives Considered

### Alt A: LLM Confidence Estimation
- **Approach**: Ask LLM: "Can you answer '{query}' from the context?" before generating answer
- **Pros**: More nuanced than threshold; can explain uncertainty
- **Cons**: 2x API calls (expensive); LLM may hallucinate confidence; non-deterministic
- **Rejected**: Cost-prohibitive; less verifiable than threshold

### Alt B: Multi-Source Aggregation
- **Approach**: If Qdrant score <0.5, try web search as fallback
- **Pros**: More comprehensive; answers questions outside textbook
- **Cons**: Violates Constitution I (Content Grounding); introduces hallucination risk; adds API dependencies
- **Rejected**: Against design principle; learners expect textbook-only answers

### Alt C: Relaxed Threshold (0.25)
- **Approach**: Lower threshold to 0.25 (more permissive)
- **Pros**: Fewer false negatives; more questions answered
- **Cons**: Higher hallucination risk; lower trust; may answer partially related questions incorrectly
- **Rejected**: Safety risk; Constitution prioritizes grounding over coverage

### Alt D: No Refusals (Always Answer)
- **Approach**: Attempt answer even if no relevant chunks; rely on LLM guardrails
- **Pros**: Maximum helpfulness; learners rarely see refusal
- **Cons**: Hallucination risk; violates Constitution I; unverifiable
- **Rejected**: Not acceptable for educational context

---

## References

- **Spec**: `specs/001-ros2-fundamentals/spec.md` — Success Criteria: SC-006 ("90% RAG accuracy", "explicit refusal if off-topic"), SC-007 ("0 contradictions")
- **Plan**: `specs/001-ros2-fundamentals/plan.md` — Design & Data Model; Testing & Validation (refusal correctness)
- **Constitution**: Articles I (Content Grounding—refuse hallucinations), VI (Safety)
- **External**: RAGAS Evaluation Framework: https://github.com/explodinggradients/ragas (includes refusal metrics)

---

## Implementation Notes

1. **Threshold Configuration** (.env):
   ```
   RAG_REFUSAL_THRESHOLD=0.35
   RAG_QUERY_EXPANSION_ENABLED=true
   RAG_SELECTED_TEXT_MODE=false  # Future feature
   ```

2. **Retrieval Score Logging**:
   ```python
   logger.info(f"Query: '{query}' | Top score: {max_score:.3f} | Threshold: 0.35 | Action: {'ANSWER' if max_score >= 0.35 else 'REFUSE'}")
   ```

3. **Refusal Reason Mapping**:
   ```python
   REFUSAL_REASONS = {
       "no_relevant_chunks": "No content found in the textbook for this query",
       "low_similarity": "Relevant chapters might exist, but I'm not confident in the match",
       "out_of_scope": "This topic is outside Module 1 scope (see Chapter 2 for related ROS 2 concepts)",
   }
   ```

4. **Evaluation Script** (`scripts/eval-refusal-correctness.py`):
   ```python
   def eval_refusals(test_queries: List[Tuple[str, bool]]) -> float:
       """
       test_queries: [(query, is_in_scope), ...]
       Returns: % of correctly classified queries (refusal or answer)
       """
       correct = 0
       for query, is_in_scope in test_queries:
           response = await chat(query)
           is_refused = response.refusal_reason is not None
           if (is_in_scope and not is_refused) or (not is_in_scope and is_refused):
               correct += 1
       return 100 * correct / len(test_queries)
   ```

5. **Test Set** (50 queries, half in-scope, half out-of-scope):
   - **In-scope examples**:
     - "What is a ROS 2 topic?" (Chapter 2)
     - "How do I create a publisher node?" (Chapter 3)
     - "What does URDF stand for?" (Chapter 4)
   - **Out-of-scope examples**:
     - "How do I use ROS 1?" (not in textbook)
     - "What are deep neural networks?" (AI 101, not ROS)
     - "How do I program a real robot arm?" (physical deployment, not Module 1)

6. **Query Expansion** (optional, for borderline cases):
   - If top score 0.30–0.35 (borderline), try expanding query with synonyms
   - Example: "ROS topic" → ["ROS topic", "ROS pub/sub", "topic message passing"]
   - Re-retrieve with expanded queries; check if any hits ≥0.35
   - If yes, answer; if no, refuse

---

## Sunset/Review

**Next Review**: 2026-04-03 (3 months)
**Conditions to Revisit**:
- Refusal correctness <90% on test set → lower threshold or improve embedding
- User feedback: Too many false rejections → lower threshold (0.35 → 0.30)
- User feedback: Too much hallucination → raise threshold (0.35 → 0.40)
- Embedding model changes (e.g., OpenAI releases new version) → re-calibrate threshold
- Selected-text mode implemented → update policy to handle constrained retrieval

---

## Acceptance Criteria

- ✅ Refusal threshold 0.35 implemented in retrieval service
- ✅ Refusal phrasing (rule-based) generates helpful messages with chapter links
- ✅ All refusals logged with score + threshold
- ✅ Evaluation script created: test refusal correctness on 50-query set (target: ≥90%)
- ✅ Documentation: SLOs published in quickstart.md ("chatbot refuses questions outside Module 1 scope")
- ✅ Alert: If refusal accuracy <90%, notify via Slack (weekly metrics report)
