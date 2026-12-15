# AppliedAI Gateway: LiteLLM Quick Byte

A local LiteLLM gateway for a fictional "AppliedAI Bank". See [PLAN.md](PLAN.md).

## Layout

- `config.yaml`: LiteLLM proxy config (model groups)
- `demos/`: small standalone scripts, one folder per demo section (e.g. `demos/testing_virtual_keys/`)

## Requirements

- Docker (Docker Desktop on Mac/Windows). The proxy and the database run in containers.
- Any recent Python 3 (3.9+) for the demo scripts. The version does not matter: the scripts only need
  `openai`, `requests` and `python-dotenv`. LiteLLM itself runs inside Docker, so you do not install it.

## Setup

```bash
# 1. Python environment for the demo scripts
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Secrets
cp .env.example .env
# edit .env: set LITELLM_MASTER_KEY (must start with sk-), LITELLM_SALT_KEY, provider keys
```

## Start the gateway (Postgres + LiteLLM proxy)

First fill in the `TODO` model IDs in `config.yaml`, then:

```bash
docker compose up -d
docker compose ps            # db should be "healthy", litellm "running"
docker compose logs -f litellm   # watch startup; Ctrl+C to stop watching

#If you change config.yaml, restart litellm
docker compose restart litellm
```

On first start the proxy creates its database tables, which can take a minute. Wait until the logs
show it is serving on port 4000. No Prisma or other setup is needed on your machine.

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
4. Test each key. From the project root with the venv active:

```bash
python demos/testing_virtual_keys/test_support_key.py
python demos/testing_virtual_keys/test_fraud_key.py
python demos/testing_virtual_keys/test_intern_key.py
```

Each script asks `advanced-reasoning-model` for a short email draft. Fraud should succeed; Support and
Intern are only allowed `simple-chat-model`, so the gateway should reject them. Change `model` in a
script to `simple-chat-model` to see a success for those keys.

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
