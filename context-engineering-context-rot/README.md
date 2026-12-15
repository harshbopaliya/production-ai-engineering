# Context Engineering: Context Rot

A Colab notebook that shows how an agent's answer can get worse as its context fills with low-value tool output, and how schema-based compaction keeps the important facts.

## Overview

An agent that investigates a problem calls tools repeatedly, and every tool result is added to the conversation. After a few steps the context holds thousands of lines of logs, configuration dumps and metrics. The relevant fact can still be in there, but the model has to find it among the noise, and a more recent, confident-looking signal can pull its answer the wrong way. The notebook calls this **context rot**. It is a different problem from running out of context window.

The notebook simulates an incident: a payment service is throwing intermittent 5xx errors. The real root cause is a connection timeout changed from 300 ms to 30 ms in an early configuration dump. A cache-service memory anomaly appears later as a decoy. The notebook sends the full investigation to `gpt-4o-mini`, then compares that with a compacted version of the same investigation.

## What the notebook does

- Builds a 16-step investigation transcript in standard chat-completions tool-calling format. Four steps return large generated outputs:
  - a configuration dump of about 1,500 lines, with the timeout change in the middle
  - a payment-service log dump of about 1,500 lines, with five sparse `ERROR` lines
  - a latency sample dump
  - an APM anomaly report, with 800 metric lines and a closing anomaly line about cache-service memory
- Shows the transcript, then sends the full history with one more question to `gpt-4o-mini` and prints the input token count.
- Checks each answer with a keyword test (`check_answer`). It reports whether the answer names the configuration timeout, and whether it falls for the memory-leak decoy.
- Creates a compacted state with a fixed JSON schema: `root_cause_candidates` (candidate and evidence), `checks_completed` and `open_questions`. The compaction prompt asks the model to list every candidate, including ones that conflict.
- Asks the same question again using only the compacted state, and runs the same check.
- Discusses a sliding-window approach (keep only the last few tool calls) and why it can keep the decoy and drop the real cause.

## Tech stack

- Python, run in Google Colab
- `openai` Python SDK, with `gpt-4o-mini`
- `google.colab.userdata` to read the `OPENAI_API_KEY` secret

## Project structure

```
Context_Engineering_Context_Rot.ipynb   The notebook: markdown explanations, simulated data, baseline, sliding window, compaction
```

## Getting started

The notebook is written for Google Colab.

1. Open `Context_Engineering_Context_Rot.ipynb` in Colab.
2. Add your OpenAI key to Colab secrets with the name `OPENAI_API_KEY`.
3. Run the cells in order. The first code cell installs `openai`.

The notebook reads the key with `userdata.get('OPENAI_API_KEY')`, which only works in Colab. To run it elsewhere, replace that line with another way of loading the key.

## Testing

There are no automated tests. `check_answer` is a keyword heuristic that prints two booleans for each answer. The notebook is a demonstration to run and read, not a benchmark.

## Limitations

- The incident data is simulated and generated in code. It is not from a real system.
- One model (`gpt-4o-mini`) and one scenario. Results will vary between runs and models, so re-run the cells to see the behaviour yourself.
- `check_answer` matches keywords such as "timeout", "connection", "300" and "memory leak". It does not judge the reasoning in the answer.
- Compaction calls can return something other than the expected JSON. The notebook's note says to re-run the cell. Handling this reliably is treated as a separate harness problem.
- The sliding-window approach is described, not implemented.
