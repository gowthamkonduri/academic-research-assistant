import hashlib
import logging
import sys
from pathlib import Path
from typing import List, Dict, Any
from common.logging_config import logger

import pymupdf  # PyMuPDF
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Internal modules
from retrieval.openai_embed import embed_text
from retrieval.pinecone_client import get_pinecone_index
from common.settings import get_settings

logger = logging.getLogger(__name__)

#generates a unique ID for each chunk based on its content and source metadata
def generate_chunk_id(content: str, source: str, page: int) -> str:

    raw_id = f"{source}_{page}_{content}"
    return hashlib.md5(raw_id.encode()).hexdigest()

#loads a PDF, extracts text, splits into chunks, and prepares data for embedding and indexing
def process_pdf(file_path: Path) -> List[Dict[str, Any]]:
    chunks_with_metadata = []
    
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )

    try:
        doc = pymupdf.open(file_path)
        logger.info(f"Processing file: {file_path.name} (Pages: {len(doc)})")
        
        for page_num, page in enumerate(doc, start=1):
            text = page.get_text()
            if not text.strip():
                continue
            
            page_chunks = splitter.split_text(text)
            
            for chunk_text in page_chunks:
                chunks_with_metadata.append({
                    "id": generate_chunk_id(chunk_text, file_path.name, page_num),
                    "values": None,  # Placeholder for embedding
                    "metadata": {
                        "text": chunk_text,
                        "source_name": file_path.name,
                        "page": str(page_num),
                        "char_length": len(chunk_text)
                    }
                })
        
        doc.close()
        
    except Exception as e:
        logger.error(f"Failed to process file {file_path.name}: {str(e)}", exc_info=True)
        return []

    return chunks_with_metadata


def batch_iterate(lst, batch_size):
    """Helper to yield chunks of data"""
    for i in range(0, len(lst), batch_size):
        yield lst[i : i + batch_size]

def ensure_index_exists():
    """Create Pinecone index if it doesn't exist"""
    settings = get_settings()
    from pinecone import Pinecone, ServerlessSpec
    
    pc = Pinecone(api_key=settings.pinecone_api_key)
    index_name = settings.pinecone_index_name
    
    # Check if index exists
    existing_indexes = [idx.name for idx in pc.list_indexes()]
    
    if index_name in existing_indexes:
        logger.info(f"✅ Index '{index_name}' already exists")
        return pc.Index(index_name)
    
    # Create new index
    logger.info(f"🔨 Creating index '{index_name}'...")
    pc.create_index(
        name=index_name,
        dimension=1536,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1")
    )
    
    logger.info("⏳ Waiting 60 seconds for index initialization...")
    import time
    time.sleep(60)
    
    logger.info("✅ Index created and ready!")
    return pc.Index(index_name)


def ingest_documents():
    settings = get_settings()
    try:
        index = ensure_index_exists()
    except Exception as e:
        logger.critical(f"Failed to initialise Pinecone client: {e}")
        sys.exit(1)

    #load PDF's and extract text
    logger.info(f"Scanning directory: {settings.data_root}")
    pdf_files = list(settings.data_root.glob("*.pdf"))
    
    if not pdf_files:
        logger.warning(f"No PDF files found in {settings.data_root}")
        return

    logger.info(f"Found {len(pdf_files)} PDFs. Starting text extraction.")
    
    all_chunks = []
    for pdf_file in pdf_files:
        all_chunks.extend(process_pdf(pdf_file))

    if not all_chunks:
        logger.warning("No valid text extracted from documents. Aborting.")
        return

    logger.info(f"Extraction complete. Total chunks to ingest: {len(all_chunks)}")
    
    #embed and upsert in batches
    BATCH_SIZE = 10
    total_batches = (len(all_chunks) + BATCH_SIZE - 1) // BATCH_SIZE
    
    for batch_idx, batch in enumerate(batch_iterate(all_chunks, BATCH_SIZE), start=1):
        try:
            #generate embeddings for the whole batch in one API call
            texts_to_embed = [item["metadata"]["text"] for item in batch]
            embeddings = embed_text(texts_to_embed)
            
            vectors_to_upsert = []

            for i, item in enumerate(batch):
                vectors_to_upsert.append({
                    "id": item["id"],
                    "values": embeddings[i],
                    "metadata": item["metadata"]
                })
      
            if vectors_to_upsert:
                index.upsert(vectors=vectors_to_upsert)
            
            logger.info(f"Batch {batch_idx}/{total_batches}: Upserted {len(vectors_to_upsert)} chunks.")
            
        except Exception as e:
            logger.error(f"Failed to upload batch {batch_idx}: {str(e)}", exc_info=True)

    logger.info(f"Ingestion process finished. Total documents indexed: {len(pdf_files)}")


if __name__ == "__main__":
    ingest_documents()