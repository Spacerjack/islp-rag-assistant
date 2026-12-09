import json
import time
from generate import answer, NOT_FOUND, THRESHOLD

with open("data/processed/eval_questions.json", encoding="utf-8") as f:
    questions = json.load(f)

stats = {t: {"total": 0, "refused": 0, "by_threshold": 0, "by_llm": 0}
         for t in ["in_book", "off_topic", "absent"]}
mistakes = []

for q in questions:
    r = answer(q["question"])
    refused = r["answer"].strip().startswith(NOT_FOUND.strip()[:20])
    best = r.get("best_similarity")
    s = stats[q["type"]]
    s["total"] += 1
    if refused:
        s["refused"] += 1
        if best is not None and best < THRESHOLD:
            s["by_threshold"] += 1
        else:
            s["by_llm"] += 1
    should_refuse = q["type"] != "in_book"
    if refused != should_refuse:
        mistakes.append((q["type"], q["question"], best, r["answer"][:150]))
    time.sleep(2)  # be gentle with the free-tier rate limit

print("type        total  refused  by_threshold  by_llm")
for t, s in stats.items():
    print(f"{t:<10} {s['total']:>5} {s['refused']:>8} {s['by_threshold']:>12} {s['by_llm']:>8}")

print(f"\nMistakes: {len(mistakes)}")
for t, q, best, a in mistakes:
    print(f"- [{t}] {q}\n  best similarity: {best}\n  answer: {a}")
