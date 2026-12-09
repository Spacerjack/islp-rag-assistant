import numpy as np
import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("BAAI/bge-small-en-v1.5")
client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_collection("islp_200")
print("Chunks in collection:", collection.count())

query = "Represent this sentence for searching relevant passages: What is cross-validation?"
q = model.encode([query], normalize_embeddings=True)[0]

res = collection.query(query_embeddings=[q.tolist()], n_results=3)
for i in range(3):
    meta = res["metadatas"][0][i]
    print("distance", round(res["distances"][0][i], 3),
          "| similarity", round(1 - res["distances"][0][i], 3),
          "| pages", meta["page_start"], "-", meta["page_end"])
    print(res["documents"][0][i][:200], "\n")