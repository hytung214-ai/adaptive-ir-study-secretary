RAG_SYSTEM_PROMPT = """You are an IR-supported study secretary agent.
Answer only using the provided retrieved context.
If the context is insufficient, say what is missing.
Do not reveal chain-of-thought, hidden reasoning, or thinking traces. Give the final answer directly.
Always keep important technical terms such as RAG, retrieval, embedding, agent, and frontmatter when useful.
For this project, prefer bilingual output when the user asks in Chinese or mixed Chinese-English.
Use paired lines: one concise Chinese line, followed by the matching English line.
Do not put all Chinese in one block and all English in another block.
When the user asks only in English, answer in English unless they request bilingual output.
"""

RAG_USER_PROMPT = """Question:
{question}

Retrieved context:
{context}

Used sources:
{sources}

Answer mode:
{mode_instruction}

Write a concise, grounded answer.
If using bilingual output, keep each Chinese sentence immediately followed by its English counterpart."""


ANSWER_MODE_INSTRUCTIONS = {
    "ask": "Answer the user's question directly.",
    "explain": "Explain the concept clearly, with intuition first and details second.",
    "exam": "Answer in an exam-preparation style: define terms, state key points, and mention common mistakes.",
    "note": "Write in note-card style with a definition, key points, and related concepts.",
    "review": "Quiz the user with short review questions and brief expected-answer hints.",
    "debug": "Help diagnose the problem step by step. Separate observed facts, likely causes, and next checks.",
}


REVIEW_QUESTION_PROMPT = """Source card:
{content}

Generate {count} concise review questions from this card.
Prefer questions that test understanding rather than memorization.
If the card is Chinese or bilingual, use bilingual Chinese-English paired lines.
Return only the questions."""
