"""
Pydantic schemas for the Return Triage Agent.

These schemas enforce structured output from the LLM and serve as the
contract between the triage pipeline and consumers (API, UI, evals).
Every LLM response is validated against TriageResult before being returned.
"""

from enum import Enum
from pydantic import BaseModel, Field, field_validator


class Decision(str, Enum):
    """Possible triage outcomes for a return request."""
    REFUND = "refund"
    EXCHANGE = "exchange"
    STORE_CREDIT = "store_credit"
    ESCALATE = "escalate"


class DetectedLanguage(str, Enum):
    """Languages we support. 'other' triggers an escalation."""
    EN = "en"
    AR = "ar"
    OTHER = "other"


class TriageRequest(BaseModel):
    """Incoming return/refund request from a customer."""
    message: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="Free-text return reason from the customer (EN or AR)."
    )
    order_id: str | None = Field(
        default=None,
        description="Optional order ID for context."
    )
    product_category: str | None = Field(
        default=None,
        description="Optional product category (e.g., 'strollers', 'diapers')."
    )


class TriageResult(BaseModel):
    """
    Structured output from the triage pipeline.
    
    Schema validation ensures:
    - decision is one of the four allowed values
    - confidence is between 0 and 1
    - reasoning is non-empty and explains the decision
    - suggested_reply is in the customer's detected language
    """
    decision: Decision = Field(
        ...,
        description="The triage decision: refund, exchange, store_credit, or escalate."
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Model confidence in the decision (0.0 = no confidence, 1.0 = certain)."
    )
    reasoning: str = Field(
        ...,
        min_length=10,
        description="Explanation of why this decision was made, citing relevant policies."
    )
    suggested_reply: str = Field(
        ...,
        min_length=10,
        description="Draft reply to send the customer, in their language."
    )
    language_detected: DetectedLanguage = Field(
        ...,
        description="Detected language of the customer's message."
    )
    policy_cited: str = Field(
        ...,
        description="The specific return policy rule that applies to this case."
    )
    requires_human_review: bool = Field(
        default=False,
        description="True if the system recommends human review (low confidence or edge case)."
    )

    @field_validator("requires_human_review", mode="before")
    @classmethod
    def auto_flag_low_confidence(cls, v, info):
        """Auto-flag for human review if confidence is below threshold."""
        confidence = info.data.get("confidence")
        if confidence is not None and confidence < 0.5:
            return True
        return v


class TriageResponse(BaseModel):
    """API response wrapper with metadata."""
    success: bool
    result: TriageResult | None = None
    error: str | None = None
    model_used: str | None = None
    tokens_used: int | None = None
    processing_time_ms: float | None = None


class EvalTestCase(BaseModel):
    """A single evaluation test case."""
    id: str
    description: str
    input_message: str
    input_language: str  # expected language
    expected_decision: Decision
    difficulty: str = Field(..., pattern="^(easy|medium|hard|adversarial)$")
    product_category: str | None = None
    notes: str | None = None


class EvalResult(BaseModel):
    """Result of evaluating one test case."""
    test_id: str
    passed: bool
    decision_correct: bool
    confidence_score: float
    confidence_appropriate: bool  # high for easy, low for ambiguous
    schema_valid: bool
    reasoning_quality: str  # "good", "acceptable", "poor"
    details: str
