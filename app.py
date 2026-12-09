import re

import streamlit as st
from generate import answer, page_label, THRESHOLD, NOT_FOUND


def fix_math(text):
    """Turn LaTeX written as \\[ ... \\] or \\( ... \\) into $$ ... $$ or $ ... $ so Streamlit renders it."""
    text = re.sub(r"\\\[(.*?)\\\]", r"$$\1$$", text, flags=re.S)
    text = re.sub(r"\\\((.*?)\\\)", r"$\1$", text, flags=re.S)
    return text


st.set_page_config(page_title="ISLP Q&A", page_icon="📘")
st.title("📘 Ask the ISLP textbook")
st.caption("Answers come only from 'An Introduction to Statistical Learning with Python', with page citations.")

# --- sidebar settings ---
st.sidebar.header("Settings")
k = st.sidebar.slider("Chunks to retrieve (k)", 1, 10, 5)
size = st.sidebar.selectbox("Chunk size (words)", [100, 200, 300], index=1)
threshold = st.sidebar.slider("Similarity threshold", 0.40, 0.90, float(THRESHOLD), 0.01)
if st.sidebar.button("Clear chat"):
    st.session_state.messages = []

# --- chat history lives in session_state ---
if "messages" not in st.session_state:
    st.session_state.messages = []


def show_assistant(msg):
    if msg["refused"]:
        st.info(msg["content"])
        st.caption(f"Best match similarity: {msg['best']:.3f} (threshold {msg['threshold']:.2f})")
    else:
        st.markdown(fix_math(msg["content"]))
    if msg["sources"]:
        with st.expander(f"Sources ({len(msg['sources'])} chunks)"):
            for c in msg["sources"]:
                st.markdown(f"**{page_label(c)}** · similarity {c['similarity']:.3f}")
                st.caption(c["text"][:700] + ("..." if len(c["text"]) > 700 else ""))


for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant":
            show_assistant(msg)
        else:
            st.markdown(msg["content"])

# --- new question ---
question = st.chat_input("Ask a question about the book...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching the book..."):
            result = answer(question, k=k, size=size, threshold=threshold)
        msg = {
            "role": "assistant",
            "content": result["answer"],
            "sources": result["sources"],
            "best": result["best_similarity"],
            "threshold": threshold,
            "refused": result["answer"].strip() == NOT_FOUND,
        }
        show_assistant(msg)
    st.session_state.messages.append(msg)