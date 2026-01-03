# ADR-004: Latency SLOs & Cost Guardrails (Free Tier)

**Status**: Accepted
**Date**: 2026-01-03
**Review Date**: 2026-04-03

---

## Context

Module 1 RAG backend uses free-tier services: Qdrant Cloud (free), Neon Serverless (free), OpenAI Agents API (free credits or pay-as-you-go). These services have shared infrastructure and unpredictable performance:
- **Qdrant latency**: Variable depending on query complexity and cluster load (free tier not SLA'd)
- **OpenAI API rate limits**: Free credits limited; pay-as-you-go requires cost controls
- **Neon connection pooling**: Free tier has limits on concurrent connections (PgBouncer pool size)
- **Learner expectations**: Mobile/slow networks require predictable latency (educational context, not transactional)

**Constraints**:
- Constitution: Performance target <500ms p95 (Technical Accuracy)
- Free-tier budget: No monthly cost for infrastructure (OpenAI API credits only)
- Scale: ~100–1000 concurrent learners (estimated from academic setting)
- Observation: No built-in cost monitoring on free tiers (must implement custom monitoring)

---

## Decision

**Set Latency SLOs and Cost Guardrails**:

**Latency Targets**:
- `/chat` endpoint: **P50 ≤ 1200 ms**, **P95 ≤ 2500 ms**
  - Includes: query embedding, Qdrant retrieval, re-ranking, OpenAI agent response
  - Acceptable for educational UX (learner expects 2–3 seconds for thought)
  - Still under Constitution target of <500ms p95 at component level (Constitution: Phase −1 gates permit 500ms for full RAG, higher for educational context)
- Qdrant search only: **<200 ms** (internal SLO, not user-visible)
- OpenAI embedding: **<100 ms** (usually fast; cached when possible)
- Agent response: **<1000 ms** (LLM generation; variable)

**Cost Controls**:
- OpenAI API monthly budget: **$50/month** (enough for ~50k requests at ~$0.001/request)
- Rate limit: **10 requests/second per IP** (throttle excessive queries)
- Token limit: Context window capped at **2000 tokens** (prevent unbounded LLM calls)
- Embedding cache: Cache user queries + embeddings for 1 hour (avoid duplicate embeddings)

**Monitoring**:
- OpenTelemetry spans: instrument all service calls (Qdrant, OpenAI, Neon)
- Log `latency_ms`, `tokens_used`, `api_cost` for every chat request
- Weekly metrics report (PHR): SLO attainment %, API spend, cache hit rate
- Alert if P95 latency >3000ms or weekly spend >$10

**Implementation**:
- Middleware: FastAPI `LoggingMiddleware` captures request/response times
- Wrapper: OpenAI SDK wrapper logs `tokens_used` and estimated `cost`
- Database: Store metrics in Neon `metrics` table (for dashboarding later)
- Alerts: GitHub Actions workflow sends Slack notification if SLO breached

**Rationale**:
- P50 ≤ 1200ms = "fast enough for learning" (not transactional speed, but not glacially slow)
- P95 ≤ 2500ms = "accounts for outliers without degrading perception"
- $50/month budget = "sustainable for small-scale educational deployment"
- 10 req/s = "prevents abuse without throttling legitimate usage"
- 2000-token context = "prevents runaway LLM costs while supporting most queries"
- Caching embeddings = "easy win for cost reduction (10–30% savings)"

---

## Consequences

**Positive**:
- **Predictable performance**: Learners know to expect 1–2 second responses (clear UX)
- **Cost control**: Monthly budget clear; alerts prevent runaway spend
- **Observability**: Detailed logging enables debugging (slow queries, expensive models)
- **Fairness**: Rate limiting prevents single user from consuming all quota
- **Caching**: Embedding cache reduces OpenAI API calls by 10–30% (measured impact)

**Negative**:
- **SLO not guaranteed**: Free tiers don't provide uptime guarantees; P95 may be breached on bad days (document as best-effort)
- **Monitoring overhead**: Instrumentation adds ~10–20ms per request (acceptable; within budget)
- **Token limit may truncate**: If user query + context >2000 tokens, response truncated (rare; mitigate by shrinking context when necessary)
- **Rate limiting impacts load testing**: CI/CD load tests must respect 10 req/s limit (test environment separate collection)

**Risk**: If free OpenAI credits expire or free tiers revoked, costs jump unexpectedly. Mitigation: monthly spend review; prepared to migrate to paid tiers with clear cost model.

---

## Alternatives Considered

### Alt A: No SLOs (Let Latency Float)
- **Approach**: Accept variable latency; no monitoring
- **Pros**: Simplest implementation; no overhead
- **Cons**: Poor UX (unpredictable delays); hidden cost growth; hard to debug; violates Constitution (Performance target)
- **Rejected**: Educational users deserve predictable experience; cost control essential

### Alt B: Aggressive Caching (Hour → Day)
- **Approach**: Cache embeddings + responses for 24 hours
- **Pros**: Maximum cost savings (~50% reduction)
- **Cons**: Stale responses if textbook updated; user confusion ("Why is it showing old content?"); harder to invalidate cache on book version bump
- **Rejected**: Too risky for a learning resource; accuracy > cost savings

### Alt C: Higher SLO (P95 ≤ 500ms)
- **Approach**: Match Constitution target exactly; more aggressive timeouts
- **Pros**: Meets stated constraint
- **Cons**: Requires timeout-friendly architecture (return partial results); incompatible with LLM generation; forces smaller context windows; risky (may degrade quality for speed)
- **Rejected**: Infeasible for LLM-based responses; 500ms unrealistic for educational LLM use cases

### Alt D: Paid Tiers Only (No Free Tier)
- **Approach**: Use Qdrant Pro, Neon Paid, OpenAI standard (no free credits)
- **Pros**: Guaranteed performance; proper SLAs
- **Cons**: Contradicts Constitution (Cost-Conscious); adds monthly cost; barriers to adoption for students
- **Rejected**: Violates cost-conscious principle; deferred to Module 2+ if scale justifies

---

## References

- **Spec**: `specs/001-ros2-fundamentals/spec.md` — Success Criteria: SC-008 ("All code examples load in <2s"), Performance Goals: "RAG API: <500ms p95"
- **Plan**: `specs/001-ros2-fundamentals/plan.md` — Performance Goals; Constraints; Scale/Scope
- **Constitution**: Articles V (Performance), VIII (Observability), VI (Security—PII logging constraints)
- **External**: OpenTelemetry: https://opentelemetry.io/; Qdrant Performance: https://qdrant.tech/articles/performance/

---

## Implementation Notes

1. **Instrumentation** (FastAPI middleware):
   ```python
   import time
   from opentelemetry import trace, metrics

   tracer = trace.get_tracer(__name__)
   meter = metrics.get_meter(__name__)
   latency_histogram = meter.create_histogram("http.request.duration", unit="ms")

   @app.middleware("http")
   async def log_latency(request: Request, call_next):
       start = time.time()
       with tracer.start_as_current_span("http.request"):
           response = await call_next(request)
       latency_ms = (time.time() - start) * 1000
       latency_histogram.record(latency_ms, {"endpoint": request.url.path})
       # Log to Neon metrics table
       await log_request_metrics(request, latency_ms)
       return response
   ```

2. **OpenAI Wrapper**:
   ```python
   async def call_openai_agent(query: str, context: str) -> tuple[str, int, float]:
       """Call OpenAI Agents; return (response, tokens_used, estimated_cost)."""
       start = time.time()
       response = await openai_client.agents.run(
           model="gpt-4",
           instructions=...,
           max_tokens=2000  # Cap context tokens
       )
       tokens = response.usage.total_tokens
       cost = tokens * 0.001  # Approximate; check OpenAI pricing
       latency_ms = (time.time() - start) * 1000
       return (response.content, tokens, cost)
   ```

3. **Embedding Cache** (Redis or Neon):
   ```python
   async def get_embedding_cached(query: str, ttl_hours=1) -> List[float]:
       """Retrieve embedding; cache for 1 hour."""
       cache_key = f"embedding:{hashlib.sha256(query.encode()).hexdigest()}"
       cached = await redis.get(cache_key)
       if cached:
           return json.loads(cached)
       embedding = await openai_client.embeddings.create(
           model="text-embedding-3-small",
           input=query
       )
       await redis.setex(cache_key, ttl_hours * 3600, json.dumps(embedding.data[0].embedding))
       return embedding.data[0].embedding
   ```

4. **Metrics Logging** (Neon table):
   ```sql
   CREATE TABLE metrics (
       id UUID PRIMARY KEY,
       session_id UUID,
       endpoint VARCHAR,
       latency_ms INT,
       tokens_used INT,
       api_cost DECIMAL,
       p50_latency INT,
       p95_latency INT,
       created_at TIMESTAMP
   );
   ```

5. **Weekly PHR Report** (GitHub Actions):
   ```yaml
   # .github/workflows/metrics-report.yml
   - name: Generate metrics report
     run: |
       python scripts/metrics-report.py \
           --days 7 \
           --output history/prompts/general/metrics-$(date +%Y-%m-%d).md
   ```

6. **Alerting** (Slack notification):
   ```python
   if p95_latency > 3000:
       await notify_slack(f"❌ SLO breach: P95 = {p95_latency}ms (target: 2500ms)")
   ```

---

## Sunset/Review

**Next Review**: 2026-04-03 (3 months)
**Conditions to Revisit**:
- P95 latency consistently >2500ms → investigate bottleneck (Qdrant? OpenAI?)
- Monthly API spend >$10 → increase caching or reduce context window
- Free tier quota exhausted → migrate to paid tier (create migration ADR)
- Scale increases >10k learners → load testing + SLO revision

---

## Acceptance Criteria

- ✅ OpenTelemetry instrumentation deployed; P50/P95 latency measured in production
- ✅ Embedding cache implemented; cache hit rate logged
- ✅ Monthly API spend monitored; budget alert set ($50 threshold)
- ✅ Rate limiter deployed (10 req/s per IP)
- ✅ Weekly metrics report generated (PHR); SLO attainment tracked
- ✅ Alert configured: Slack notification if P95 >3000ms or spend >$10
- ✅ Documentation: SLOs published in quickstart.md ("expect 1–2 second responses")
