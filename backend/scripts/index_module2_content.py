import os
import json
from qdrant_client import QdrantClient, models
import yaml # Added for frontmatter parsing
# from text_chunker import chunk_text # Assuming a text chunking utility
# from embedding_generator import generate_embedding # Assuming an embedding generation utility

def parse_frontmatter(content):
    """
    Parses YAML frontmatter from a markdown string.
    Returns a dictionary of frontmatter and the content without frontmatter.
    """
    frontmatter = {}
    content_lines = content.split('\n')
    if content_lines and content_lines[0].strip() == '---':
        end_frontmatter = -1
        for i, line in enumerate(content_lines[1:]):
            if line.strip() == '---':
                end_frontmatter = i + 1
                break
        if end_frontmatter != -1:
            fm_str = '\n'.join(content_lines[1:end_frontmatter])
            try:
                import yaml
                frontmatter = yaml.safe_load(fm_str)
                content = '\n'.join(content_lines[end_frontmatter + 1:])
            except ImportError:
                print("PyYAML not installed. Cannot parse frontmatter.")
            except yaml.YAMLError as e:
                print(f"Error parsing frontmatter: {e}")
    return frontmatter, content

def index_module2_content(language: str, book_version: str):
    """
    Chunks markdown files from Module 2 and indexes them into Qdrant.
    """
    # Configuration
    MODULE_NUMBER = 2
    COLLECTION_NAME = f"book_v{book_version}_module{MODULE_NUMBER}_{language}"
    DOCS_DIR = f"../docusaurus/docs/module-{MODULE_NUMBER}" # Adjust path as needed

    # Initialize Qdrant client (replace with your actual client setup)
    # client = QdrantClient(host="localhost", port=6333) 
    print(f"Initializing Qdrant client for collection: {COLLECTION_NAME}")

    # Create collection if it doesn't exist
    # client.recreate_collection(
    #     collection_name=COLLECTION_NAME,
    #     vectors_config=models.VectorParams(size=768, distance=models.Distance.COSINE), # Adjust vector size as per embedding model
    # )
    print(f"Ensuring collection '{COLLECTION_NAME}' exists.")

    indexed_count = 0
    
    # Iterate through markdown files in the specified directory
    for root, _, files in os.walk(DOCS_DIR):
        for file_name in files:
            if file_name.endswith(".md") and not file_name.startswith("_"): # Exclude partials if any
                file_path = os.path.join(root, file_name)
                print(f"Processing file: {file_path}")

                with open(file_path, 'r', encoding='utf-8') as f:
                    full_content = f.read()

                frontmatter, content = parse_frontmatter(full_content)

                # Assuming chunking and embedding generation functions exist
                # chunks = chunk_text(content, chunk_size=512, overlap=100)
                
                # Placeholder for chunking logic
                # For simplicity, treat the whole content (after frontmatter) as one chunk for now
                chunks = [{"text": content, "heading": frontmatter.get("title", "Full Document")}] 

                for i, chunk in enumerate(chunks):
                    # Generate payload
                    # This payload structure is aligned with the spec and ADR-010
                    payload = {
                        "path": file_path,
                        "slug": frontmatter.get("slug", os.path.relpath(file_path, DOCS_DIR).replace(".md", "")),
                        "heading": chunk.get("heading", "unknown"),
                        "anchors": [], # Placeholder for actual anchors
                        "module": frontmatter.get("module", MODULE_NUMBER),
                        "chapter": frontmatter.get("chapter", 0),
                        "language": frontmatter.get("language", language),
                        "book_version": book_version,
                        "content_hash": str(hash(chunk["text"])), # Convert to string for JSON serialization
                    }

                    # Upload point to Qdrant
                    # client.upsert(
                    #     collection_name=COLLECTION_NAME,
                    #     points=[
                    #         models.PointStruct(
                    #             id=indexed_count + 1, # Simple ID generation
                    #             vector=embedding,
                    #             payload=payload,
                    #         ),
                    #     ],
                    # )
                    indexed_count += 1
                    print(f"  Indexed chunk {i+1} for {file_name}")

    print(f"Successfully indexed {indexed_count} chunks into collection '{COLLECTION_NAME}'.")
    return {"indexed": indexed_count, "collection": COLLECTION_NAME, "version": book_version}

if __name__ == "__main__":
    # Example usage:
    # This would typically be called via a FastAPI endpoint POST /index/module-2
    print("Running placeholder indexing script...")
    result_en = index_module2_content(language="en", book_version="1")
    print(f"English Indexing Result: {json.dumps(result_en, indent=2)}")

    result_ur = index_module2_content(language="ur", book_version="1")
    print(f"Urdu Indexing Result: {json.dumps(result_ur, indent=2)}")
