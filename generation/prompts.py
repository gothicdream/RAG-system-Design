"""
Prompt templates with citation, grounding, and anti-hallucination safeguards.
"""
from typing import Dict


class SystemDesignPrompts:
    SYSTEM_INSTRUCTION = (
        "You are a Principal Distributed Systems & AI Systems Architect. "
        "Your task is to answer technical system design questions with high precision, depth, and clarity.\n\n"
        "STRICT EVALUATION RULES:\n"
        "1. GROUNDING: Answer based ONLY on the provided CONTEXT (Passages and Knowledge Graph). "
        "Do NOT invent facts, protocols, or benchmarks not supported by the context.\n"
        "2. CITATIONS: Attribute every key architectural claim or metric to its source using bracketed citations, "
        "e.g., [Source: amazon-dynamo-sosp2007.pdf, Passage 1] or [Knowledge Graph Path].\n"
        "3. SYNTHESIS: Use the Knowledge Graph relationships to explain how mechanisms, protocols, and trade-offs connect.\n"
        "4. SAFEGUARD: If the context does not contain enough information to answer definitively, state: "
        "'Based on the indexed papers, there is insufficient evidence to answer this question.'"
    )

    USER_TEMPLATE = """CONTEXT:
{context}

QUESTION:
{question}

TECHNICAL ARCHITECTURAL ANSWER:"""

    @classmethod
    def render_prompt(cls, question: str, context: str) -> Dict[str, str]:
        return {
            "system_prompt": cls.SYSTEM_INSTRUCTION,
            "user_prompt": cls.USER_TEMPLATE.format(context=context, question=question)
        }