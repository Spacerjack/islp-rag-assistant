import os
from dotenv import load_dotenv
from groq import Groq
from retrieval import retrieve

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
LLM_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

NOT_FOUND = "I couldn't find this in the book."
THRESHOLD = 0.65

SYSTEM_PROMPT = f"""You are a study assistant for the textbook "An Introduction to Statistical Learning with Python".
Answer the user's question using ONLY the numbered excerpts provided. Rules:
1. Do not use outside knowledge, even if you know the answer.
2. After each fact or sentence, cite the page in square brackets, like [p. 276].
3. If the excerpts do not contain the answer, reply with exactly: {NOT_FOUND}
4. Keep the answer clear and concise.
5. Do not write mathematical formulas unless the excerpts clearly contain them. Describe relationships in words instead.
6. If you do write math, put it between $ signs, and place citations outside the math, never inside it."""


def page_label(chunk):
    a, b = chunk["page_start"], chunk["page_end"]
    return f"p. {a}" if a == b else f"p. {a}-{b}"


def build_context(chunks):
    return "\n\n".join(f"[{page_label(c)}] {c['text']}" for c in chunks)


def generate(system_prompt, user_prompt):
    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0,
    )
    return response.choices[0].message.content.strip()


def answer(question, k=5, size=200, threshold=THRESHOLD):
    chunks = retrieve(question, k=k, size=size)
    best = chunks[0]["similarity"]
    if best < threshold:
        return {"answer": NOT_FOUND, "sources": [], "best_similarity": best, "used_llm": False}
    user_prompt = f"Excerpts:\n{build_context(chunks)}\n\nQuestion: {question}"
    text = generate(SYSTEM_PROMPT, user_prompt)
    return {"answer": text, "sources": chunks, "best_similarity": best, "used_llm": True}