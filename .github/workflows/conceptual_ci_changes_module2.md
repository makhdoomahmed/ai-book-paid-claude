# Conceptual CI/CD Workflow Changes for Module 2

This document outlines the conceptual modifications required for the `.github/workflows/deploy-docusaurus.yml` and `.github/workflows/validate-docusaurus.yml` files to incorporate Module 2 content building, indexing, and evaluation.

## 1. `deploy-docusaurus.yml` (Deployment Workflow)

**Goal**: After successfully building the Docusaurus site, trigger the Module 2 indexing pipeline.

**Conceptual Step to Add**:

```yaml
- name: Index Module 2 Content
  run: |
    # This step assumes the backend service with the /index/module-2 endpoint is accessible.
    # In a real scenario, this might be a curl command to a deployed service,
    # or a direct call to the indexing script if running in the same environment.
    python backend/scripts/index_module2_content.py --language en --book-version 1
    python backend/scripts/index_module2_content.py --language ur --book-version 1
  env:
    QDRANT_API_KEY: ${{ secrets.QDRANT_API_KEY }}
    QDRANT_URL: ${{ secrets.QDRANT_URL }}
    # Add other necessary environment variables for Qdrant client or backend service
```

**Location**: This step should be added after the Docusaurus build and deployment steps, ensuring the content is live before indexing.

## 2. `validate-docusaurus.yml` (Validation Workflow)

**Goal**: Add sanity checks for vector search and run RAG evaluation after Docusaurus content validation.

**Conceptual Steps to Add**:

```yaml
- name: Run Module 2 Vector Search Sanity Check
  run: |
    # This step would run a Python script that queries Qdrant directly
    # or via the backend API to ensure Module 2 content is searchable.
    # It checks for collection existence and basic retrieval.
    python backend/scripts/verify_vector_search_sanity.py
  env:
    QDRANT_API_KEY: ${{ secrets.QDRANT_API_KEY }}
    QDRANT_URL: ${{ secrets.QDRANT_URL }}

- name: Run RAG Evaluation Suite
  run: |
    # This step executes the RAG evaluation script to measure groundedness,
    # refusal correctness, and chat latency.
    python backend/scripts/implement_observability_and_evaluation.py --run-evaluation
  env:
    FASTAPI_BASE_URL: http://localhost:8000 # Or the deployed service URL
    # Add other necessary environment variables
```

**Location**: These steps should be added after the Docusaurus linting and type-checking steps, but before any final success/failure reporting.

## Dependencies & Considerations:

- **Environment Variables**: Ensure `QDRANT_API_KEY`, `QDRANT_URL`, and `FASTAPI_BASE_URL` (if testing against a live backend) are securely configured as GitHub Actions secrets.
- **Service Accessibility**: The CI environment must have network access to Qdrant Cloud and the deployed FastAPI backend service.
- **Script Existence**: Ensure `backend/scripts/index_module2_content.py`, `backend/scripts/verify_vector_search_sanity.py` (new script needed), and `backend/scripts/implement_observability_and_evaluation.py` are present and executable in the CI environment.
- **Setup**: The CI job might need additional setup steps to install Python dependencies (`qdrant-client`, `requests`, `pyyaml`).
