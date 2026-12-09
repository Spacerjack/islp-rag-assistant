# import json
# from retrieval import retrieve

# with open("data/processed/eval_questions.json", encoding="utf-8") as f:
#     questions = [q for q in json.load(f) if q["type"] == "in_book"]


# def first_hit_rank(results, expected):
#     """1-based rank of the first chunk overlapping an expected page, else None."""
#     for rank, r in enumerate(results, start=1):
#         pages = set(range(r["page_start"], r["page_end"] + 1))
#         if pages & set(expected):
#             return rank
#     return None


# def evaluate(size, k=5, rerank=False):
#     ranks, misses = [], []
#     for q in questions:
#         res = retrieve(q["question"], k=k, size=size, rerank=rerank)
#         rank = first_hit_rank(res, q["expected_pages"])
#         ranks.append(rank)
#         if rank is None:
#             found = [(r["page_start"], r["page_end"]) for r in res]
#             misses.append((q["question"], q["expected_pages"], found))
#     n = len(ranks)
#     hit = lambda m: sum(1 for r in ranks if r is not None and r <= m) / n
#     mrr = sum(1 / r for r in ranks if r is not None) / n
#     return {"size": size, "hit@1": hit(1), "hit@3": hit(3), "hit@5": hit(5), "mrr": mrr}, misses


# if __name__ == "__main__":
#     print(f"{len(questions)} in-book questions")
#     for rerank in [False, True]:
#         print(f"\nrerank={rerank}")
#         print("size  hit@1  hit@3  hit@5   MRR")
#         all_misses = {}
#         for size in [100, 200, 300]:
#             m, misses = evaluate(size, rerank=rerank)
#             all_misses[size] = misses
#             print(f"{m['size']:>4}  {m['hit@1']:.2f}   {m['hit@3']:.2f}   {m['hit@5']:.2f}   {m['mrr']:.2f}")
#         for size, misses in all_misses.items():
#             print(f"\nMisses for size {size} (rerank={rerank}): {len(misses)}")
#             for q, exp, found in misses:
#                 print(f"  - {q}\n    expected {exp}, got {found}")
import json
from retrieval import retrieve

with open("data/processed/eval_questions.json", encoding="utf-8") as f:
    questions = [q for q in json.load(f) if q["type"] == "in_book"]


def first_hit_rank(results, expected):
    """1-based rank of the first chunk overlapping an expected page, else None."""
    for rank, r in enumerate(results, start=1):
        pages = set(range(r["page_start"], r["page_end"] + 1))
        if pages & set(expected):
            return rank
    return None


def evaluate(size, k=5):
    ranks, misses = [], []
    for q in questions:
        res = retrieve(q["question"], k=k, size=size)
        rank = first_hit_rank(res, q["expected_pages"])
        ranks.append(rank)
        if rank is None:
            found = [(r["page_start"], r["page_end"]) for r in res]
            misses.append((q["question"], q["expected_pages"], found))
    n = len(ranks)
    hit = lambda m: sum(1 for r in ranks if r is not None and r <= m) / n
    mrr = sum(1 / r for r in ranks if r is not None) / n
    return {"size": size, "hit@1": hit(1), "hit@3": hit(3), "hit@5": hit(5), "mrr": mrr}, misses


if __name__ == "__main__":
    print(f"{len(questions)} in-book questions\n")
    print("size  hit@1  hit@3  hit@5   MRR")
    all_misses = {}
    for size in [100, 200, 300]:
        m, misses = evaluate(size)
        all_misses[size] = misses
        print(f"{m['size']:>4}  {m['hit@1']:.2f}   {m['hit@3']:.2f}   {m['hit@5']:.2f}   {m['mrr']:.2f}")
    for size, misses in all_misses.items():
        print(f"\nMisses for size {size}: {len(misses)}")
        for q, exp, found in misses:
            print(f"  - {q}\n    expected {exp}, got {found}")