"""
Core triage pipeline: the main entry point for processing return requests.

Pipeline steps:
1. Detect language (EN/AR/other) via heuristic
2. Retrieve relevant return policies (RAG)
3. Build prompt with policies and customer context
4. Call LLM for structured classification
5. Validate response against Pydantic schema
6. Post-process: auto-flag low confidence for human review

If schema validation fails, we retry once with error feedback.
"""

import time
import re
from pydantic import ValidationError

from app.schemas import TriageRequest, TriageResult, TriageResponse, DetectedLanguage
from app.policies import retrieve_relevant_policies, format_policies_for_prompt
from app.prompts import SYSTEM_PROMPT, build_triage_prompt
from app.llm_client import call_llm, parse_json_response


def detect_language(text: str) -> str:
    """
    Simple language detection heuristic.
    
    Uses Unicode character ranges to detect Arabic script.
    Not as robust as a dedicated library, but avoids an extra dependency
    and works well enough for EN vs AR classification.
    
    Returns: "en", "ar", or "other"
    """
    # Count Arabic characters (Unicode range for Arabic script)
    arabic_chars = len(re.findall(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]', text))
    latin_chars = len(re.findall(r'[a-zA-Z]', text))
    total = arabic_chars + latin_chars

    if total == 0:
        return "other"
    
    arabic_ratio = arabic_chars / total
    if arabic_ratio > 0.3:
        return "ar"
    elif latin_chars > 0:
        return "en"
    return "other"


async def triage_return(request: TriageRequest) -> TriageResponse:
    """
    Main triage pipeline. Takes a TriageRequest, returns a TriageResponse.
    
    This is the core function that orchestrates all components:
    language detection → policy retrieval → LLM call → validation.
    """
    start_time = time.time()
    
    try:
        # Step 1: Detect language
        detected_lang = detect_language(request.message)
        
        # Step 2: Retrieve relevant policies (RAG)
        policies = retrieve_relevant_policies(
            message=request.message,
            product_category=request.product_category,
        )
        policies_text = format_policies_for_prompt(policies, language=detected_lang)
        
        # Step 3: Build prompt
        user_prompt = build_triage_prompt(
            customer_message=request.message,
            policies_text=policies_text,
            order_id=request.order_id,
            product_category=request.product_category,
        )
        
        # Step 4: Call LLM
        llm_response = await call_llm(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
        )
        
        # Step 5: Parse and validate response
        parsed = parse_json_response(llm_response["content"])
        
        # Try to validate against schema
        try:
            result = TriageResult(**parsed)
        except ValidationError as ve:
            # Retry once with error feedback
            error_feedback = f"\n\nYour previous response had validation errors:\n{ve}\n\nPlease fix and return valid JSON."
            retry_response = await call_llm(
                system_prompt=SYSTEM_PROMPT,
                user_prompt=user_prompt + error_feedback,
            )
            parsed_retry = parse_json_response(retry_response["content"])
            result = TriageResult(**parsed_retry)
            llm_response = retry_response  # update for metadata
        
        # Step 6: Post-processing
        # Override language_detected with our heuristic if LLM got it wrong
        if detected_lang in ("en", "ar"):
            result.language_detected = DetectedLanguage(detected_lang)
        
        elapsed_ms = (time.time() - start_time) * 1000
        
        return TriageResponse(
            success=True,
            result=result,
            model_used=llm_response["model_used"],
            tokens_used=llm_response["tokens_used"],
            processing_time_ms=round(elapsed_ms, 1),
        )
    
    except ValueError as e:
        elapsed_ms = (time.time() - start_time) * 1000
        return TriageResponse(
            success=False,
            error=str(e),
            processing_time_ms=round(elapsed_ms, 1),
        )
    except Exception as e:
        elapsed_ms = (time.time() - start_time) * 1000
        return TriageResponse(
            success=False,
            error=f"Unexpected error: {str(e)}",
            processing_time_ms=round(elapsed_ms, 1),
        )
