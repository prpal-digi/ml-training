def build_context(results: list) -> str:
    """
    Convert retrieved chunks into a single context string
    """
    context_parts = []

    for r in results:
        text = r.payload.get("text") or r.payload.get("file_name", "")
        context_parts.append(text)

    return "\n---\n".join(context_parts)
