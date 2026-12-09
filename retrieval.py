# import chromadb
# from sentence_transformers import SentenceTransformer, CrossEncoder

# MODEL_NAME = "BAAI/bge-small-en-v1.5"
# RERANK_MODEL = "BAAI/bge-reranker-base"
# QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

# model = SentenceTransformer(MODEL_NAME)
# client = chromadb.PersistentClient(path="chroma_db")
# _reranker = None  # loaded only the first time rerank=True is used


# def get_reranker():
#     global _reranker
#     if _reranker is None:
#         _reranker = CrossEncoder(RERANK_MODEL)
#     return _reranker


# def retrieve(question, k=5, size=200, rerank=False, candidates=20):
#     """Return the k best chunks for a question, best first.

#     With rerank=True, fetch `candidates` chunks by vector search, re-score them
#     with a cross-encoder, and keep the top k. `similarity` is always the
#     original vector similarity, so the refusal threshold is unaffected.
#     """
#     collection = client.get_collection(f"islp_{size}")
#     q = model.encode([QUERY_PREFIX + question], normalize_embeddings=True)[0]
#     n = max(candidates, k) if rerank else k
#     res = collection.query(query_embeddings=[q.tolist()], n_results=n)

#     results = []
#     for i in range(len(res["ids"][0])):
#         meta = res["metadatas"][0][i]
#         results.append({
#             "text": res["documents"][0][i],
#             "page_start": meta["page_start"],
#             "page_end": meta["page_end"],
#             "similarity": 1 - res["distances"][0][i],
#         })

#     if rerank:
#         scores = get_reranker().predict([(question, r["text"]) for r in results])
#         for r, s in zip(results, scores):
#             r["rerank_score"] = float(s)
#         results.sort(key=lambda r: r["rerank_score"], reverse=True)
#         results = results[:k]
#     return results

import chromadb
from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-small-en-v1.5"
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

model = SentenceTransformer(MODEL_NAME)
client = chromadb.PersistentClient(path="chroma_db")


def retrieve(question, k=5, size=200):
    """Return the k best chunks for a question, best first."""
    collection = client.get_collection(f"islp_{size}")
    q = model.encode([QUERY_PREFIX + question], normalize_embeddings=True)[0]
    res = collection.query(query_embeddings=[q.tolist()], n_results=k)

    results = []
    for i in range(len(res["ids"][0])):
        meta = res["metadatas"][0][i]
        results.append({
            "text": res["documents"][0][i],
            "page_start": meta["page_start"],
            "page_end": meta["page_end"],
            "similarity": 1 - res["distances"][0][i],
        })
    return results