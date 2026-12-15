# Production AI Engineering

Patterns for running LLM systems in production: gateways, context management, deterministic harnesses, human approval and intent routing.

These are learning projects, not production systems. I worked through each one while learning, and each folder has its own code, documentation and README.

| project | what it covers | stack |
|---|---|---|
| [AI Gateway Demo](ai-gateway-demo/) | A local LiteLLM gateway with per-team virtual keys, model access rules and rate limits. | LiteLLM, Postgres, Docker Compose, Python |
| [Context Engineering: Context Rot](context-engineering-context-rot/) | A notebook on how answer quality degrades as the context grows, and how schema-based compaction helps. | OpenAI `gpt-4o-mini`, Google Colab |
| [Harness Engineering: Banking](harness-engineering-banking/) | A banking agent wrapped in deterministic code that validates and controls what the LLM is allowed to do. | Google ADK, LiteLLM, OpenAI `gpt-4o-mini` |
| [Human-in-the-Loop](human-in-the-loop/) | A meeting assistant that pauses for approval before booking meetings or sending emails (LangGraph interrupts). | LangChain, LangGraph, FastAPI, Streamlit, Google APIs |
| [Intent Classification](intent-classification/) | Banking intent classification compared across classic ML, MiniLM embeddings, a fine-tuned transformer, a small language model and a hosted decision endpoint. | scikit-learn, sentence-transformers, Hugging Face Transformers |

## Running a project

Each project has its own README with the exact setup steps. The three Python projects follow the same pattern:

```bash
cd <project-folder>
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                # if the project has one; add your own API keys
```

The harness project keeps its environment file at `app/.env`. The two notebook projects run in Google Colab.

API keys are never committed. Projects that need keys have a `.env.example` listing the variable names, and `.env` is ignored by git. The Colab notebooks read their keys from Colab secrets instead.
