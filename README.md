# 👻 GhostLayer — Digital Persona Clone (RAG Playground)

## An Interactive RAG System That Clones a Person's Voice Using Their Own Words

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Gradio](https://img.shields.io/badge/Gradio-F97316?style=for-the-badge&logo=gradio&logoColor=white)](https://gradio.app)
[![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://langchain.com)
[![Google Gemini](https://img.shields.io/badge/Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)](https://deepmind.google/gemini)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-4A90D9?style=for-the-badge&logo=chromadb&logoColor=white)](https://chromadb.com)
[![Live Demo](https://img.shields.io/badge/HuggingFace%20Spaces-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black)](https://huggingface.co/spaces/An913/ghostlayer-aniket-daiya)

Welcome to the official repository for **GhostLayer** — an interactive RAG (Retrieval-Augmented Generation) playground that creates a digital persona clone using only the person's actual documented words. This project was built to get a hands-on taste of what RAG is and how to build a RAG mechanism from scratch.

> [!NOTE]
> 💡 **A Note from the Author:**
> I built this project to understand how RAG pipelines work under the hood — from chunking and embedding to retrieval and generation. It uses **Generative AI tools** to accelerate development while keeping the entire pipeline transparent and hackable. The persona here is me, Aniket Daiya — everything the AI says is grounded in my actual blog posts, tweets, interviews, and writings.

---

## 🛠️ Technology Stack

This application is built using a modern Python AI stack:

- **Python** ([ghostlayer/app.py](ghostlayer/app.py)): Core application logic with structured Gradio app architecture.
- **Gradio**: Interactive web UI with chat interface, live RAG metrics dashboard, and source tracking.
- **LangChain**: RAG orchestration connecting retrieval to LLM generation.
- **Google Gemini 2.5 Flash**: Fast, grounded answer generation powered by the retrieved context.
- **TF-IDF (scikit-learn)**: Lightweight text vectorization for retrieval (no embedding API needed).
- **ChromaDB**: Vector storage with cosine similarity search.
- **BeautifulSoup & Requests**: Dynamic content ingestion from URLs.
- **PyPDF & python-docx**: File upload support for PDF, DOCX, and TXT.

---

## 🌟 Key Features

1. **RAG Pipeline**:
   - **Ingestion**: Processes persona data, uploaded files (PDF/DOCX/TXT), and web URLs.
   - **Retrieval**: TF-IDF vectorization + ChromaDB cosine similarity search (with category boosting for opinion/belief/QA chunks).
   - **Generation**: Gemini 2.5 Flash answers strictly grounded in retrieved context.
2. **Live RAG Metrics Dashboard**:
   - **Precision@K** — keyword overlap between query and retrieved chunks
   - **Context Relevance** — average retrieval score
   - **Faithfulness** — answer token overlap with context
   - **Chunk Coverage** — how many chunks contributed to the answer
   - **Persona Consistency** — first-person pronoun usage ratio
   - **Opinion Coverage** — how many opinion/belief chunks were referenced
3. **Source Tracking**: Every answer shows which chunks were retrieved, their categories, scores, and preview text.
4. **Extensible Knowledge Base**: Upload files or paste URLs to dynamically expand the persona's knowledge.
5. **Persona-First Design**: The system prompt enforces first-person voice, grounded-only answers, and tonal consistency.

---

## 📸 Screen Gallery

Check out GhostLayer in action:

| 💬 Chat Interface | 📊 RAG Metrics Dashboard |
| :---: | :---: |
| ![Chat Interface](assets/Screenshot%202026-06-07%20144948.png) | ![RAG Metrics](assets/Screenshot%202026-06-07%20145010.png) |

---

## 🚀 Live Deployment

The application is deployed and publicly accessible online:
🔗 **[Visit GhostLayer on Hugging Face Spaces](https://huggingface.co/spaces/An913/ghostlayer-aniket-daiya)**

> [!WARNING]
> **Note:** The live app may spin down after periods of inactivity. If it doesn't load immediately, give it a moment to wake up! 🚀

---

## ⚙️ How to Run Locally

If you want to run GhostLayer locally, follow these instructions:

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/AniketDaiya/ghostlayer.git
   ```
2. **Navigate to the Project Directory**:
   ```bash
   cd ghostlayer
   ```
3. **Install Dependencies**:
   ```bash
   pip install -r ghostlayer/requirements.txt
   ```
4. **Set Up Environment**:
   Create a `.env` file in the `ghostlayer/` directory:
   ```env
   GEMINI_API_KEY=your_google_gemini_api_key
   ```
   Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey).
5. **Run the Application**:
   ```bash
   gradio ghostlayer/app.py
   ```
   Then, open `http://localhost:7860` in your web browser.

---

## 🧠 How RAG Works in GhostLayer

The RAG pipeline has three stages:

1. **Ingestion** (`ingestion.py` + `tfidf_retriever.py`): Text is split into chunks (400 chars with 60 overlap), vectorized using TF-IDF, and stored in ChromaDB with metadata (category, source). Opinion/belief/QA chunks get a 1.2x score boost at retrieval time so the persona's actual voice is preferred.

2. **Retrieval** (`tfidf_retriever.py`): User queries are TF-IDF vectorized on-the-fly and compared against stored vectors using cosine similarity. The top-K most relevant chunks are returned.

3. **Generation** (`rag_core.py`): Retrieved chunks are assembled into a prompt with conversation history. Gemini 2.5 Flash generates a response strictly from this context. If the context doesn't cover the question, the model says so honestly.

4. **Evaluation** (`metrics.py`): Six metrics are computed on every response to measure retrieval quality, faithfulness, and persona consistency.

---

## 🔧 Customising the Persona

To make GhostLayer your own clone:

1. Edit [ghostlayer/persona_data.py](ghostlayer/persona_data.py) — replace every `"text"` entry with real content (blog posts, tweets, interview transcripts).
2. Update `PERSONA_NAME`, `PERSONA_ROLE`, `PERSONA_LOCATION` in [ghostlayer/config.py](ghostlayer/config.py).
3. Tweak the `SYSTEM_PROMPT` in [ghostlayer/config.py](ghostlayer/config.py) to match your tone.
4. Run the app and chat with your clone!

> [!TIP]
> Aim for 30+ rich, specific entries. Q&A format entries work best for chatbot accuracy.

---

## 🐛 Bugs & Troubleshooting (For Developers)

- **Gemini API Key**: Ensure `GEMINI_API_KEY` is set in a `.env` file inside the `ghostlayer/` directory. Without it, generation will fail.
- **ChromaDB Persistence**: By default, ChromaDB runs in-memory. Vectors are rebuilt each time `ingest()` is called. For persistence, configure a persistent Chroma client.
- **TF-IDF Limits**: The vectorizer uses `max_features=10000`. If you add large amounts of external content, consider increasing this or switching to embedding-based retrieval.
- **Windows Paths**: File paths in uploaded content should use forward slashes or raw strings.

---

## ⚠️ Known Limitations & Architecture

Please note the following technical constraints for this version of the project:

- **TF-IDF Over Dense Embeddings**: The project uses TF-IDF (sparse) vectors instead of dense embeddings from a model like `text-embedding-ada-002`. This means no external embedding API is needed, but semantic understanding is limited to keyword overlap.
- **In-Memory ChromaDB**: The vector store is ephemeral — restarting the app re-runs ingestion. No persistent database backend.
- **Single Persona**: The app is designed for one persona at a time. Multi-persona support would require architectural changes.
- **No Authentication**: There is no login, user tracking, or multi-user support.
- **Synthetic Metrics**: The RAG metrics are heuristic-based (token overlap, pronoun ratios). They are not human-graded evaluations.
- **Gemini Dependency**: Answer generation requires a Gemini API key and internet connectivity.

> [!IMPORTANT]
> **Looking for More?**
> This project was built using **Generative AI tools** as a learning experiment to understand RAG pipelines. If you're interested in contributing features like dense embedding support, persistent ChromaDB, multi-persona chat, or a web crawler for automatic data collection, feel free to open an issue or pull request!

---

## 🤝 Let's Connect & Be Friends!

I built this as a fun way to explore RAG systems and digital persona cloning. I'd love to connect, get your feedback, and collaborate!

- **GitHub**: [@AniketDaiya](https://github.com/AniketDaiya) 🚀
- **LinkedIn**: [in/aniket-daiya-1473b93a3](https://www.linkedin.com/in/aniket-daiya-1473b93a3/) 💼
- **Hugging Face**: [An913](https://huggingface.co/An913) 🤗

*Thank you for visiting my project! If you found this helpful, feel free to give the repository a ⭐️!*
