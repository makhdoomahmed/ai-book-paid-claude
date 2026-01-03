# ADR-006: Neon Postgres Schema & Migration Policy

**Status**: Accepted
**Date**: 2026-01-03
**Review Date**: 2026-04-03

---

## Context

Module 1 RAG backend requires relational data storage (Neon Serverless Postgres):
- User sessions (who, when, what conversation)
- Conversation history (message, response, citations)
- Feedback (ratings, comments on chatbot responses)
- Personalization (language preferences, background, history)
- Metrics (for observability; see ADR-004)

**Constraints**:
- Neon free tier: 3 GB storage; no specific transaction limit but shared infrastructure
- Schema evolution: Book updates (new chapters) may require new columns (e.g., `module` → multi-module schema)
- GDPR compliance: PII minimal; support data deletion (user request to forget conversation)
- Observability: Logs should be minimal but auditable; no secrets in logs

---

## Decision

**Core Tables** (forward-compatible schema):

1. **`users`** — User profiles
   ```sql
   CREATE TABLE users (
       id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
       handle VARCHAR(255) UNIQUE,
       email VARCHAR(255) UNIQUE,
       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
       updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
   );
   ```

2. **`sessions`** — Conversation sessions
   ```sql
   CREATE TABLE sessions (
       id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
       user_id UUID REFERENCES users(id) ON DELETE CASCADE,
       started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
       ended_at TIMESTAMP,
       locale VARCHAR(10) DEFAULT 'en',  -- Language preference
       metadata JSONB DEFAULT '{}'  -- Extensible: session context, feature flags, etc.
   );
   ```

3. **`messages`** — Chat messages (user + bot)
   ```sql
   CREATE TABLE messages (
       id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
       session_id UUID REFERENCES sessions(id) ON DELETE CASCADE,
       role VARCHAR(20),  -- 'user' or 'assistant'
       content TEXT NOT NULL,  -- User query or bot response
       citations_json JSONB,  -- Array of {chapter, section, line_range, score}
       metadata JSONB,  -- {latency_ms, tokens_used, api_cost, grounded}
       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
   );
   ```

4. **`feedback`** — User ratings on chatbot responses
   ```sql
   CREATE TABLE feedback (
       id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
       session_id UUID REFERENCES sessions(id) ON DELETE CASCADE,
       message_id UUID REFERENCES messages(id) ON DELETE SET NULL,
       rating INTEGER CHECK (rating BETWEEN 1 AND 5),  -- 1-5 stars
       comment TEXT,  -- Optional user comment
       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
   );
   ```

5. **`personalization`** — User preferences & background
   ```sql
   CREATE TABLE personalization (
       id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
       user_id UUID UNIQUE REFERENCES users(id) ON DELETE CASCADE,
       background_json JSONB,  -- {education_level, prior_ros_experience, goals}
       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
       updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
   );
   ```

6. **`i18n_prefs`** — Language & localization preferences
   ```sql
   CREATE TABLE i18n_prefs (
       id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
       user_id UUID UNIQUE REFERENCES users(id) ON DELETE CASCADE,
       locale VARCHAR(10),  -- 'en', 'ur', 'hi'
       timezone VARCHAR(50),  -- For session timestamps
       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
       updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
   );
   ```

**Migration Policy**:
- **Forward-only**: Never rollback; always migrate forward (idempotent SQL scripts)
- **Versioning**: Store `schema_version` in metadata; current = 1.0.0
- **Seed scripts**: Idempotent setup scripts (safe to re-run on existing databases)
- **Backwards compatibility**: JSONB `metadata` fields absorb schema changes (new columns added as needed without altering tables)

**Implementation**:
- Migrations stored in `backend/db/migrations/` as numbered SQL files:
  - `001_initial_schema.sql` — Base tables (users, sessions, messages, feedback, personalization, i18n_prefs)
  - `002_add_metrics_table.sql` — Optional, for observability (ADR-004)
- Flyway or Alembic runner (Python) handles migrations on startup:
  ```python
  from alembic import command
  command.upgrade(alembic_cfg, "head")
  ```
- Seed data: `seeds/initial_locales.sql` inserts standard locales (en, ur, hi)

**Rationale**:
- **Clear ownership**: Each table has single responsibility (sessions separate from messages; feedback separate)
- **PII minimal**: Only `email` + `handle` (required for auth); no sensitive data at rest
- **Extensibility**: `metadata` JSONB allows adding fields without schema changes (future Modules 2+)
- **Audit trail**: `created_at` + `updated_at` timestamps enable compliance queries
- **Data deletion**: CASCADE foreign keys enable GDPR right-to-be-forgotten (delete user → deletes sessions, messages, feedback)

---

## Consequences

**Positive**:
- **Maintainable**: Clear schema; each table has purpose
- **Auditable**: Timestamps + JSONB metadata enable debugging + compliance
- **Scalable**: Can add new tables (modules, chapters) without touching existing schema
- **PII-conscious**: Minimal data retention; easy deletion on request
- **Free-tier friendly**: 6 tables + indexes << 3 GB free tier storage

