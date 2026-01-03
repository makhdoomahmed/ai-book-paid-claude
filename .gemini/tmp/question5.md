Here is the fifth and final question.

## Question 5: RAG Integration Details

**Context**: The spec outlines RAG integration requirements but could benefit from more specific details regarding Qdrant collection naming conventions and additional metadata payload fields.

**What we need to know**:
1. What is the exact naming convention for Qdrant collections for Module 2?
2. Should `book_version` and `content_hash` be added to the RAG metadata payload?

**Recommended:** Option A - This naming convention provides clear versioning and language distinction. Adding `book_version` and `content_hash` significantly improves the traceability and integrity of RAG data.

| Option | Description |
|---|---|
| A | **Qdrant Collection Naming**: `book_v{MAJOR_VERSION}_module{MODULE_NUMBER}_{LANGUAGE_CODE}` (e.g., `book_v1_module2_en`). **Metadata Payload**: Yes, add `book_version` and `content_hash`. |
| B | **Qdrant Collection Naming**: `module{MODULE_NUMBER}_{LANGUAGE_CODE}` (e.g., `module2_en`). **Metadata Payload**: No, keep current payload. |
| C | Custom naming convention and/or metadata payload fields. |
| Short | Provide custom naming and payload decisions (<=10 words) |

You can reply with the option letter (e.g., "A"), accept the recommendation by saying "yes" or "recommended", or provide your own short answer.