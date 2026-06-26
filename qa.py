import os
from dotenv import load_dotenv
load_dotenv()

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain.schema import HumanMessage

VECTOR_DIR = "vectorstore"

EMBEDDINGS = HuggingFaceEmbeddings(
    model_name="sentence-transformers/paraphrase-MiniLM-L3-v2"
)

def ask_question(question, chat_id):

    vector_path = f"{VECTOR_DIR}/{chat_id}"

    if not os.path.exists(vector_path):
        return "Upload document first."

    db = FAISS.load_local(
        vector_path,
        EMBEDDINGS,
        allow_dangerous_deserialization=True
    )

    # ✅ FIX 2: increase k
    docs = db.similarity_search(question, k=8)

    if not docs:
        return "No relevant info found."

    # DEBUG (optional)
    print("\n--- RETRIEVED ---\n")
    for d in docs:
        print(d.page_content[:200])
        print("----")

    context = "\n\n".join(d.page_content for d in docs)

    llm = ChatGroq(
        groq_api_key=os.getenv("GROQ_API_KEY"),
        model_name="llama-3.1-8b-instant"
    )

    # ✅ FIX 3: strict prompt
    prompt = f"""
Answer ONLY from the context.



Context:
{context}

Question:
{question}

Answer:
"""

    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content