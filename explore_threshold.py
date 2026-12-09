from retrieval import retrieve

in_book = [
    "What is overfitting?",
    "What is the bias-variance trade-off?",
    "How does ridge regression differ from the lasso?",
    "What is cross-validation?",
    "What is a decision tree?",
    "How do I fit a linear regression model in Python?",
    "What does the Bayes classifier do?",
    "What is principal components analysis?",
]
not_in_book = [
    "Who won the 2022 football World Cup?",
    "What is the capital of France?",
    "How do I bake sourdough bread?",
    "What is the best way to learn guitar?",
    "Explain how transformers work in large language models.",
    "What is the stock price of Tesla?",
]

def top_score(q):
    r = retrieve(q, k=1)[0]
    return r["similarity"], r["page_start"]

print("IN THE BOOK")
for q in in_book:
    s, p = top_score(q)
    print(f"{s:.3f}  p.{p}  {q}")

print("\nNOT IN THE BOOK")
for q in not_in_book:
    s, p = top_score(q)
    print(f"{s:.3f}  p.{p}  {q}")