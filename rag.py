import json
import math
import os
from dataclasses import dataclass
from typing import List

from dotenv import load_dotenv
from google import genai

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY is not set in environment")

# Unified GenAI client
client = genai.Client(api_key=GEMINI_API_KEY)

# Allow override via .env; default to gemini-embedding-001
EMBED_MODEL = os.getenv("EMBED_MODEL", "gemini-embedding-001")

EMBEDDINGS_PATH = "data/embeddings.jsonl"
DOCS_DIR = "data/docs"


@dataclass
class Chunk:
    doc_path: str
    text: str
    embedding: List[float]


def _chunk_text(text: str, max_chars: int = 800) -> List[str]:
    #Very simple chunker: split on paragraphs and then merge until ~max_chars.
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    chunks: List[str] = []
    current = ""

    for p in paragraphs:
        # +1 for newline
        if len(current) + len(p) + 1 > max_chars:
            if current:
                chunks.append(current)
            current = p
        else:
            current = current + "\n" + p if current else p

    if current:
        chunks.append(current)

    return chunks


def embed_text(text: str) -> List[float]:
    #Get a single embedding vector from Gemini embeddings API.   
    result = client.models.embed_content(
        model=EMBED_MODEL,
        contents=text,
    )
    # The SDK returns an embeddings list; we take the first vector
    return result.embeddings[0].values


def cosine_similarity(a: List[float], b: List[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def build_corpus_embeddings(
    docs_dir: str = DOCS_DIR,
    out_path: str = EMBEDDINGS_PATH,
) -> None:
    """
    Indexs your notes for RAG.
    Walk docs_dir, read .txt/.md files, chunk them, embed each chunk,
    and save JSONL records with {doc_path, text, embedding}.
    """
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    with open(out_path, "w", encoding="utf-8") as f_out:
        for root, _, files in os.walk(docs_dir):
            for name in files:
                if not any(name.lower().endswith(ext) for ext in (".txt", ".md")):
                    continue

                full_path = os.path.join(root, name)
                with open(full_path, "r", encoding="utf-8") as f_in:
                    text = f_in.read()

                for chunk in _chunk_text(text):
                    emb = embed_text(chunk)
                    record = {
                        "doc_path": full_path,
                        "text": chunk,
                        "embedding": emb,
                    }
                    f_out.write(json.dumps(record) + "\n")


def load_corpus_embeddings(path: str = EMBEDDINGS_PATH) -> List[Chunk]:
    #Load precomputed embeddings from JSONL.
    chunks: List[Chunk] = []
    if not os.path.exists(path):
        return chunks

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            chunks.append(
                Chunk(
                    doc_path=obj["doc_path"],
                    text=obj["text"],
                    embedding=obj["embedding"],
                )
            )
    return chunks


def retrieve_top_k(
    query: str,
    corpus: List[Chunk],
    k: int = 5,
) -> List[str]:
    #Return top-k chunk texts most relevant to the query.
    if not corpus:
        return []

    query_emb = embed_text(query)
    scored = [
        (cosine_similarity(query_emb, c.embedding), c)
        for c in corpus
    ]
    scored.sort(key=lambda t: t[0], reverse=True)
    top = [c.text for _, c in scored[:k]]
    return top
