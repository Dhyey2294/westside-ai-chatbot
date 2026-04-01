# 🛍️ Westside AI Shopping Chatbot

An AI-powered shopping assistant built for a Westside-style e-commerce platform.
This chatbot enables users to search products using natural language, refine queries conversationally, and get instant answers to policy-related questions.

---

## 🚀 Features

* 🔍 **Natural Language Product Search**
  Search products like: *"black shirts under ₹2000"*

* 💬 **Conversational Refinement**
  Follow-up queries like:

  * *"for men"*
  * *"show cheaper options"*

* 🧠 **RAG-based Policy Q&A**
  Answer queries about:

  * Return policy
  * Shipping
  * Privacy

* 🛒 **Inline Product Display**
  Products shown directly inside chat UI

* ⚡ **Fast & Responsive UI**
  Smooth chat experience with modern design

---

## 🏗️ Tech Stack

### Frontend

* React (Vite)
* Tailwind CSS

### Backend

* FastAPI
* Python

### AI / ML

* LangChain
* Google Generative AI
* HuggingFace Embeddings
* Qdrant (Vector Database)

---

## 🧩 Architecture Overview

```
User Query
   ↓
FastAPI Backend (/chat)
   ↓
Chatbot Chain (Intent + Memory)
   ↓
Retriever (Qdrant Vector Search)
   ↓
Products / Policies
   ↓
Response → Frontend UI
```

---

## 📂 Project Structure

```
## 📂 Project Structure

WESTSIDE_CHATBOT/
│
├── chatbot/                      # Core backend logic (RAG + orchestration)
│   ├── __init__.py
│   ├── chain.py                 # Main chatbot pipeline (intent + flow)
│   ├── retriever.py             # Product & policy retrieval (Qdrant + filters)
│   ├── memory.py                # Conversational context handling
│   ├── prompts.py               # LLM prompts & templates
│   └── ingest.py                # Data ingestion & embedding pipeline
│
├── data/                         # Knowledge base
│   ├── products.json            # Product dataset (~11k items)
│   ├── return_policy.txt
│   ├── shipping_policy.txt
│   ├── privacy_policy.txt
│   └── ...                      # Other policy files
│
├── frontend/                     # React + Vite frontend
│   ├── public/
│   ├── src/
│   │   ├── assets/              # Images & static files
│   │   ├── components/          # Reusable UI components
│   │   │   ├── ChatWindow.jsx
│   │   │   ├── MessageBubble.jsx
│   │   │   ├── InputBox.jsx
│   │   │   ├── Navbar.jsx
│   │   │   ├── ProductCard.jsx
│   │   │   ├── ProductGrid.jsx
│   │   │   └── ProductModal.jsx
│   │   │
│   │   ├── pages/               # Page-level components
│   │   │   └── Home.jsx
│   │   │
│   │   ├── services/            # API communication
│   │   │   └── api.js
│   │   │
│   │   ├── App.jsx              # Root component
│   │   ├── main.jsx             # Entry point
│   │   └── index.css
│   │
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── index.html
│
├── main.py                      # FastAPI entry point (/chat endpoint)
├── requirements.txt             # Backend dependencies
├── .env                         # Environment variables (API keys)
├── .gitignore
└── README.md
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the repository

```bash
git clone https://github.com/your-username/westside-ai-chatbot.git
cd westside-ai-chatbot
```

---

### 2️⃣ Backend Setup

```bash
python -m venv venv
venv\Scripts\activate   # Windows

pip install -r requirements.txt
```

Create a `.env` file:

```
GOOGLE_API_KEY=your_api_key_here
```

Run backend:

```bash
uvicorn main:app --reload --port 8000
```

---

### 3️⃣ Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at:

```
http://localhost:5173
```

---

## 🧪 Example Queries

* *"Show me black shirts"*
* *"Under ₹1500"*
* *"For men"*
* *"What is return policy?"*

---

## 🎯 Key Highlights

* Custom RAG pipeline for structured + unstructured data
* Context-aware conversational memory
* Hybrid search using embeddings + filtering
* Clean modular architecture

---

## 🔮 Future Improvements

* Add user authentication
* Add recommendation system
* Improve ranking & filtering
* Deploy to cloud (AWS / Vercel)

---

## 🤝 Contributing

Contributions are welcome! Feel free to fork and improve.

---

## 👨‍💻 Author

**Dhyey Patel**

---
