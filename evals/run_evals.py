"""
Standalone evaluation runner for the Return Triage Agent.

Usage:
    python -m evals.run_evals

Runs all test cases from data/test_cases.json through the triage pipeline,
scores each result, and outputs a detailed report.
"""

import asyncio
import json
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.schemas import TriageRequest
from app.triage import triage_return


async def run_evaluation():
    """Run all test cases and produce scored results."""
    test_cases_path = Path(__file__).parent.parent / "data" / "test_cases.json"
    results_path = Path(__file__).parent / "eval_results.json"

    with open(test_cases_path, "r", encoding="utf-8") as f:
        test_cases = json.load(f)

    print(f"\n{'='*60}")
    print(f"  Mumzworld Return Triage Agent — Evaluation Suite")
    print(f"  Running {len(test_cases)} test cases...")
    print(f"{'='*60}\n")

    results = []
    passed = 0

    for i, tc in enumerate(test_cases):
        test_id = tc["id"]
        print(f"[{i+1}/{len(test_cases)}] {test_id}: {tc['description']}...", end=" ", flush=True)

        req = TriageRequest(
            message=tc["input_message"],
            product_category=tc.get("product_category"),
        )
        
        response = await triage_return(req)

        if response.success and response.result:
            r = response.result
            decision_correct = r.decision.value == tc["expected_decision"]
            
            difficulty = tc.get("difficulty", "medium")
            if difficulty == "easy":
                confidence_ok = r.confidence >= 0.7
            elif difficulty == "medium":
                confidence_ok = 0.3 <= r.confidence <= 0.95
            else:
                confidence_ok = r.confidence <= 0.7

            test_passed = decision_correct
            if test_passed:
                passed += 1
                print(f"PASS (decision={r.decision.value}, conf={r.confidence:.2f})")
            else:
                print(f"FAIL (expected={tc['expected_decision']}, got={r.decision.value}, conf={r.confidence:.2f})")

            results.append({
                "test_id": test_id,
                "description": tc["description"],
                "difficulty": difficulty,
                "expected": tc["expected_decision"],
                "actual": r.decision.value,
                "confidence": r.confidence,
                "decision_correct": decision_correct,
                "confidence_appropriate": confidence_ok,
                "schema_valid": True,
                "passed": test_passed,
                "reasoning": r.reasoning,
                "policy_cited": r.policy_cited,
                "language_detected": r.language_detected.value,
                "requires_human_review": r.requires_human_review,
                "model_used": response.model_used,
                "time_ms": response.processing_time_ms,
            })
        else:
            print(f"ERROR ({response.error})")
            results.append({
                "test_id": test_id,
                "description": tc["description"],
                "difficulty": tc.get("difficulty", "medium"),
                "expected": tc["expected_decision"],
                "actual": "ERROR",
                "confidence": 0,
                "decision_correct": False,
                "confidence_appropriate": False,
                "schema_valid": False,
                "passed": False,
                "reasoning": response.error or "Unknown error",
                "policy_cited": "",
                "language_detected": "",
                "requires_human_review": True,
                "model_used": response.model_used,
                "time_ms": response.processing_time_ms,
            })

    # Summary
    total = len(test_cases)
    accuracy = round(passed / total * 100, 1) if total > 0 else 0
    
    print(f"\n{'='*60}")
    print(f"  RESULTS: {passed}/{total} passed ({accuracy}%)")
    print(f"{'='*60}")
    
    # Breakdown by difficulty
    for diff in ["easy", "medium", "hard", "adversarial"]:
        diff_results = [r for r in results if r["difficulty"] == diff]
        if diff_results:
            diff_passed = sum(1 for r in diff_results if r["passed"])
            print(f"  {diff:>12}: {diff_passed}/{len(diff_results)}")

    # Save results
    output = {"summary": {"total": total, "passed": passed, "accuracy": accuracy}, "results": results}
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"\nDetailed results saved to: {results_path}")
    return output


if __name__ == "__main__":
    asyncio.run(run_evaluation())
