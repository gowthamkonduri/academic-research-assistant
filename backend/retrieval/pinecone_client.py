from __future__ import annotations

import time
from functools import lru_cache
from typing import Any, List, Dict, Optional, TYPE_CHECKING

# pinecone client library
from pinecone import Pinecone
from pinecone.exceptions import PineconeException

from common.settings import get_settings
from common.logging_config import logger

if TYPE_CHECKING:
    from pinecone.data.index import Index

# singleton pattern for Pinecone client
#initializes the Pinecone and resuing the same instance across the app to optimise resource usage and performance
@lru_cache(maxsize=1)
def get_pinecone_index() -> Index:
    settings = get_settings()
    logger.info(f"Initializing Pinecone client (Env: {settings.pinecone_env})")
    
    try:
        pc = Pinecone(api_key=settings.pinecone_api_key)
        index = pc.Index(settings.pinecone_index_name)
        
        # verify connection and index existence immediately
        stats = index.describe_index_stats()
        logger.info(f"Successfully connected to Pinecone. Index Stats: {stats}")
        
        return index
    except Exception as e:
        logger.critical(f"Failed to connect to Pinecone Index '{settings.pinecone_index_name}': {e}")
        raise

# query function with error handling and logging
def query_pinecone_index(
    index: Index,
    query_vector: List[float],
    top_k: int = 4,
    filter: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    try:
        start_time = time.time()
        
        # Execute query
        response = index.query(
            vector=query_vector,
            top_k=top_k,
            include_metadata=True,
            filter=filter or {},
        )
        
        duration = (time.time() - start_time) * 1000
        matches = response.get('matches', [])
        
        logger.debug(f"Pinecone query finished in {duration:.2f}ms. Found {len(matches)} matches.")
        
        return matches
    
    # pinecone exceptions
    except PineconeException as e:
        logger.error(f"Pinecone query failed: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error during vector search: {e}")
        raise