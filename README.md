# Gemini Quizzer — AI Quizzer with RAG

## Video

## Overview
Gemini Quizzer is a Python application that turns your own study notes into auto-generated quizzes. 
It supports both multiple-choice and short-answer questions, grades your answers, and explains why the correct answer works.

The app uses:
- Gemini for question generation and grading
- Retrieval-Augmented Generation (RAG) to ground quizzes in your notes
- A safety layer to filter unsafe or manipulative inputs
- Logging for telemetry
- An offline evaluation script to check prompt stability

---

## Key Features

✔ Generate quizzes based on topics  
✔ Retrieve relevant context from your notes using embeddings  
✔ Take quizzes interactively  
✔ Receive instant feedback and scoring  
✔ Telemetry logging of model calls  
✔ Offline evaluation framework  

---

## Project Layout

````
quizzer/
│
├── main.py # CLI interaction
├── llm_client.py # Gemini quiz generation + grading
├── rag.py # Embedding + similarity search
├── safety.py # Guardrails + input checks
├── telemetry.py # Logs per request
├── quiz_store.py # Save/load quizzes
├── eval_runner.py # Offline evaluation script
│
├── tests.json # Test definitions for eval_runner
├── requirements.txt
├── .env.example
├── README.md
│
├── data/
│ ├── docs/ # Study notes (seed files)
│ ├── quizzes/ # Generated quizzes
│ ├── results/ # Quiz attempt logs (optional)
│ └── embeddings.jsonl # Built by build_corpus_embeddings()
│
└── logs/
└── requests.log
````


## Setup Instructions

Install dependencies

pip install -r requirements.txt

Create your environment file

cp .env.example .env

Add study material
Place .txt or .md files in:

Data/docs/

Build embeddings (one-time or when docs change)

python -c "from rag import build_corpus_embeddings; build_corpus_embeddings()"

Run the Program

python main.cpp

## How the App Works

Generating a Quiz

The app retrieves relevant context from your notes using RAG, then prompts Gemini to create structured quiz questions.

Generated quizzes are printed to screen and saved inside:
data/quizzes/

Taking a Quiz

You can load any saved quiz, answer the questions, and see:

Correctness
Feedback
Explanations

For short answers, Gemini grades the response directly.