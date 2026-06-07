from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize
import chromadb
import numpy as np
import pickle, os
from config import CHROMA_COLLECTION, VECTORIZER_PATH, TOP_K


class TFIDFChromaRetriever:

    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=10000,
            ngram_range=(1, 2),
            stop_words="english"
        )
        self.client = chromadb.Client()
        self.collection = self.client.get_or_create_collection(
            name=CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"}
        )
        self.is_fitted = False

    # ── Ingestion ──────────────────────────────────────────────

    def fit_and_store(self, chunks: list[str], metadatas: list[dict]):
        """Fit TF-IDF on all chunks and store dense L2-normalised vectors."""
        tfidf_sparse = self.vectorizer.fit_transform(chunks)
        dense = normalize(tfidf_sparse.toarray(), norm="l2")
        self.is_fitted = True

        # Clear existing data so re-ingestion is always clean
        existing = self.collection.get()["ids"]
        if existing:
            self.collection.delete(ids=existing)

        self.collection.add(
            embeddings=dense.tolist(),
            documents=chunks,
            ids=[f"chunk_{i}" for i in range(len(chunks))],
            metadatas=metadatas
        )
        self.save_vectorizer()
        vocab_size = len(self.vectorizer.vocabulary_)
        print(f"✅ GhostLayer ingested {len(chunks)} chunks | vocab {vocab_size}")

    # ── Retrieval ──────────────────────────────────────────────

    def retrieve(self, query: str, top_k: int = TOP_K) -> list[dict]:
        """Return top_k most relevant chunks with cosine similarity scores."""
        if not self.is_fitted:
            self.load_vectorizer()

        q_vec = self.vectorizer.transform([query])
        q_dense = normalize(q_vec.toarray(), norm="l2")

        results = self.collection.query(
            query_embeddings=q_dense.tolist(),
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"]
        )

        chunks = []
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):
            score = 1.0 - dist  # cosine distance → similarity
            # Boost persona-voice chunks so Aniket's direct opinions are preferred
            if meta.get("category") in ("opinion", "belief", "qa"):
                score = min(score * 1.2, 1.0)
            chunks.append({"text": doc, "metadata": meta, "score": round(score, 4)})

        return sorted(chunks, key=lambda x: x["score"], reverse=True)

    def get_intro_chunks(self) -> list[dict]:
        """Fetch Aniket's intro chunks for the welcome message."""
        return self.retrieve("who are you introduce yourself what do you do", top_k=3)

    # ── Persistence ────────────────────────────────────────────

    def save_vectorizer(self):
        with open(VECTORIZER_PATH, "wb") as f:
            pickle.dump(self.vectorizer, f)

    def load_vectorizer(self):
        if os.path.exists(VECTORIZER_PATH):
            with open(VECTORIZER_PATH, "rb") as f:
                self.vectorizer = pickle.load(f)
            self.is_fitted = True
        else:
            raise FileNotFoundError("Vectorizer not found — run ingest first.")

    def count(self) -> int:
        return self.collection.count()
