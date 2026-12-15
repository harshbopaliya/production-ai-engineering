# Production AI Engineering

Patterns for running LLM systems in production: gateways, context management, deterministic harnesses, human approval and intent routing.

These are projects I worked through while learning, one folder per project. Each folder has its own
code, `requirements.txt` and documentation.

| project | what it covers |
|---|---|
| [AI Gateway Demo](ai-gateway-demo/) | A local LiteLLM gateway with per-team virtual keys and rate limits. |
| [Context Engineering: Context Rot](context-engineering-context-rot/) | A notebook on how answer quality degrades as the context grows, and how to manage it. |
| [Harness Engineering: Banking](harness-engineering-banking/) | A banking agent wrapped in deterministic code that validates and controls what the LLM is allowed to do. |
| [Human-in-the-Loop](human-in-the-loop/) | A meeting assistant that pauses for approval before booking meetings or sending emails (LangGraph interrupts). |
| [Intent Classification](intent-classification/) | Banking intent classification compared across classic ML, MiniLM embeddings, a fine-tuned transformer and a small language model. |

## Running a project

```bash
cd <project-folder>
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                # if the project has one; add your own API keys
```

API keys are never committed: each project that needs them has a `.env.example` listing the
variable names, and `.env` is in `.gitignore`.
