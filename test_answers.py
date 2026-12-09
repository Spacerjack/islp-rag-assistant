from generate import answer

questions = [
    "What is overfitting?",
    "How does ridge regression differ from the lasso?",
    "What is cross-validation?",
    "How do I generate random normal numbers in Python?",
    "What is the capital of France?",
    "Explain how transformers work in large language models.",
    "What is reinforcement learning?",
]

for q in questions:
    r = answer(q)
    print("Q:", q)
    print("best similarity:", round(r["best_similarity"], 3), "| LLM called:", r["used_llm"])
    print("A:", r["answer"])
    print("-" * 60)