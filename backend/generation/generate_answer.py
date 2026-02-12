from __future__ import annotations
import time
from typing import List, Dict, Any
from functools import lru_cache

from openai import OpenAI, OpenAIError
from fastapi import HTTPException, status

from common.settings import get_settings
from common.logging_config import logger

# client initialization with caching
@lru_cache(maxsize=1)
def get_openai_client() -> OpenAI:
    settings = get_settings()
    return OpenAI(api_key=settings.openai_api_key)

#gerates answers
def generate_answer(question: str, chunks: List[Dict[str, Any]]) -> str:
    settings = get_settings()
    client = get_openai_client()

    # join chunks with clear separators to help model distinguish sources
    context_text = "\n\n---\n\n".join(
        chunk.get("metadata", {}).get("text", "") for chunk in chunks
    )

    # prompt for gpt with explicit instructions to prevent hallucination and ensure faithfulness
    system_instruction = (
       """You are a helpful assistant for answering questions about Multiple Sclerosis research.
        Answer the question using ONLY the information in the provided context.
        If the context doesn't contain enough information to answer, say so clearly.
        Do not use external knowledge beyond what's in the context"""
    )

    # 3. User Prompt (The Data)
    user_message = f"Context:\n{context_text}\n\nQuestion: {question}"

    try:
        start_time = time.time()
        #api call to openai
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_message}
            ],
            temperature=0.0,
            max_tokens=512
        )
        
        duration = (time.time() - start_time) * 1000
        logger.info(f"OpenAI generation finished in {duration:.2f}ms")

        return response.choices[0].message.content.strip()

    except OpenAIError as e:
        logger.error(f"OpenAI API error: {e}")
        # in production, we might want to return a fallback message or retry
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI Generation service is currently unavailable."
        )