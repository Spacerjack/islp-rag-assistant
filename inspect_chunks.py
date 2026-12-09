import json

with open("data/processed/chunks_300.json", encoding="utf-8") as f:
    chunks = json.load(f)

# find a chunk from the Python labs (it contains code prompts like "In [3]:")
lab_chunks = [c for c in chunks if "In [" in c["text"]]
print("Chunks containing code:", len(lab_chunks))
c = lab_chunks[5]
print("Pages:", c["page_start"], "-", c["page_end"])
print(c["text"][:800])

# a chunk from a math-heavy part (search for a formula word)
math_chunks = [c for c in chunks if "RSS" in c["text"] or "β" in c["text"]]
print("Math chunks:", len(math_chunks))
c = math_chunks[3]
print("Pages:", c["page_start"], "-", c["page_end"])
print(c["text"][:800])