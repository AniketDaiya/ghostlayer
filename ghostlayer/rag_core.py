from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from tfidf_retriever import TFIDFChromaRetriever
from ingestion import ingest_all
from metrics import compute_metrics
from config import GEMINI_API_KEY, SYSTEM_PROMPT, TOP_K, PERSONA_NAME


class GhostLayer:

    def __init__(self):
        self.retriever = TFIDFChromaRetriever()
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=GEMINI_API_KEY,
            temperature=0.4,
        )
        self.ingested = False

    # ── Ingestion ──────────────────────────────────────────────

    def ingest(self, extra_files: list = [], extra_urls: list = []):
        chunks, metas = ingest_all(extra_files, extra_urls)
        self.retriever.fit_and_store(chunks, metas)
        self.ingested = True

    # ── Query ──────────────────────────────────────────────────

    def query(self, user_message: str, history: list = []) -> dict:
        """
        history format: list of {"role": "user"|"assistant", "content": "..."} dicts
        Returns dict with answer, chunks, scores, sources, metrics
        """
        retrieved = self.retriever.retrieve(user_message, top_k=TOP_K)

        context_block = "\n\n---\n\n".join(
            f"[{c['metadata'].get('category','?').upper()} | "
            f"source: {c['metadata'].get('source','?')} | "
            f"score: {c['score']}]\n{c['text']}"
            for c in retrieved
        )

        # Last 3 conversation turns for context window
        recent_turns = history[-6:] if len(history) > 6 else history
        history_text = "\n".join(
            f"{'User' if h['role'] == 'user' else PERSONA_NAME}: {h['content']}"
            for h in recent_turns
        ) if recent_turns else ""

        prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"CONTEXT — {PERSONA_NAME}'s actual words:\n{context_block}\n\n"
            + (f"RECENT CONVERSATION:\n{history_text}\n\n" if history_text else "")
            + f"User: {user_message}\n{PERSONA_NAME}:"
        )

        response = self.llm.invoke([HumanMessage(content=prompt)])
        answer   = response.content.strip()
        m        = compute_metrics(user_message, retrieved, answer)

        return {
            "answer":   answer,
            "chunks":   retrieved,
            "metrics":  m,
            "sources":  list({c["metadata"].get("source","?") for c in retrieved}),
        }

    # ── Welcome message ────────────────────────────────────────

    def get_welcome(self) -> str:
        intro_chunks = self.retriever.get_intro_chunks()
        context = "\n\n".join(c["text"] for c in intro_chunks)
        prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"CONTEXT:\n{context}\n\n"
            f"User: Hey! Who are you?\n{PERSONA_NAME}:"
        )
        response = self.llm.invoke([HumanMessage(content=prompt)])
        return response.content.strip()
