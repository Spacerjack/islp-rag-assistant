import json
import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-small-en-v1.5"
model = SentenceTransformer(MODEL_NAME)
print("Model:", MODEL_NAME)
print("Vector size:", model.get_sentence_embedding_dimension())
print("Max tokens per input:", model.max_seq_length)

tok = model.tokenizer
for size in [100, 200, 300]:
    with open(f"data/processed/chunks_{size}.json", encoding="utf-8") as f:
        chunks = json.load(f)
    texts = [c["text"] for c in chunks]

    # how many of the first 300 chunks are longer than the model's limit?
    lens = [len(tok.encode(t, add_special_tokens=True)) for t in texts[:300]]
    too_long = sum(l > model.max_seq_length for l in lens)
    print(f"size={size}: avg tokens {sum(lens)//len(lens)}, truncated {too_long}/{len(lens)}")

    emb = model.encode(texts, batch_size=32, normalize_embeddings=True, show_progress_bar=True)
    np.save(f"data/processed/embeddings_{size}.npy", emb)
    print(emb.shape)