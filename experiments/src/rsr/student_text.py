"""Instruction text for students. Deliberately contains NO Roman Urdu example spellings, so that students
are not primed towards the spellings used in the original queries or the RU-Norm lexicon."""
INSTRUCTIONS = [
    "RU-SpellRAG question writing task (about 45-60 minutes)",
    "",
    "You will see 55 questions in English that a student might ask a university help chatbot.",
    "For EACH question, please write it TWICE, in the two columns on the right:",
    "",
    "Column D - RU_SHORT: write the question in Roman Urdu exactly the way you would type it quickly",
    "  to a friend on WhatsApp or SMS. Short forms, dropped vowels and your own spellings are all fine.",
    "Column E - CM: write the question in Roman Urdu, but use English words wherever you would",
    "  naturally use them when you talk or chat (code-mixed).",
    "",
    "There is NO right or wrong spelling. We want YOUR natural way of typing.",
    "Please:",
    "  - work alone; do not look at other students' answers;",
    "  - do not use ChatGPT, Google Translate, or any other tool;",
    "  - turn off autocorrect if you type on a phone and copy into this sheet, or type directly here;",
    "  - use Latin (English) letters only - no Urdu script;",
    "  - keep the meaning the same as the English question; do not answer the question.",
    "  - if you do not understand a question, write ? in the Comment column and skip it.",
    "",
    "Do NOT write your name anywhere in this file. Your file is identified only by its code (e.g. S1).",
]
BACKGROUND_QUESTIONS = [  # optional, anonymous
    ("Device you usually type Roman Urdu on", "Phone / Laptop / Both"),
    ("How often you type Roman Urdu", "Daily / Weekly / Rarely"),
    ("First language (optional)", "e.g. Sindhi, Urdu, Saraiki, Punjabi, Balochi, Pashto, other"),
    ("Year of study", "1 / 2 / 3 / 4 / other"),
]
