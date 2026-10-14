"""
End-to-end question answering engine with pluggable LLM backends and citation diagnostics.
"""
from typing import Optional, Dict, Any, List, Tuple
from ingestion.schema import Chunk
from generation.context_builder import ContextBuilder
from generation.prompts import SystemDesignPrompts


class AnswerGenerator:
    def __init__(
        self,
        context_builder: ContextBuilder,
        llm_client: Optional[Any] = None,
        model_name: str = "gpt-4o-mini"
    ):
        self.context_builder = context_builder
        self.llm_client = llm_client
        self.model_name = model_name

    def generate(
        self,
        question: str,
        retrieved_chunks: List[Tuple[Chunk, float]],
        graph_context: str = ""
    ) -> Dict[str, Any]:
        # 1. Synthesize hybrid text and graph context
        context_payload = self.context_builder.build_context(
            retrieved_chunks=retrieved_chunks,
            graph_context=graph_context
        )

        # 2. Render prompts with system design guardrails
        prompts = SystemDesignPrompts.render_prompt(
            question=question,
            context=context_payload
        )

        # 3. Call LLM (or mock fallback)
        answer_text = ""
        if self.llm_client is not None:
            try:
                response = self.llm_client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": prompts["system_prompt"]},
                        {"role": "user", "content": prompts["user_prompt"]}
                    ],
                    temperature=0.0
                )
                answer_text = response.choices[0].message.content
            except Exception as e:
                answer_text = f"[LLM Inference Error: {e}]"
        else:
            citations = [
                f"{c.metadata.get('filename')} (Chunk #{c.metadata.get('chunk_index')})"
                for c, _ in retrieved_chunks[:3]
            ]
            answer_text = (
                f"[SYNTHESIZED ANSWER]\n\n"
                f"Based on the provided corpus, the answer to '{question}' is synthesized from:\n"
                f"1. Primary Citations: {', '.join(citations)}\n"
                f"2. Graph Context detected: {'Yes' if graph_context else 'No'}\n\n"
                f"Key architectural mechanisms identified in the top passage:\n"
                f"\"{retrieved_chunks[0][0].text[:300]}...\""
            )

        return {
            "question": question,
            "answer": answer_text,
            "context_used": context_payload,
            "citations": [
                {
                    "source": c.metadata.get("filename"),
                    "chunk_id": c.chunk_id,
                    "rrf_score": score
                }
                for c, score in retrieved_chunks
            ]
        }