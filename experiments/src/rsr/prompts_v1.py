"""Prompts used in the paper (generation prompt identical in both notebooks)."""
# AUTO-EXTRACTED VERBATIM from original/fix_rag.ipynb / baseline_rag.ipynb (commit 5118955), cell 12 / 8 / 10. DO NOT EDIT.
# Any change must go in a new versioned module (e.g. *_v2.py).

PROMPT = '''You are the Aror University student help assistant.
Answer ONLY from the context below. If the answer is not in the context, say you don't know.
Reply in the SAME language and script as the question (Roman Urdu question -> Roman Urdu answer, English -> English).
Keep it to 1-2 sentences.

Context:
{context}

Question: {question}
Answer:'''

TRANSLATE = '''Translate this university student's question into clear, standard English.
It may be written in Roman Urdu with informal spellings, or mixed with English.
Output only the English question, nothing else.

Question: {q}'''

# LLM judge (baseline only; rejected in paper, kept for reference)
JUDGE = '''Gold answer: {gold}
Model answer: {pred}
Does the model answer contain the same key fact as the gold answer (language does not matter)?
Reply with only YES or NO.'''
