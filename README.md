# 💰 RAG Financial Chatbot

An AI-powered Financial Chatbot that uses **Retrieval-Augmented Generation (RAG)** to answer questions from financial documents. Users can upload PDFs, ask questions in natural language, and receive context-aware responses powered by Large Language Models (LLMs).

## 🚀 Features

* 📄 Upload financial PDF documents
* 🔍 Semantic search using FAISS vector database
* 🤖 AI-powered question answering using Groq Llama 3.1
* 💬 Chat history support
* ⚡ Fast document retrieval with embeddings
* 📚 Retrieval-Augmented Generation (RAG) architecture

---

## 🛠️ Tech Stack

* Python
* LangChain
* FAISS
* Hugging Face Embeddings
* Groq API (Llama 3.1)
* Streamlit
* PyPDF
* dotenv

---

## 📂 Project Structure

```
rag-financial-chatbot/
│
├── app.py
├── ingest.py
├── qa.py
├── market.py
├── utils.py
├── requirements.txt
├── README.md
├── data/
├── vectorstore/
└── .gitignore
```

---

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/MohanSai010/rag-financial-chatbot.git
cd rag-financial-chatbot
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```
GROQ_API_KEY=your_groq_api_key
HF_TOKEN=your_huggingface_token
```

Run the application:

```bash
streamlit run app.py
```

---


## 🔮 Future Improvements

* Multiple PDF support
* Conversation memory
* Financial charts
* User authentication
* Cloud deployment

---

## 👨‍💻 Author

**D Mohan Sai Kumar**

GitHub: https://github.com/MohanSai010

LinkedIn: https://www.linkedin.com/in/d-mohan-sai-kumar-08aa97260/

---

## ⭐ Support

If you found this project useful, please consider giving it a ⭐ on GitHub.
