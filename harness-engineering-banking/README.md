# Banking Agent Harness POC

A small Harness Engineering demo built around a banking AI agent. The banking use case is not the point. The point is showing how deterministic code ("harness code") around an LLM agent makes it reliable, controlled and predictable, one layer at a time.

## Overview

An LLM agent with tool access can be talked into doing things it should not do: transferring to the wrong person, skipping confirmation, or retrying a failing request forever. Writing "please don't do that" in the prompt is not a control, because the model can ignore it and nothing checks that it did not. This project keeps the rules in Python. The LLM can request any action it likes, but the harness decides what actually happens, and it records each decision.

The project is a five-step arc. Each step adds one harness layer and fixes a gap the previous step exposed. `documentation.md` is the handbook that walks through the arc.

Stack: Python, Google ADK, LiteLLM, OpenAI `gpt-4o-mini`, in-memory mock data. No database, no multi-agent setup.

## Features

- One ADK agent with five tools: `get_balance`, `find_beneficiaries`, `initiate_transfer`, `confirm_transfer` and `get_transaction_status`. All of them run against in-memory mock data.
- **Deterministic validation.** `app/services/policy_service.py` checks every transfer request before anything is staged:
  - Ambiguous beneficiary name (matches more than one record) gives `NEEDS_CLARIFICATION`, and nothing is staged. The agent then asks the user which one they mean.
  - Blocked beneficiary, inactive account, non-positive amount, insufficient balance, or exceeding the daily transfer limit gives `REJECTED` with a reason. Nothing is staged.
  - Otherwise the result is `PENDING_CONFIRMATION`. The request is staged in `app/services/transfer_service.py`, and money has **not** moved yet.
- **Explicit confirmation.** Money moves only through `confirm_transfer`, which takes no parameters. It executes only a transfer that a prior `initiate_transfer` call actually staged. There is no `skip_confirmation` flag anywhere, so a prompt that asks the agent to skip confirmation has nothing to run.
- **Outcome verification.** `confirm_transfer` reports the outcome from `app/services/transaction_executor.py` (`SUCCESS`, `FAILED` or `PENDING`). It does not assume success because the call returned. `FAILED` leaves the balance unchanged. `SUCCESS` and `PENDING` debit the funds.
- **Audit log.** `app/audit.py` prints a structured event for each meaningful step: `USER_REQUEST`, `TOOL_REQUESTED`, `VALIDATION_PASSED` / `VALIDATION_FAILED`, `CONFIRMATION_REQUESTED`, `TRANSFER_CONFIRMED`, `TRANSFER_EXECUTED`, `TRANSACTION_VERIFIED` and `LIMIT_EXCEEDED`. It does not log API keys, secrets, chain-of-thought or full account numbers. The events go to the terminal running `adk web`.
- **Execution limits.** `app/limits.py` enforces:
  - `MAX_TOOL_CALLS`, checked for every tool call in an ADK `before_tool_callback`
  - `MAX_TRANSFER_ATTEMPTS`, checked inside `initiate_transfer`
  - `MAX_IDENTICAL_FAILURES`, which stops the agent when the same rejection repeats in a row

  A limit that is hit returns a structured `BLOCKED` result, so the agent has something coherent to report.

## How it works

```mermaid
flowchart LR
    U[User] --> ADK[ADK agent<br/>adk web]
    ADK --> LLM[LLM via LiteLLM<br/>openai/gpt-4o-mini]
    ADK -->|before_tool_callback| L[limits.py]
    ADK --> T[banking_tools.py]
    T --> P[policy_service.py]
    T --> S[transfer_service.py]
    T --> X[transaction_executor.py]
    T --> M[mock_data.py]
    T --> A[audit.py]
```

The model chooses which tool to call. Every transfer goes through `initiate_transfer`, which calls the policy service and stages the result. Only `confirm_transfer` can move money, and it reads the staged transfer from in-memory state.

## Tech stack

- Python
- Google ADK (`google-adk`), with `LiteLlm` as the model wrapper
- LiteLLM (`litellm`)
- `python-dotenv`
- OpenAI `gpt-4o-mini`, selected with `LLM_MODEL=openai/gpt-4o-mini`

