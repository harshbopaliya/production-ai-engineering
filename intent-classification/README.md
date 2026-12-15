# Banking Intent Classification

Five ways to classify a banking customer's message into one of three intents (`Accounts`, `Transaction`, `Service Request`), compared side by side in Google Colab notebooks: classic ML, sentence embeddings, a fine-tuned transformer, a small instruction-tuned language model and a hosted decision endpoint.

## Overview

A banking assistant has to decide what a customer wants before it can act: a balance question, a question about a payment, or a request to change something on the account. This folder works through that routing problem with several approaches, from a simple linear model to an LLM prompt, using the same kind of query in each. The aim is to compare how much training data, compute and setup each approach needs, and how it behaves on the same examples.

## The intents

| Intent | What it covers |
|---|---|
| `Accounts` | Balance enquiries, account details, account number, account status, account type |
| `Transaction` | Debits, credits, payments, transfers, transaction history, bank statements, explanations of a transaction |
| `Service Request` | Cheque book requests, KYC updates, address, mobile number or email changes, nominee updates, account maintenance |

## Features

Each notebook is self-contained and follows the same idea: load or define examples, classify a few test queries, and print the predicted intent with its confidence or similarity.

| Notebook | Approach | Model or library | Data it uses |
|---|---|---|---|
| `Intent_Classification_ML.ipynb` | TF-IDF (1–2 word n-grams, sublinear TF) with logistic regression (`C=5.0`) | scikit-learn | The CSV, stratified 80/20 split with `random_state=42` |
| `Intent_Classification_Semantic_MiniLM.ipynb` | Cosine similarity between the query embedding and example sentences for each intent. The intent with the highest similarity wins. | `sentence-transformers/all-MiniLM-L6-v2` | 12 to 14 hand-written example sentences per intent, defined in the notebook |
| `intent_classification_transformer.ipynb` | Fine-tunes `distilbert-base-uncased` for three-way sequence classification (4 epochs, learning rate 2e-5, batch size 8) | Hugging Face `transformers`, `datasets`, `Trainer` | The CSV, stratified 80/20 split with `random_state=42` |
| `Intent_Classification_SLM.ipynb` | Prompts `Qwen/Qwen2.5-1.5B-Instruct` with the three intent descriptions and asks for one label (greedy decoding, up to 10 new tokens) | Hugging Face `transformers`, `accelerate`, `torch` | One example query |
| `Intent_Classification_Jev.ipynb` | Sends the query and the three intent descriptions to a hosted decision endpoint on OpenRouter (`typesafe/jev-1.14`), which returns a choice and per-intent probabilities | `requests`, an OpenRouter API key | One example query |

The dataset, `banking_intent_dataset_450.csv`, has 450 rows with two columns, `intent` and `text`. There are 150 rows for each intent.

## Project structure

```
banking_intent_dataset_450.csv                  Labelled data: 450 rows, columns intent and text
Intent_Classification_ML.ipynb                  TF-IDF + logistic regression
Intent_Classification_Semantic_MiniLM.ipynb     Sentence embeddings + similarity to examples
intent_classification_transformer.ipynb        Fine-tuned DistilBERT
Intent_Classification_SLM.ipynb                 Small instruction-tuned LLM with a classification prompt
Intent_Classification_Jev.ipynb                 Hosted decision endpoint via OpenRouter
```

## Getting started

The notebooks are written for Google Colab. Each one starts with its own install cell.

1. Open the notebook in Colab.
2. For `Intent_Classification_ML.ipynb` and `intent_classification_transformer.ipynb`, the code reads `./sample_data/banking_intent_dataset_450.csv`. Upload `banking_intent_dataset_450.csv` to the `sample_data/` folder of the Colab runtime, or change the path in the notebook.
3. For `Intent_Classification_Jev.ipynb`, add your OpenRouter key to Colab secrets as `OPENROUTER_API_KEY`. The notebook reads it with `userdata.get("OPENROUTER_API_KEY")`.
4. The SLM notebook downloads a model of about 3 GB. The MiniLM notebook downloads a model of about 91 MB. The first run of each downloads them.
5. Run the cells in order.

To run the notebooks outside Colab, install the packages each notebook imports. The Colab-only lines (`google.colab.userdata`) need to be changed to load the key another way.

## Results

The saved output of `Intent_Classification_ML.ipynb` shows `Accuracy: 0.91` on the 90-row test split. This is the only aggregate accuracy figure in the notebooks. The other notebooks print the predicted intent and confidence or similarity for a few individual queries. Their saved outputs are not an evaluation, and the numbers will change between runs and models.

## Testing

There are no automated tests. Each notebook prints predictions for a small set of queries, which you can check by reading them.

## Limitations

- The dataset is small: 450 rows, 150 per intent, and three intents. The notebooks evaluate on one split, with no cross-validation.
- The MiniLM, SLM and Jev notebooks classify a few example queries. They do not have a test set and do not report accuracy.
- The MiniLM notebook uses only the example sentences written into it. It does not read the CSV.
- The SLM prompt tells the model to answer `unknown` when it is not confident. The notebook prints the raw response and does not check it against the three labels.
- The Jev notebook depends on a hosted endpoint and a model that OpenRouter serves. Its behaviour, cost and availability are outside this repository.
- The Colab-specific key loading and `!pip install` lines need changing to run locally.
