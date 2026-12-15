# AppliedAI Gateway: LiteLLM Quick Byte

A local LiteLLM gateway for a fictional "AppliedAI Bank". Teams call one endpoint with their own virtual key, and the gateway decides which models each team may use and how many requests per minute it may send.

## Overview

When several teams in an organisation use LLM providers directly, each team ends up holding provider API keys, with no common limit on which models are used or how much traffic is sent. This demo puts a LiteLLM proxy in front of the providers. The provider keys stay in the gateway, each team gets its own virtual key, and the gateway enforces the model list and rate limit for that key. The demo scripts send requests through the gateway so you can see what it accepts and what it rejects.

## Features

- An OpenAI-compatible endpoint on `http://localhost:4000`, served by the LiteLLM proxy running in Docker.
- Model groups in `config.yaml`:
  - `simple-chat-model`: two deployments under one name (`openai/gpt-4.1-mini` and `openai/gpt-4.1-nano`), spread by the router's `simple-shuffle` strategy.
  - `advanced-reasoning-model`: `anthropic/claude-sonnet-4-6`.
- Virtual keys per team, created in the Admin UI, each limited to a chosen set of models (Act 1).
- Requests-per-minute (RPM) limits per virtual key, set in the Admin UI (Act 2).
- Postgres 16 as the proxy's database, started by Docker Compose.
- The LiteLLM Admin UI at `http://localhost:4000/ui`.

## How it works

```mermaid
flowchart LR
    S[Team script<br/>openai SDK] -->|virtual key| G[LiteLLM proxy<br/>port 4000]
    G <--> DB[(Postgres)]
    G -->|simple-chat-model| O[OpenAI<br/>gpt-4.1-mini / nano]
    G -->|advanced-reasoning-model| A[Anthropic<br/>claude-sonnet-4-6]
```

The gateway checks the key first: the model must be on the key's list, and the key must be under its RPM limit. Requests that fail either check come back as an error with the gateway's status code and message. The provider keys (`CHAT_PROVIDER_API_KEY`, `ANTHROPIC_API_KEY`) are read from `.env` and are never given to the teams.

## Tech stack

- LiteLLM proxy (Docker image `ghcr.io/berriai/litellm:main-stable`)
- PostgreSQL 16 (Docker image `postgres:16`)
- Docker Compose
- Python scripts using `openai`, `python-dotenv`
- `requirements.txt` also lists `requests`, `pandas` and `matplotlib`. The demo scripts in this repository do not import them.

## Project structure

```
config.yaml                    LiteLLM proxy config: model groups, router, master key and database URL
docker-compose.yml             Postgres 16 and the LiteLLM proxy
.env.example                   Variable names for .env (copy it and fill in the values)
requirements.txt               Python packages for the demo scripts
demos/
  rate_limits/
    test_support_key.py        Support Copilot key, calls simple-chat-model
    test_fraud_key.py          Fraud Analyst key, calls advanced-reasoning-model
    test_intern_key.py         Intern Sandbox key, calls advanced-reasoning-model
docs/images/                   Empty folder (.gitkeep only)
```

## Requirements

- Docker (Docker Desktop on Mac or Windows). The proxy and the database run in containers.
- Python 3 (3.9 or later) for the demo scripts. LiteLLM runs inside Docker, so you do not install it on your machine.

## Getting started

### 1. Python environment for the demo scripts

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Secrets

```bash
cp .env.example .env
# edit .env: set LITELLM_MASTER_KEY (must start with sk-), LITELLM_SALT_KEY, provider keys
```

The `.env.example` file lists these variables:

- `LITELLM_MASTER_KEY`: must start with `sk-`. It is also the admin password for the `/ui` login.
- `LITELLM_SALT_KEY`: used to encrypt provider credentials stored in the database. Set it once and do not change it later.
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`: used by `docker-compose.yml` and the proxy.
- `CHAT_PROVIDER_API_KEY`, `ANTHROPIC_API_KEY`: provider keys.
- `SUPPORT_KEY`, `FRAUD_KEY`, `INTERN_KEY`: the team virtual keys, filled in after Act 1.

### 3. Start the gateway (Postgres and LiteLLM proxy)

First fill in the `TODO` model IDs in `config.yaml`, then:

```bash
docker compose up -d
docker compose ps            # db should be "healthy", litellm "running"
docker compose logs -f litellm   # watch startup; Ctrl+C to stop watching

