"""
FastAPI application for the Mumzworld Return Triage Agent.

Endpoints:
- GET  /          → serves the web UI
- POST /triage    → processes a return request
- POST /eval      → runs the evaluation suite
- GET  /health    → health check
"""

from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

from app.schemas import TriageRequest
from app.triage import triage_return

app = FastAPI(
    title="Mumzworld Return Triage Agent",
    description="AI-powered return/refund triage for Mumzworld customer service",
    version="1.0.0",
)

# Mount static files
STATIC_DIR = Path(__file__).parent.parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
async def serve_ui():
    """Serve the main web UI."""
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.post("/triage")
async def triage_endpoint(request: TriageRequest):
    """
    Process a return triage request.
    
    Accepts a customer's return message and returns a structured
    triage decision with confidence, reasoning, and suggested reply.
    """
    response = await triage_return(request)
    return response.model_dump()


@app.post("/eval")
async def run_eval_endpoint():
    """
    Run the evaluation suite and return results.
    
    This endpoint runs all test cases from data/test_cases.json
    through the triage pipeline and scores the results.
    """
    import json
    import asyncio
    from app.schemas import TriageRequest as TR

    test_cases_path = Path(__file__).parent.parent / "data" / "test_cases.json"
    
    if not test_cases_path.exists():
        return JSONResponse(
            status_code=404,
            content={"error": "test_cases.json not found"}
        )

    with open(test_cases_path, "r", encoding="utf-8") as f:
        test_cases = json.load(f)

    results = []
    passed = 0
    total = len(test_cases)

    for tc in test_cases:
        req = TR(
            message=tc["input_message"],
            product_category=tc.get("product_category"),
        )
        response = await triage_return(req)

        decision_correct = False
        confidence_appropriate = False
        schema_valid = response.success

        if response.success and response.result:
            r = response.result
            decision_correct = r.decision.value == tc["expected_decision"]
            
            # Check confidence appropriateness
            difficulty = tc.get("difficulty", "medium")
            if difficulty in ("easy",):
                confidence_appropriate = r.confidence >= 0.7
            elif difficulty in ("medium",):
                confidence_appropriate = 0.3 <= r.confidence <= 0.95
            elif difficulty in ("hard", "adversarial"):
                confidence_appropriate = r.confidence <= 0.7

            test_passed = decision_correct and schema_valid
            if test_passed:
                passed += 1

            results.append({
                "test_id": tc["id"],
                "description": tc["description"],
                "expected_decision": tc["expected_decision"],
                "actual_decision": r.decision.value,
                "confidence": r.confidence,
                "decision_correct": decision_correct,
                "confidence_appropriate": confidence_appropriate,
                "schema_valid": schema_valid,
                "passed": test_passed,
                "reasoning": r.reasoning,
                "suggested_reply": r.suggested_reply[:100] + "..." if len(r.suggested_reply) > 100 else r.suggested_reply,
                "policy_cited": r.policy_cited,
                "model_used": response.model_used,
                "processing_time_ms": response.processing_time_ms,
            })
        else:
            results.append({
                "test_id": tc["id"],
                "description": tc["description"],
                "expected_decision": tc["expected_decision"],
                "actual_decision": "ERROR",
                "confidence": 0,
                "decision_correct": False,
                "confidence_appropriate": False,
                "schema_valid": False,
                "passed": False,
                "reasoning": response.error or "Unknown error",
                "suggested_reply": "",
                "policy_cited": "",
                "model_used": response.model_used,
                "processing_time_ms": response.processing_time_ms,
            })

    # Save results
    results_path = Path(__file__).parent.parent / "evals" / "eval_results.json"
    results_path.parent.mkdir(exist_ok=True)
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump({
            "summary": {
                "total": total,
                "passed": passed,
                "accuracy": round(passed / total * 100, 1) if total > 0 else 0,
            },
            "results": results,
        }, f, indent=2, ensure_ascii=False)

    return {
        "summary": {
            "total": total,
            "passed": passed,
            "accuracy": round(passed / total * 100, 1) if total > 0 else 0,
        },
        "results": results,
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "mumzworld-return-triage"}
