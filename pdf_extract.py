import json
import os
import re
import pymupdf

PDF_PATH = "data/raw/ISLP.pdf"
OUT_PATH = "data/processed/pages.json"

LIGATURES = {"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl"}


def get_page_number(text):
    """Return (printed page number or None, text with the header removed)."""
    lines = text.split("\n")
    checked = 0
    for idx, line in enumerate(lines):
        s = line.strip()
        if not s:
            continue
        checked += 1
        if checked > 3:
            break

        # Case 1: a line that is only the number ("41" or "92")
        if re.fullmatch(r"\d{1,3}", s):
            rest = lines[:idx] + lines[idx + 1:]
            # the title line next to the number is also part of the header
            for j in (idx - 1, idx):
                if 0 <= j < len(rest) and rest[j].strip():
                    if len(rest[j]) < 60 and re.match(r"^(\d+\.\d* ?.+|[A-Z][A-Za-z ]+)$", rest[j].strip()):
                        rest = rest[:j] + rest[j + 1:]
                    break
            return int(s), "\n".join(rest).strip()

        # Case 2: number and title on one line ("40 2. Statistical Learning"
        # or "2.3 Lab: Introduction to Python 41"), first 2 lines only
        if checked <= 2:
            m = re.match(r"^(\d{1,3}) (\d+\. .+)$", s) or re.match(r"^(\d+\.\d+ .+|\d+\. .+) (\d{1,3})$", s)
            if m:
                num = m.group(1) if m.group(1).isdigit() else m.group(2)
                rest = lines[:idx] + lines[idx + 1:]
                return int(num), "\n".join(rest).strip()
    return None, text


def clean_text(text):
    for bad, good in LIGATURES.items():
        text = text.replace(bad, good)
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)      # statis-\ntical -> statistical
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)       # join lines inside paragraphs
    text = re.sub(r"[ \t]+", " ", text)                # collapse spaces
    text = re.sub(r"\n{3,}", "\n\n", text)             # collapse blank lines
    return text.strip()


doc = pymupdf.open(PDF_PATH)
print("Total PDF pages:", doc.page_count)

# --- Pass 1: detect a printed number on every page (may include wrong ones) ---
raw_pages = []
for i, page in enumerate(doc):
    raw = page.get_text()
    number, body = get_page_number(raw)
    raw_pages.append({"raw": raw, "number": number, "body": body})

detected = [(i, p["number"]) for i, p in enumerate(raw_pages)
            if p["number"] is not None and p["number"] > 0]
print("Pages with a detected number (before checking):", len(detected))

# --- Pass 2: accept a number only if neighbouring pages agree with it ---
accepted = {}
for i, n in detected:
    offset = i - n
    support = sum(
        1 for j, m in detected
        if j != i and abs(j - i) <= 6 and abs((j - m) - offset) <= 2
    )
    if support >= 2:
        accepted[i] = n
print("Numbers accepted:", len(accepted))

# --- Pass 3: build pages, filling gaps with previous number + 1 ---
pages = []
last_page = None
for i, p in enumerate(raw_pages):
    if i in accepted:
        number = accepted[i]
        text = p["body"]            # header removed
    else:
        number = last_page + 1 if last_page is not None else None
        text = p["raw"]
    if number is not None:
        last_page = number
    pages.append({"pdf_index": i, "page": number, "text": clean_text(text)})

print("Pages collected:", len(pages))

# --- checks ---
for i in list(range(45, 56)) + list(range(95, 106)):
    print(i, pages[i]["page"])

lengths = [len(p["text"]) for p in pages]
print("Average characters per page:", sum(lengths) // len(lengths))
short = [p["pdf_index"] for p in pages if len(p["text"]) < 50]
print("Near-empty pages (index):", short)

hits = [p["page"] for p in pages if "cross-validation" in p["text"].lower()]
print("'cross-validation' on printed pages:", hits[:20])

pages = [p for p in pages if len(p["text"]) >= 50]
print("Pages kept:", len(pages))

os.makedirs("data/processed", exist_ok=True)
with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(pages, f, ensure_ascii=False, indent=2)

with open(OUT_PATH, encoding="utf-8") as f:
    print("Saved and reloaded:", len(json.load(f)), "pages")