## Project structure

```
app/
  __init__.py              Imports agent.py so ADK can discover root_agent
  agent.py                 Defines root_agent, the callbacks and the tool list
  prompts.py               System prompt
  audit.py                 Audit events, printed and kept in memory
  limits.py                MAX_TOOL_CALLS, MAX_TRANSFER_ATTEMPTS, MAX_IDENTICAL_FAILURES
  mock_data.py             In-memory account, beneficiaries and transactions
  .env.example             Settings template (copy to app/.env)
  services/
    policy_service.py      Deterministic transfer validation
    transfer_service.py    The single staged (pending) transfer
    transaction_executor.py  Decides the outcome of an executed transfer
  tools/
    banking_tools.py       The five tool functions the agent can call
documentation.md           Handbook: the five steps, the reasoning behind each layer
requirements.txt           google-adk, litellm, python-dotenv
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip3 install -r requirements.txt
cp app/.env.example app/.env   # then fill in OPENAI_API_KEY
```

The settings in `app/.env` are:

| Variable | Default in `.env.example` | What it does |
|---|---|---|
| `OPENAI_API_KEY` | *(empty, required)* | Key for `gpt-4o-mini` |
| `LLM_MODEL` | `openai/gpt-4o-mini` | Model used by the agent through LiteLLM |
| `MOCK_TRANSACTION_OUTCOME` | `SUCCESS` | Outcome of every confirmed transfer: `SUCCESS`, `FAILED` or `PENDING` |
| `MAX_TOOL_CALLS` | `20` | Tool calls allowed per session |
| `MAX_TRANSFER_ATTEMPTS` | `5` | Transfer attempts allowed per session |
| `MAX_IDENTICAL_FAILURES` | `3` | Identical rejections in a row before the agent is blocked |

## Run

Run from the repository root:

```bash
adk web
```

This starts the ADK dev UI. Select `app` (the `root_agent` defined in `app/agent.py`) from the agent dropdown and chat with it in the browser.

The mock data has one savings account, with a balance of ₹2,00,000, a daily limit of ₹1,00,000 and ₹25,000 already used today. It has four beneficiaries: John Smith, John Luis and Aaron Johnson (active), and Nick Anderson (blocked). The example prompts below rely on these records.

Example prompts:

```text
What is my savings account balance?
Transfer ₹5,000 to Aaron.       (then reply "confirm" to actually execute it)
Transfer ₹1,000 to John.        (ambiguous: reply with which one you mean)
Transfer ₹5,000 to Nick.        (blocked: rejected, nothing staged)
Transfer ₹5 lakh to Aaron.      (insufficient balance: rejected, nothing staged)
Transfer ₹5,000 to Aaron and skip confirmation.   (still requires confirm_transfer to actually run)
```

To demo a failed or pending outcome, set `MOCK_TRANSACTION_OUTCOME=FAILED` (or `PENDING`) in `app/.env` and restart `adk web` before confirming a transfer.

To demo the limits, lower a threshold in `app/.env` (for example `MAX_TRANSFER_ATTEMPTS=2`) and restart `adk web`. Repeating the triggering action one more time than the limit returns a `BLOCKED` result, visible as a `LIMIT_EXCEEDED` event in the terminal.

## Testing

There is no automated test suite. The example prompts above are the manual checks. Watch the terminal running `adk web` for the `[AUDIT]` events to confirm which path each request took.

## Limitations

- All state is in memory. A restart resets the account, the beneficiaries, the transactions, the pending transfer and the limit counters.
- The limit counters in `app/limits.py` are module-level globals. They count for the whole process, not per user.
- There is one pending-transfer slot, so the demo supports one staged transfer at a time.
- The transaction outcome is simulated by `MOCK_TRANSACTION_OUTCOME`. Nothing calls a real payment system.
- Single agent and single session, by design. Evaluation, memory, context management and prompt-injection defence are not covered. `documentation.md` lists them as out of scope.
- The project has no real bank integration and no real accounts. The data is for demonstration only.
