"""Streamlit interface for the local Aster Systems RAG chatbot."""
import streamlit as st
from rag_chatbot import AsterRAG

st.set_page_config(page_title="Aster Knowledge Assistant", page_icon="◌", layout="wide")
st.markdown(f"""<style>
html,body,[class*='css']{{font-family:Outfit,Arial,sans-serif;}}
[data-testid='stAppViewContainer']{{background:#F8F7F3;color:#213036;}}
.stButton>button{{background:#147C7B;color:white;border:0;border-radius:8px;font-weight:600;}}
[data-testid='stMetricValue']{{color:#147C7B;}}
</style>""", unsafe_allow_html=True)

@st.cache_resource
def get_bot() -> AsterRAG:
    return AsterRAG()

bot = get_bot()
st.title("Aster Knowledge Assistant")
st.caption("A local retrieval augmented chatbot for the 38-document Aster Systems knowledge base.")
left, right = st.columns([2, 1])
with left:
    question = st.text_area("Ask a question", placeholder="Example: How do I recover the command display after a reconnect?", height=110)
    ask = st.button("Ask the knowledge base", type="primary")
with right:
    st.metric("Knowledge base", "38 documents")
    st.metric("Retrieval", "TF-IDF + cosine")
    st.caption("Responses are grounded in retrieved local documents. No external model or API is used.")

if ask:
    if not question.strip():
        st.warning("Enter a question to continue.")
    else:
        with st.spinner("Retrieving evidence…"):
            reply, sources = bot.answer(question)
        st.subheader("Answer")
        st.write(reply)
        st.subheader("Evidence used")
        if not sources:
            st.info("No sufficiently related document was found.")
        for rank, source in enumerate(sources, 1):
            with st.expander(f"{rank}. {source.id} — {source.title}  ·  {source.score:.3f}", expanded=rank == 1):
                st.caption(f"Category: {source.category}")
                st.write(source.text)
else:
    st.info("Try a general question, ask for related documents, or enter a free-form operational query.")
