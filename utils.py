#utils.py
import json
import os
import uuid
import shutil

CHAT_DIR = "chat_history"
PDF_DIR = "data/uploaded_pdfs"
VECTOR_DIR = "vectorstore"

os.makedirs(CHAT_DIR, exist_ok=True)


def create_chat():
    chat_id = str(uuid.uuid4())[:8]

    data = {
        "title": "New Chat",
        "messages": []
    }

    with open(f"{CHAT_DIR}/{chat_id}.json", "w") as f:
        json.dump(data, f, indent=2)

    return chat_id


def load_chat(chat_id):
    path = f"{CHAT_DIR}/{chat_id}.json"
    if not os.path.exists(path):
        return {"title": "New Chat", "messages": []}

    with open(path, "r") as f:
        return json.load(f)


def save_chat(chat_id, data):
    with open(f"{CHAT_DIR}/{chat_id}.json", "w") as f:
        json.dump(data, f, indent=2)


def list_chats():
    chats = []
    for f in os.listdir(CHAT_DIR):
        if f.endswith(".json"):
            cid = f.replace(".json", "")
            data = load_chat(cid)
            chats.append((cid, data.get("title", "Chat")))
    return chats



def delete_chat(chat_id):

    # delete chat history
    json_path = f"{CHAT_DIR}/{chat_id}.json"
    if os.path.exists(json_path):
        os.remove(json_path)

    # delete uploaded pdf
    pdf_path = f"{PDF_DIR}/{chat_id}.pdf"
    if os.path.exists(pdf_path):
        os.remove(pdf_path)

    # delete vector index
    vector_path = f"{VECTOR_DIR}/{chat_id}"
    if os.path.exists(vector_path):
        shutil.rmtree(vector_path)