**Negative**:
- **Denormalization opportunity**: Some queries (e.g., "get user feedback by chapter") may require JOINs (acceptable; database is read-mostly)
- **Migration coordination**: Schema changes require coordinating with application code (mitigated by alembic CI/CD checks)
- **JSONB indexing**: Metadata columns not indexed by default; queries on JSONB slower (add gin indexes if needed)

**Risk**: If data volume grows unexpectedly (>3 GB), exceed free tier. Mitigation: implement retention policy (delete sessions >90 days old); monitor quota quarterly.

---

## Alternatives Considered

### Alt A: Single JSONB Table ("EAV" Model)
- **Approach**: Single table `events(id, user_id, event_type, data_json)`; all data in JSONB
- **Pros**: Maximum flexibility; schema-less design
- **Cons**: Hard to query; no type safety; poor performance (lots of JSON parsing); incompatible with analytics
- **Rejected**: Too flexible; loses benefits of structured schema

### Alt B: ORMs with Auto-Migrations (SQLAlchemy)
- **Approach**: Define models in Python; let SQLAlchemy auto-generate migrations
- **Pros**: Schema definition lives in code; less manual SQL
- **Cons**: Risk of drift (ORM model ≠ actual DB state); harder to troubleshoot; not portable to other services
- **Rejected**: Prefer explicit SQL migrations (transparent, auditable)

### Alt C: Single Monolithic Table
- **Approach**: Store all data in one table with discriminator column (type = 'session', 'message', 'feedback', etc.)
- **Pros**: Simplest schema; one table to manage
- **Cons**: No type safety; poor normalization; hard to enforce constraints (e.g., message.role must be 'user' or 'assistant')
- **Rejected**: Poor schema design; violates normalization

---

## References

- **Spec**: `specs/001-ros2-fundamentals/spec.md` — Requirements: user sessions, conversation history, feedback for personalization
- **Plan**: `specs/001-ros2-fundamentals/plan.md` — Design & Data Model section; RAG Validation & Testing
- **Constitution**: Articles IV (Data Rules), II (Modularity), VIII (Observability)
- **External**: Postgres Best Practices: https://wiki.postgresql.org/wiki/Performance_Optimization; GDPR Compliance: https://gdpr-info.eu/

---

## Implementation Notes

1. **Migration Setup** (Alembic):
   ```bash
   alembic init backend/db/migrations
   # Edit alembic.ini: sqlalchemy.url = postgresql://...
   alembic revision --autogenerate -m "Create initial schema"
   alembic upgrade head  # Apply migrations
   ```

2. **Initial Migration** (`001_initial_schema.sql`):
   ```sql
   CREATE TABLE users (
       id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
       handle VARCHAR(255) UNIQUE NOT NULL,
       email VARCHAR(255) UNIQUE NOT NULL,
       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
       updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
   );

   -- ... (rest of tables as per Decision section)

   CREATE INDEX idx_messages_session_id ON messages(session_id);
   CREATE INDEX idx_feedback_session_id ON feedback(session_id);
   CREATE INDEX idx_personalization_user_id ON personalization(user_id);
   ```

3. **Seed Data** (`seeds/initial_locales.sql`):
   ```sql
   INSERT INTO i18n_prefs (id, locale, timezone)
   VALUES
       ('en', 'en-US', 'UTC'),
       ('ur', 'ur-PK', 'PKT'),
       ('hi', 'hi-IN', 'IST')
   ON CONFLICT DO NOTHING;
   ```

4. **Data Retention Policy** (cleanup script, optional):
   ```python
   # scripts/cleanup-old-sessions.py
   async def delete_old_sessions(days=90):
       """Delete sessions older than {days} days (GDPR compliance)."""
       cutoff = datetime.now() - timedelta(days=days)
       await db.execute(
           "DELETE FROM sessions WHERE created_at < :cutoff",
           {"cutoff": cutoff}
       )
   ```

5. **Encryption at Rest** (Neon native):
   - Neon encrypts data automatically (AES-256)
   - No application-level encryption needed for MVP

6. **Audit Logging** (optional, defer to Phase 2):
   ```sql
   CREATE TABLE audit_log (
       id UUID PRIMARY KEY,
       table_name VARCHAR,
       operation VARCHAR (INSERT, UPDATE, DELETE),
       user_id UUID,
       timestamp TIMESTAMP,
       old_values JSONB,
       new_values JSONB
   );
   ```

---

## Sunset/Review

**Next Review**: 2026-04-03 (3 months)
**Conditions to Revisit**:
- New module added (Module 2) → add `module` column or extend schema (document in new ADR)
- Storage usage >2 GB (50% of free tier) → implement retention policy + archive old sessions
- Query performance degrades → add missing indexes (JSONB gin indexes if needed)
- PII requirements change (GDPR → CCPA) → extend audit logging
- Analytics demand grows → denormalize schema for reporting tables

---

## Acceptance Criteria

- ✅ All 6 tables created (users, sessions, messages, feedback, personalization, i18n_prefs)
- ✅ Foreign keys with ON DELETE CASCADE for GDPR compliance
- ✅ Indices on foreign keys for query performance
- ✅ Seed script initializes locales (en, ur, hi)
- ✅ Migration framework (Alembic) set up; CI/CD applies migrations on deploy
- ✅ Documentation: Schema diagram exported (ERDPlus or similar)
- ✅ Data retention policy drafted (optional, can defer to Phase 2)
