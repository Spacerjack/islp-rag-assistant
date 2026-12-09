import json
import numpy as np
import chromadb

client = chromadb.PersistentClient(path="chroma_db")

for size in [100, 200, 300]:
    with open(f"data/processed/chunks_{size}.json", encoding="utf-8") as f:
        chunks = json.load(f)
    emb = np.load(f"data/processed/embeddings_{size}.npy")
    assert len(chunks) == len(emb)

    name = f"islp_{size}"
    # start fresh so you can rerun this script safely
    try:
        client.delete_collection(name)
    except Exception:
        pass
    collection = client.create_collection(name=name, metadata={"hnsw:space": "cosine"})

    BATCH = 500
    for start in range(0, len(chunks), BATCH):
        part = chunks[start:start + BATCH]
        collection.add(
            ids=[str(c["chunk_id"]) for c in part],
            embeddings=emb[start:start + BATCH].tolist(),
            documents=[c["text"] for c in part],
            metadatas=[{
                "page_start": c["page_start"] if c["page_start"] is not None else -1,
                "page_end": c["page_end"] if c["page_end"] is not None else -1,
                "chunk_id": c["chunk_id"],
            } for c in part],
        )
    print(name, "stored:", collection.count())
    