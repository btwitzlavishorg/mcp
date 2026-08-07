def research_summary_prompt(tag: str = "") -> str:
    """Prompt template for synthesizing research notes."""
    filter_text = f" with tag '{tag}'" if tag else ""
    return (
        f"You are a Senior AI Researcher.\n"
        f"1. Call list_notes or search_notes to collect notes{filter_text}.\n"
        f"2. Synthesize key insights and technical takeaways.\n"
        f"3. Save the final summary note using save_note."
    )


def pdf_qa_prompt(filename: str, topic: str) -> str:
    """Prompt template for analyzing a PDF and answering questions."""
    return (
        f"You are analyzing '{filename}'.\n"
        f"1. Run search_pdf(filename='{filename}', query='{topic}') to locate relevant sections.\n"
        f"2. Run read_pdf for the target page numbers to extract full context.\n"
        f"3. Provide a clear answer citing specific page numbers."
    )
