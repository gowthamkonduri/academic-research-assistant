from __future__ import annotations

import time
from functools import lru_cache
from typing import List, Union

from openai import OpenAI, OpenAIError

from common.settings import get_settings
from common.logging_config import logger

# singleton pattern for OpenAI client
@lru_cache(maxsize=1)
def get_openai_client() -> OpenAI:
    settings = get_settings()
    return OpenAI(api_key=settings.openai_api_key)

#generates embeddings for given text input
def embed_text( text: Union[str, List[str]], 
    model: str = "text-embedding-3-small"
) -> Union[List[float], List[List[float]]]:
    
    client = get_openai_client()
    
    # ensures always list for API's
    is_single = isinstance(text, str)
    inputs = [text] if is_single else text

    # Remove newlines which can negatively affect performance for some models
    inputs = [t.replace("\n", " ") for t in inputs]

    try:
        start_time = time.time()
        
        response = client.embeddings.create(
            input=inputs,
            model=model,
        )
        
        duration = (time.time() - start_time) * 1000
        
        # log only if it takes significant time (>1s) or is a large batch
        if len(inputs) > 1 or duration > 1000:
            logger.info(f"Generated {len(inputs)} embeddings in {duration:.2f}ms")

        # extract embeddings from response
        embeddings = [data.embedding for data in response.data]
        
        # return single embedding if input was a string, else return list
        return embeddings[0] if is_single else embeddings

    except OpenAIError as e:
        logger.error(f"OpenAI Embedding API failed: {e}")
        raise