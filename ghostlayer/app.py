import gradio as gr
from rag_core import GhostLayer
from config import PERSONA_NAME, PERSONA_ROLE, PERSONA_LOCATION

# ── Boot ───────────────────────────────────────────────────────────
ghost = GhostLayer()
ghost.ingest()                         # loads persona_data.py on startup
welcome_msg = ghost.get_welcome()      # Aniket's opening greeting

# ── Helpers ────────────────────────────────────────────────────────

def metric_bar(score: float) -> str:
    filled = round(score * 10)
    bar    = "█" * filled + "░" * (10 - filled)
    colour = "🟢" if score >= 0.7 else "🟡" if score >= 0.4 else "🔴"
    return f"{colour} `{bar}` {score:.0%}"

def format_metrics(m: dict) -> str:
    return (
        f"**Precision@K**        {metric_bar(m['precision_at_k'])}\n\n"
        f"**Context Relevance**  {metric_bar(m['context_relevance'])}\n\n"
        f"**Faithfulness**       {metric_bar(m['faithfulness'])}\n\n"
        f"**Chunk Coverage**     {metric_bar(m['chunk_coverage'])}\n\n"
        f"**Persona Score**      {metric_bar(m['persona_consistency'])}\n\n"
        f"**Opinion Coverage**   {metric_bar(m['opinion_coverage'])}"
    )

def format_sources(chunks: list) -> str:
    lines = []
    for i, c in enumerate(chunks, 1):
        cat  = c["metadata"].get("category", "?").upper()
        src  = c["metadata"].get("source",   "?")
        scr  = c["score"]
        preview = c["text"][:100].replace("\n", " ") + "..."
        lines.append(f"**{i}. [{cat}]** `{src}` · score {scr}\n> {preview}")
    return "\n\n".join(lines)

# ── Chat handler ───────────────────────────────────────────────────

def respond(message: str, history: list):
    if not message.strip():
        return "", history, "", ""

    result  = ghost.query(message, history)
    answer  = result["answer"]
    metrics = format_metrics(result["metrics"])
    sources = format_sources(result["chunks"])

    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": answer})
    return "", history, metrics, sources

def add_content(file, url: str):
    files = [file.name] if file else []
    urls  = [u.strip() for u in url.split("\n") if u.strip()] if url else []
    if not files and not urls:
        return "⚠️  No file or URL provided."
    ghost.ingest(extra_files=files, extra_urls=urls)
    return f"✅ Added {len(files)} file(s) and {len(urls)} URL(s) to {PERSONA_NAME}'s knowledge base."

# ── UI ─────────────────────────────────────────────────────────────

CSS = """
.bubble-wrap { border-radius: 16px !important; }
footer { display: none !important; }
"""

with gr.Blocks(
    title=f"👻 GhostLayer · {PERSONA_NAME}",
) as demo:

    # Header
    gr.Markdown(f"""
    # 👻 GhostLayer — Digital Persona Clone
    ### Talking to: **{PERSONA_NAME}** · {PERSONA_ROLE} · {PERSONA_LOCATION}
    *Answers are grounded only in {PERSONA_NAME}'s actual words and opinions.*
    """)

    with gr.Row():

        # ── Left: Chat ──────────────────────────────────────────
        with gr.Column(scale=3):
            chatbot = gr.Chatbot(
                value=[{"role": "assistant", "content": welcome_msg}],
                label=f"Chat with {PERSONA_NAME}",
                height=520,
                elem_classes=["bubble-wrap"],
                avatar_images=(None, "👤"),
                show_label=True,
            )
            with gr.Row():
                msg_box = gr.Textbox(
                    placeholder=f"Ask {PERSONA_NAME} anything...",
                    label="",
                    scale=5,
                    container=False,
                )
                send_btn = gr.Button("Send 🚀", variant="primary", scale=1)

            gr.Examples(
                examples=[
                    "Who are you and what do you do?",
                    "What do you think about AI replacing developers?",
                    "What advice would you give someone starting to code?",
                    "Tell me about a time you failed.",
                    "What's your tech stack?",
                    "How do you deal with imposter syndrome?",
                ],
                inputs=msg_box,
                label="Try asking:",
            )

        # ── Right: Dashboard ────────────────────────────────────
        with gr.Column(scale=2):

            with gr.Tab("📊 RAG Metrics"):
                metrics_box = gr.Markdown(
                    "*Send a message to see live metrics.*",
                    label="Response Quality"
                )
                gr.Markdown("""
                ---
                🟢 ≥ 70%  Good  
                🟡 40–69%  Okay  
                🔴 < 40%   Weak
                """)

            with gr.Tab("📄 Sources"):
                sources_box = gr.Markdown(
                    "*Retrieved chunks will appear here.*"
                )

            with gr.Tab("➕ Add Content"):
                gr.Markdown(f"Expand **{PERSONA_NAME}'s** knowledge base.")
                file_input = gr.File(
                    label="Upload PDF / TXT / DOCX",
                    file_types=[".pdf", ".txt", ".docx"]
                )
                url_input = gr.Textbox(
                    label="Or paste URLs (one per line)",
                    lines=3,
                    placeholder="https://aniketdaiya.blog/post"
                )
                add_btn    = gr.Button("➕ Add to GhostLayer", variant="secondary")
                add_status = gr.Markdown("")

    # ── Disclaimer ─────────────────────────────────────────────
    gr.Markdown(
        f"---\n"
        f"*GhostLayer generates responses from {PERSONA_NAME}'s documented words only. "
        f"If a topic isn't covered in the source data, it will say so.*"
    )

    # ── Event bindings ─────────────────────────────────────────
    send_btn.click(
        respond,
        inputs=[msg_box, chatbot],
        outputs=[msg_box, chatbot, metrics_box, sources_box]
    )
    msg_box.submit(
        respond,
        inputs=[msg_box, chatbot],
        outputs=[msg_box, chatbot, metrics_box, sources_box]
    )
    add_btn.click(
        add_content,
        inputs=[file_input, url_input],
        outputs=[add_status]
    )

if __name__ == "__main__":
    demo.launch(
        theme=gr.themes.Soft(primary_hue="purple", neutral_hue="slate"),
        css=CSS,
    )
