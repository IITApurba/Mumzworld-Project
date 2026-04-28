# Mumzworld Return Triage Agent

**Track A: AI Engineering Intern**

An AI-powered return/refund triage system for Mumzworld that takes free-text customer messages (English or Arabic), classifies them into actionable decisions (`refund`, `exchange`, `store_credit`, `escalate`), and provides confidence scores, reasoning traces, policy citations, and suggested replies — all validated against a strict JSON schema.

---

## Quick Start (< 5 minutes)

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/mumzworld-return-triage.git
cd mumzworld-return-triage

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up API key (free)
copy .env.example .env
# Edit .env and add your OpenRouter API key
# Get one free at: https://openrouter.ai/keys

# 5. Run the server
uvicorn app.main:app --reload --port 8000

# 6. Open in browser
# http://localhost:8000
```

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Web UI (FastAPI + HTML/JS)         │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │ Input Form│  │ Result Card  │  │ Eval Dashboard│  │
│  │ (EN/AR)   │  │ w/ reasoning │  │ (run evals)   │  │
│  └──────────┘  └──────────────┘  └───────────────┘  │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│              Triage Pipeline (Python)                │
│                                                      │
│  1. Language Detection (Unicode heuristic)            │
│  2. Policy RAG: keyword-match retrieval (12 policies)│
│  3. LLM Classification with few-shot prompting       │
│  4. Pydantic Schema Validation (retry on failure)    │
│  5. Confidence Calibration + Human Review Flagging   │
│  6. Suggested Reply Generation (native EN/AR)        │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│          OpenRouter API (Free Models)                │
│  Primary: Meta Llama 3.3 70B Instruct               │
│  Fallback: DeepSeek Chat V3                         │
└─────────────────────────────────────────────────────┘
```

### Pipeline Walkthrough

1. **Language Detection**: Unicode-based heuristic detects EN vs AR vs other. Fast, deterministic, no external API needed.
2. **Policy Retrieval (RAG)**: 12 Mumzworld-style return policies scored by keyword overlap + category match. Top 3 injected into prompt.
3. **LLM Call**: System prompt with 6 few-shot examples + retrieved policies + customer message → structured JSON output.
4. **Schema Validation**: Pydantic v2 enforces enum decisions, confidence range [0,1], non-empty reasoning. Failed validation → retry with error feedback.
5. **Post-processing**: Auto-flags low-confidence (<0.5) results for human review. Overrides language detection if heuristic disagrees with LLM.

### AI Engineering Techniques Used

| Technique | Implementation |
|-----------|---------------|
| Structured output + schema validation | Pydantic v2 models, JSON mode, retry on failure |
| RAG (Retrieval-Augmented Generation) | Policy knowledge base with keyword retrieval |
| Uncertainty/confidence handling | Confidence scores, auto-escalation, human-review flags |
| Bilingual EN/AR support | Language detection, native Arabic prompting |
| Systematic evals | 16 test cases, automated scorer, difficulty levels |

---

## Evals

See [EVALS.md](EVALS.md) for the full evaluation framework, rubric, and all 16 test cases with results.

### Summary

| Metric | Target | Details |
|--------|--------|---------|
| Decision accuracy | 80%+ on easy, 60%+ on hard | Exact match against expected decision |
| Schema compliance | 100% | Every response validates against Pydantic schema |
| Confidence calibration | Appropriate per difficulty | High for easy, lower for adversarial |
| Arabic output | Native, not translated | Reviewed for natural phrasing |

### Running Evals

```bash
# Via the web UI: click "Evals" tab → "Run All Evals"
# Or via API:
curl -X POST http://localhost:8000/eval
# Or standalone:
python -m evals.run_evals
```

---

## Tradeoffs

See [TRADEOFFS.md](TRADEOFFS.md) for the full decision log.

### Key Decisions

- **Problem choice**: Return triage over gift finder or symptom checker — higher leverage for operations, clearer eval criteria, directly maps to revenue impact.
- **Free models over paid**: OpenRouter free tier (Llama 3.3 70B) is good enough for structured classification. Paid models would improve Arabic quality and edge cases.
- **Keyword RAG over embeddings**: 12 policies don't need a vector DB. Keyword matching is deterministic, debuggable, and free.
- **Retry on schema failure**: Rather than hoping the LLM formats correctly, we validate and retry with the error message. Adds latency but ensures production-quality output.

---

## Tooling

| Tool | Role |
|------|------|
| **Antigravity (Claude Opus 4.6)** | Primary coding assistant — wrote ~90% of code via pair-programming, iterated on prompts and architecture |
| **OpenRouter** | LLM gateway — free access to Llama 3.3 70B and DeepSeek V3 for classification |
| **Python + FastAPI** | Backend framework — async HTTP, Pydantic integration, auto-generated API docs |
| **Pydantic v2** | Schema validation — enforces structured output contract |
| **httpx** | Async HTTP client — calls OpenRouter API with retry logic |
| **Vanilla HTML/CSS/JS** | Frontend — no build step, dark theme with glassmorphism |

### How AI tools were used

- **Architecture design**: Claude Opus helped evaluate problem options and designed the pipeline architecture.
- **Code generation**: Most code generated via agentic pair-programming. I reviewed, tested, and corrected outputs.
- **Prompt engineering**: Iterated on the system prompt through 3-4 rounds. The few-shot examples and uncertainty rules were refined based on eval failures.
- **Where I stepped in**: Policy definitions (needed domain knowledge), eval test case design (adversarial cases required creative thinking), Arabic quality review.

---

## AI Usage Note

- **Claude Opus 4.6 via Antigravity**: Primary coding assistant for architecture, code generation, prompt engineering, and documentation. Used in agentic pair-programming mode.
- **OpenRouter + Llama 3.3 70B (free)**: Runtime LLM for classification, reasoning, and reply generation.
- **OpenRouter + DeepSeek V3 (free)**: Fallback model when primary is rate-limited.

---

## Time Log

| Phase | Time | Activity |
|-------|------|----------|
| Research & problem selection | ~30 min | Read brief, explored Mumzworld, evaluated problem options |
| Architecture & design | ~30 min | Designed pipeline, schema, RAG approach |
| Core implementation | ~2 hr | Backend pipeline, LLM client, policies, prompts |
| Web UI | ~45 min | Frontend with dark theme, result display, eval dashboard |
| Evals & testing | ~45 min | Test case design, eval runner, debugging |
| Documentation | ~30 min | README, EVALS.md, TRADEOFFS.md |
| **Total** | **~5 hr** | |

---

## Project Structure

```
mumzworld-return-triage/
├── README.md              # This file
├── EVALS.md               # Evaluation framework and results
├── TRADEOFFS.md           # Decision log and rationale
├── requirements.txt       # Python dependencies
├── .env.example           # API key template
├── app/
│   ├── main.py            # FastAPI app (endpoints)
│   ├── triage.py          # Core triage pipeline
│   ├── schemas.py         # Pydantic models
│   ├── policies.py        # Return policy knowledge base (RAG)
│   ├── llm_client.py      # OpenRouter API client
│   └── prompts.py         # System prompts
├── static/
│   ├── index.html         # Web UI
│   ├── style.css          # Styling
│   └── app.js             # Frontend logic
├── data/
│   └── test_cases.json    # 16 eval test cases
└── evals/
    ├── run_evals.py       # Eval runner
    └── eval_results.json  # Latest results (auto-generated)
```
