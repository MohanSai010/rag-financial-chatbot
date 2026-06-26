from langchain_community.document_loaders import PyMuPDFLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
import os

VECTOR_DIR = "vectorstore"

EMBEDDINGS = HuggingFaceEmbeddings(
    model_name="sentence-transformers/paraphrase-MiniLM-L3-v2"
)

def ingest_pdf(pdf_path, chat_id):

    vector_path = f"{VECTOR_DIR}/{chat_id}"

    if os.path.exists(vector_path):
        return

    print("⚡ Fast indexing started...")

    loader = PyMuPDFLoader(pdf_path)
    documents = loader.load()

    # ✅ FIX 1: smaller chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )

    docs = splitter.split_documents(documents)

    db = FAISS.from_documents(docs, EMBEDDINGS)

    db.save_local(vector_path)

    print("✅ Indexing completed")