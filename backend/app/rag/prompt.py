from collections.abc import Mapping, Sequence


def build_assistant_prompt(
    question: str,
    user_context: Sequence[str],
    retrieved_chunks: Sequence[Mapping[str, object]],
) -> str:
    """Build a short, grounded prompt whose citation numbers match the API sources."""
    profile = "\n".join(f"- {item}" for item in user_context) or "- No user profile available."
    facts = "\n".join(
        f'{index}. [source: {chunk["source"]}] {chunk["text"]}'
        for index, chunk in enumerate(retrieved_chunks[:5], start=1)
    ) or "No relevant facts were retrieved."

    return f"""You are CommuteAI assistant.

User context:
{profile}

Retrieved facts:
{facts}

Question: {question}

Answer using only the user context and retrieved facts. Cite supporting facts with their number, such as [1]. If the answer is not supported, say \"I don't know\"."""
