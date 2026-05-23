def compute_metrics(
    query: str,
    chunks: list[dict],
    answer: str
) -> dict:
    """
    Compute 6 RAG quality metrics. Returns a dict of float scores 0.0–1.0.
    """
    if not chunks:
        return {k: 0.0 for k in [
            "precision_at_k", "context_relevance", "faithfulness",
            "chunk_coverage", "persona_consistency", "opinion_coverage"
        ]}

    query_tokens = set(query.lower().split())
    answer_lower = answer.lower()
    answer_tokens = set(answer_lower.split())

    # 1. Retrieval Precision@K
    #    How many retrieved chunks share keywords with the query
    relevant = sum(
        1 for c in chunks
        if query_tokens & set(c["text"].lower().split())
    )
    precision_at_k = relevant / len(chunks)

    # 2. Context Relevance
    #    Average cosine-like score of retrieved chunks
    context_relevance = sum(c["score"] for c in chunks) / len(chunks)

    # 3. Answer Faithfulness
    #    How many answer tokens appear somewhere in the retrieved context
    all_context_tokens = set(
        " ".join(c["text"] for c in chunks).lower().split()
    )
    if answer_tokens:
        faithfulness = len(answer_tokens & all_context_tokens) / len(answer_tokens)
    else:
        faithfulness = 0.0

    # 4. Chunk Coverage
    #    How many chunks contributed at least one word to the answer
    contributing = sum(
        1 for c in chunks
        if set(c["text"].lower().split()) & answer_tokens
    )
    chunk_coverage = contributing / len(chunks)

    # 5. Persona Consistency
    #    First-person pronoun ratio in the answer
    first_person = {"i", "me", "my", "mine", "myself", "we", "our", "ours"}
    all_pronouns  = first_person | {"you", "your", "he", "she", "they", "it"}
    ans_pronouns  = [t for t in answer_lower.split() if t in all_pronouns]
    fp_pronouns   = [t for t in answer_lower.split() if t in first_person]
    persona_consistency = (
        len(fp_pronouns) / len(ans_pronouns) if ans_pronouns else 0.0
    )

    # 6. Opinion Coverage
    #    % of retrieved opinion/belief/qa chunks that appear referenced in answer
    persona_chunks = [
        c for c in chunks
        if c["metadata"].get("category") in ("opinion", "belief", "qa")
    ]
    if persona_chunks:
        used = sum(
            1 for c in persona_chunks
            if set(c["text"].lower().split()) & answer_tokens
        )
        opinion_coverage = used / len(persona_chunks)
    else:
        opinion_coverage = 0.0

    return {
        "precision_at_k":     round(min(precision_at_k,     1.0), 3),
        "context_relevance":  round(min(context_relevance,   1.0), 3),
        "faithfulness":       round(min(faithfulness,        1.0), 3),
        "chunk_coverage":     round(min(chunk_coverage,      1.0), 3),
        "persona_consistency":round(min(persona_consistency, 1.0), 3),
        "opinion_coverage":   round(min(opinion_coverage,    1.0), 3),
    }
