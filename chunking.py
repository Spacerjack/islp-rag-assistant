import json
import os

IN_PATH = "data/processed/pages.json"


def chunk_pages(pages, size, overlap):
    """Slide a window of `size` words over the whole book; step = size - overlap."""
    words = []          # every word in the book
    word_pages = []     # printed page of each word
    for p in pages:
        for w in p["text"].split():
            words.append(w)
            word_pages.append(p["page"])

    step = size - overlap
    chunks = []
    for start in range(0, len(words), step):
        piece = words[start:start + size]
        if len(piece) < size // 4 and chunks:   # tiny leftover at the end: skip
            break
        pgs = [x for x in word_pages[start:start + size] if x is not None]
        chunks.append({
            "chunk_id": len(chunks),
            "text": " ".join(piece),
            "page_start": pgs[0] if pgs else None,
            "page_end": pgs[-1] if pgs else None,
            "n_words": len(piece),
        })
    return chunks


with open(IN_PATH, encoding="utf-8") as f:
    pages = json.load(f)

os.makedirs("data/processed", exist_ok=True)

for size in [100, 200, 300]:
    overlap = size // 5          # 20% overlap
    chunks = chunk_pages(pages, size, overlap)
    out = f"data/processed/chunks_{size}.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
    print(f"size={size} overlap={overlap}: {len(chunks)} chunks -> {out}")

# --- inspect one setting ---
chunks = chunk_pages(pages, 200, 40)
print("Sample chunk:", chunks[100]["page_start"], "-", chunks[100]["page_end"])
print(chunks[100]["text"][:500])
