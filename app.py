import streamlit as st
import os, time
from ingest import ingest_pdf
from qa import ask_question
from utils import (
    create_chat,
    load_chat,
    save_chat,
    list_chats,
    delete_chat
)
from market import predict_stock

st.set_page_config(
    page_title="RAG Financial Analyst",
    layout="wide",
    initial_sidebar_state="expanded"
)

params = st.query_params

if "chat_id" in params:
    st.session_state.chat_id = params["chat_id"]

if "chat_id" not in st.session_state:
    cid = create_chat()
    st.session_state.chat_id = cid
    st.query_params["chat_id"] = cid

chat_id = st.session_state.chat_id

CHAT_DIR = "chat_history"
PDF_DIR = "data/uploaded_pdfs"
VECTOR_DIR = "vectorstore"

os.makedirs(CHAT_DIR, exist_ok=True)
os.makedirs(PDF_DIR, exist_ok=True)
os.makedirs(VECTOR_DIR, exist_ok=True)

def type_writer(text, speed=0.002):
    box = st.empty()
    out = ""
    for c in text:
        out += c
        box.markdown(out)
        time.sleep(speed)

chat_data = load_chat(chat_id)

if "messages" not in st.session_state:
    st.session_state.messages = chat_data["messages"]

st.markdown("""
<style>
@media (prefers-color-scheme: dark) {
.stApp {
    background: radial-gradient(ellipse at bottom, #0b1220 0%, #020409 100%);
    color: #e5e7eb;
}
.stApp::before,
.stApp::after {
    content: "";
    position: fixed;
    width: 200%;
    height: 200%;
    top: -50%;
    left: -50%;
    background-repeat: repeat;
    background-image:
        radial-gradient(1px 1px at 20px 30px, #ffffff44, transparent),
        radial-gradient(2px 2px at 80px 120px, #ffffff55, transparent),
        radial-gradient(1px 1px at 160px 200px, #ffffff33, transparent);
    animation: stars 180s linear infinite;
    z-index: -1;
    pointer-events: none;
}
@keyframes stars {
    from { transform: translateY(0); }
    to { transform: translateY(900px); }
}
[data-testid="stSidebar"] {
    background: rgba(15,18,30,0.95);
    backdrop-filter: blur(18px);
    border-right: 1px solid rgba(255,255,255,0.05);
}
.stChatMessage[data-testid*="assistant"] {
    background: rgba(255,255,255,0.06);
    backdrop-filter: blur(12px);
    border-radius: 16px;
    padding: 18px;
    border: 1px solid rgba(255,255,255,0.08);
}
.stChatInput > div {
    background: rgba(255,255,255,0.08) !important;
    backdrop-filter: blur(18px);
    border-radius: 26px !important;
    border: 1px solid rgba(255,255,255,0.18) !important;
    box-shadow: 0 25px 60px rgba(0,0,0,0.55);
}
.stChatInput textarea {
    color: #ffffff !important;
}
.stChatInput button {
    background: linear-gradient(135deg,#2563eb,#7c3aed) !important;
    box-shadow: 0 0 25px #7c3aed88;
}
}

@media (prefers-color-scheme: light) {
.stApp {
    background: #f8fafc;
    color: #0f172a;
}
.stApp::before,
.stApp::after {
    display: none;
}
[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 1px solid #e5e7eb;
}
.stChatMessage[data-testid*="assistant"] {
    background: #ffffff;
    border-radius: 16px;
    padding: 18px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 8px 25px rgba(0,0,0,0.05);
}
.stChatInput > div {
    background: #ffffff !important;
    border-radius: 26px !important;
    border: 1px solid #e5e7eb !important;
    box-shadow: 0 20px 45px rgba(0,0,0,0.12);
}
.stChatInput textarea {
    color: #0f172a !important;
}
.stChatInput textarea::placeholder {
    color: #64748b !important;
}
.stChatInput button {
    background: linear-gradient(135deg,#2563eb,#7c3aed) !important;
    color: white !important;
}
}

.main .block-container {
    max-width: 52rem;
    padding-bottom: 9rem;
}
::-webkit-scrollbar {
    width: 8px;
}
::-webkit-scrollbar-thumb {
    background: #94a3b8;
    border-radius: 6px;
}
#MainMenu {visibility:hidden;}
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### 💫 Conversations")

    if st.button("➕ New Chat", use_container_width=True):
        cid = create_chat()
        st.session_state.chat_id = cid
        st.query_params["chat_id"] = cid
        st.session_state.messages = []
        if "company" in st.session_state:
            del st.session_state.company
        st.rerun()

    st.divider()

    for cid, title in list_chats():
        col1, col2 = st.columns([7, 1])

        with col1:
            if st.button(
                title,
                key=f"open_{cid}",
                use_container_width=True,
                type="primary" if cid == chat_id else "secondary"
            ):
                st.session_state.chat_id = cid
                st.query_params["chat_id"] = cid
                st.session_state.messages = load_chat(cid)["messages"]
                st.rerun()

        with col2:
            if st.button("🗑", key=f"del_{cid}"):
                delete_chat(cid)
                if cid == chat_id:
                    new_id = create_chat()
                    st.session_state.chat_id = new_id
                    st.query_params["chat_id"] = new_id
                    st.session_state.messages = []
                    if "company" in st.session_state:
                        del st.session_state.company
                st.rerun()

st.markdown("## 🌌 RAG Financial Intelligence")
st.caption("AI-powered document grounded financial analyst")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

pdf_path = f"{PDF_DIR}/{chat_id}.pdf"

# FIX: ensure company persists
if "company" not in st.session_state and os.path.exists(pdf_path):
    st.session_state.company = chat_data.get("title", "")

if not os.path.exists(pdf_path):
    uploaded = st.file_uploader(
        "Upload company annual report (PDF)",
        type=["pdf"]
    )

    if uploaded:
        with open(pdf_path, "wb") as f:
            f.write(uploaded.read())

        company = uploaded.name.replace(".pdf", "").upper()
        st.session_state.company = company
        chat_data["title"] = company
        save_chat(chat_id, chat_data)

        with st.spinner("Indexing document..."):
            ingest_pdf(pdf_path, chat_id)

        st.success(f"✅ {company} report attached")

       
        st.rerun()


user_input = st.chat_input("Ask financial questions about the report...")

if user_input:
    if not os.path.exists(f"{VECTOR_DIR}/{chat_id}"):
        st.warning("📄 Upload a company report first.")
        st.stop()

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("📊 Analyzing market trends..."):

            q = user_input.lower()

            if any(word in q for word in ["market", "stock", "price", "prediction", "trend"]):

                if "company" in st.session_state:

                    result, data = predict_stock(st.session_state.company)

                    if result is None:
                        answer = "Stock data not available."
                    else:
                        answer = "📈 Market Prediction\n\n" + result
                        st.markdown("### 📊 Live Market Trend")
                        # 🎬 Animated Graph
                        chart_placeholder = st.empty()

                        clean_data = data.copy()

                        clean_data = data.copy()

                        # keep Date as datetime (important)
                        clean_data["Date"] = clean_data["Date"]

                        chart_placeholder = st.empty()

                        for i in range(5, len(clean_data)+1):
                            temp = clean_data.iloc[:i]

                            chart_placeholder.line_chart(
                                temp.set_index("Date")["Close"]
                            )
                            time.sleep(0.02)
                else:
                    answer = "Please upload a company report first."

            else:
                answer = ask_question(user_input, chat_id)

        type_writer(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    chat_data["messages"] = st.session_state.messages
    save_chat(chat_id, chat_data)