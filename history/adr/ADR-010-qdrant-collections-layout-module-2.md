---
adr_id: 010
adr_title: Qdrant Collections Layout & Versioning (Module-2)
adr_date: 2026-01-03
adr_status: Accepted
adr_context: |
  The RAG pipeline requires indexing Module 2 content into Qdrant. A clear collection layout and versioning strategy is essential to isolate content by language, support safe reindexing for new book versions, and enable clean rollbacks without affecting other modules. This decision aligns with the Cost-Conscious Architecture and Modular RAG Pipeline principles.
adr_decision: |
  **Collection Naming Convention**: Qdrant collections for Module 2 content will follow the format:
  `book_v{MAJOR_VERSION}_module{MODULE_NUMBER}_{LANGUAGE_CODE}`
  **Examples**:
  - `book_v1_module2_en` (for English content of Book Version 1, Module 2)
  - `book_v1_module2_ur` (for Urdu content of Book Version 1, Module 2)

  **Vector Parameters**: Collections will use `HNSW` indexing and `Cosine` distance for vector similarity.
  **Payload Structure**: Each indexed point will include the following metadata payload fields:
  `{path, slug, heading, anchors, module=2, chapter, language, book_version, content_hash}`
adr_consequences: |
  **Positive**:
  - **Clean Rollbacks**: New book versions or module updates can be indexed into new collections, allowing for easy A/B testing or rollbacks to previous versions without data loss or corruption.
  - **Clear i18n Boundaries**: Content is naturally segregated by language, simplifying querying and translation management.
  - **Simpler Debugging**: Issues can be isolated to specific collections or versions, streamlining troubleshooting.
  - **Improved Traceability**: `book_version` and `content_hash` in the payload enhance the traceability and integrity of RAG data.
  **Negative**:
  - **Increased Collection Count**: Each book version, module, and language combination requires a new collection, potentially increasing management overhead (though manageable with free-tier limits).
  - **Query Complexity**: Queries need to dynamically select the correct collection based on the user's selected book version, module, and language.
adr_alternatives: |
  - **Single Collection with Filters**: Using a single large collection for all content and filtering by `module`, `language`, and `book_version` via payload filters.
    - *Consequence*: Simpler management of fewer collections, but queries might be slower due to filtering over a larger dataset, and reindexing/rollbacks are more complex.
  - **Per-Chapter Collections**: Creating separate collections for each chapter.
    - *Consequence*: Too granular, leading to an explosion of collections and increased management complexity without significant retrieval benefits.
adr_references: |
  - Constitution Articles: III (Pedagogical Progression), IV (Simulation-First), VII (Modular RAG Pipeline), IX (Compliance Review)
  - Plan sections: Indexing Pipeline
  - Spec sections: RAG Integration Requirements
adr_implementation_notes: |
  - The `POST /index/module-2` endpoint must be idempotent and capable of creating new collections based on the naming convention.
  - The indexing script will perform collection existence checks before creation.
  - Querying logic in the RAG agent must correctly select the appropriate Qdrant collection based on user context (e.g., `book_version`, `module`, `language`).
  - Documentation for `book_version` and `content_hash` generation and usage must be clear.
adr_review_date: 2026-04-03
---