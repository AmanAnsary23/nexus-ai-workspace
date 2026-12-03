def build_context(retrieved_chunks):
    context_parts = []

    for index, chunk in enumerate(retrieved_chunks, start=1):
        page = chunk["metadata"].get("page_label", "Unknown")

        context_parts.append(
            f"""
        Source {index} | Page: {page}

        {chunk["text"]}
            """
        )

    context = "\n".join(context_parts)

    return context