import json
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("BAAI/bge-small-en-v1.5")

# 1. similar vs different sentences
a, b, c = model.encode(
    ["What is overfitting?",
     "Overfitting happens when a model fits noise in the training data.",
     "The capital of France is Paris."],
    normalize_embeddings=True)
print("related:  ", float(a @ b))
print("unrelated:", float(a @ c))

# 2. brute-force search over the 200-word chunks 
with open("data/processed/chunks_200.json", encoding="utf-8") as f:
    chunks = json.load(f)
emb = np.load("data/processed/embeddings_200.npy")

query = "Represent this sentence for searching relevant passages: What is cross-validation?"
q = model.encode([query], normalize_embeddings=True)[0]
scores = emb @ q
for idx in np.argsort(-scores)[:3]:
    c = chunks[idx]
    print(round(float(scores[idx]), 3), "pages", c["page_start"], "-", c["page_end"])
    print(c["text"][:200], "\n")