# If you change config.yaml, restart litellm
docker compose restart litellm
```

On first start the proxy creates its database tables, which can take a minute. Wait until the logs show it is serving on port 4000. No Prisma or other setup is needed on your machine.

After editing `config.yaml`, apply it with `docker compose restart litellm`.

Then open http://localhost:4000/ui and log in with user `admin` and the master key as the password.

## Act 1: teams and virtual keys (done in the Admin UI)

Open http://localhost:4000/ui (user `admin`, password = your master key).

1. **Teams** page: create three teams named `Support Copilot`, `Fraud Analyst`, `Intern Sandbox`.
2. **Virtual Keys** page: click *Create New Key* once per team.
   - Set the *Team* to the matching team and give the key the same name as its alias.
   - Under *Models*, pick only what the team may use:
     - Support Copilot: `simple-chat-model`
     - Fraud Analyst: `simple-chat-model`, `advanced-reasoning-model`
     - Intern Sandbox: `simple-chat-model`
   - Copy the key when it is shown. It is displayed only once.
3. Paste the keys into `.env` as `SUPPORT_KEY`, `FRAUD_KEY`, `INTERN_KEY`.
4. Test each key with the scripts in `demos/rate_limits/`. From the project root with the venv active:

```bash
python demos/rate_limits/test_support_key.py
python demos/rate_limits/test_fraud_key.py
python demos/rate_limits/test_intern_key.py
```

Each script sends one request with its team's key and prints `ACCEPTED` with the answer, or `REJECTED` with the gateway's status code and message. With the model lists above:

- Support sends to `simple-chat-model`, which the Support key may use, so it should be accepted.
- Fraud sends to `advanced-reasoning-model`, which the Fraud key may use, so it should be accepted.
- Intern sends to `advanced-reasoning-model`, which the Intern key may not use, so it should be rejected. To see an accepted request for Intern, change `model` in `test_intern_key.py` to `simple-chat-model`.

The original guide for this step referred to a `demos/testing_virtual_keys/` folder. That folder is not in this repository.

UI labels may differ slightly between LiteLLM versions.

## Act 2: rate limits (set in the Admin UI)

1. **Virtual Keys** page: open each key and set its requests per minute (RPM) limit:
   - Support Copilot: 5
   - Fraud Analyst: 5
   - Intern Sandbox: 3
   (Look for a *Rate limits* / *RPM limit* field, usually under the key's settings. Labels vary by version.)
2. Run a script repeatedly within one minute:

```bash
python demos/rate_limits/test_support_key.py   # run 6 times: first 5 ACCEPTED, 6th REJECTED
python demos/rate_limits/test_fraud_key.py     # same as Support
python demos/rate_limits/test_intern_key.py    # run 4 times: first 3 ACCEPTED, 4th REJECTED
```

Each run prints `ACCEPTED` with the answer, or `REJECTED` with the gateway's real status code and message.
Wait a minute between rounds so the counters reset.

Note: `test_intern_key.py` calls `advanced-reasoning-model`, which the Intern Sandbox key cannot use under Act 1. Its runs will therefore be rejected for model access, not for the rate limit. To test the Intern RPM limit, change its `model` to `simple-chat-model` first.

## Testing

There is no automated test suite. The three scripts in `demos/rate_limits/` are the manual checks, and the gateway's responses are the result.

## Limitations

- This is a local demo. The proxy runs on `localhost`, and the Admin UI logs in with the master key.
- `config.yaml` still contains `TODO` comments, and `docker-compose.yml` uses the floating `main-stable` image tag with a note to pin a version later. Pin the image tag and check the model IDs before reusing the setup.
- The `config.yaml` comments describe the model IDs as placeholders. The values in the file are the ones the gateway uses.
- The Admin UI labels and the rate-limit fields differ between LiteLLM versions.
- The scripts send one fixed prompt each. They show accept and reject behaviour; they do not measure answer quality.
