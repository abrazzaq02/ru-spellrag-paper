# STUDENT COLLECTION GUIDE — held-out RU_SHORT and CM queries (R1, R11)

**Goal:** 3–5 students independently write each of the 55 English questions in **RU_SHORT** (WhatsApp-style Roman Urdu) and **CM** (Roman Urdu + English words). Total: 110 queries per student.
**Rule that protects the experiment:** students never see the original Roman Urdu queries, the RU-Norm lexicon, or each other's sheets. RU-Norm v1 was frozen on 2026-11-27 (`src/rsr/ru_norm_v1.py`, SHA-256 `a6ef8685…`) **before** collection and must not change.

## 1. Before you start (researchers)
- [ ] Check whether your department/university needs ethics or research-committee approval for collecting student-written text; if so, get it first and write the reference number on the consent form.
- [ ] Fill in the blanks in `student/consent_form.md` (contact person, licence, withdrawal deadline, payment if any) and print one copy per student.
- [ ] Choose students who were **not involved** in writing the original queries or the lexicon (co-authors are excluded). A mix of first languages (Sindhi, Urdu, Saraiki, …) and phone/laptop typists is ideal. All must be 18+.
- [ ] Upload `data/original/queries.csv`, then generate the sheets:
  `python scripts/50_prepare_student_sheets.py --students S1,S2,S3,S4,S5`
  → `data/heldout/blank_sheets/RU-SpellRAG_collection_S1.xlsx` … (question order randomised per student, seed recorded in `sheet_orders.json`).
- [ ] Keep a private key (paper or a separate password-protected file, **not** in the project folder) linking names to codes S1–S5.

## 2. Session (≈ 45–60 min per student)
1. Explain the study and collect the signed consent form. Assign the code.
2. Give the student only their own `.xlsx` file (laptop or emailed). Columns A–C are locked; they type in D (RU_SHORT), E (CM) and F (Comment).
3. Read the instructions sheet aloud. **Do not give spelling examples** (the instructions deliberately contain none) and do not correct or comment on spellings.
4. Students who normally type on a phone may type on the phone and paste, or type directly — note which in the Background sheet.
5. Stay available for questions about meaning only.
6. Collect the file and save it as `data/heldout/raw/S<n>.xlsx`. Do not edit any typed text, not even obvious typos — typos are the data.

## 3. After collection
```
python scripts/51_ingest_student_sheets.py     # -> heldout_queries.csv, review_flags.csv, excluded_rows.csv
python scripts/52_annotator_agreement.py       # -> spelling variation + lexicon coverage
```
- Look at `review_flags.csv` (Urdu script, identical to English, mostly-English RU_SHORT, RU_SHORT = CM). Flagged rows are **kept**; decide with a co-author whether any must be excluded, and record each decision and its reason in `data/heldout/exclusion_decisions.md`. Never rewrite a student's text.
- Empty or "?" cells are excluded automatically and listed in `excluded_rows.csv`; report the counts in the paper.

## 4. Spreadsheet structure (`student/RU-SpellRAG_collection_TEMPLATE.xlsx`)
| Sheet | Contents |
|---|---|
| Instructions | task text (no Roman Urdu examples) |
| Questions | No · Code (Q01…) · English question · **RU_SHORT** · **CM** · Comment — A–C locked |
| Background (optional) | device, Roman Urdu typing frequency, first language, year of study |
| _meta (hidden) | student code, random seed |

## 5. Consent form
`student/consent_form.md` — information sheet + consent tick boxes. It covers: what is collected (typed questions only; no names in data), public release of the queries under a stated licence, voluntary participation with no effect on grades, withdrawal before the release date, 18+ confirmation. Signed forms are stored separately from the data and are never uploaded to the project folder.
