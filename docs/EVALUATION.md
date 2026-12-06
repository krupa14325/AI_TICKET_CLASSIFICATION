# Evaluation Report

## Dataset

- 10 synthetic IT tickets (T001–T010) with title, description, symptoms, category, subcategory, priority, intent, application, affected service, environment, assignment group and resolution.
- Includes near-duplicate resumes (T007/T010 VPN, T002/T006 Outlook) to exercise duplicate detection, and open tickets without a resolution to exercise fallback.
- All records are synthetic; labels are generated, not real-world.

## Methods

- **Classification (FR-01):** TF-IDF (1–2 grams) + logistic regression per field, evaluated with leave-one-out cross-validation.
- **Retrieval (FR-02):** sentence-transformer embeddings (`all-MiniLM-L6-v2`) indexed with FAISS inner product (cosine). A ticket counts as relevant when it shares a subcategory or affected service. Metric: Hit@3.
- **Recommendation (FR-03/04):** Gemini grounded on retrieved resolved tickets, with a deterministic nearest-resolution fallback.
- **MTTR (FR-09):** computed from `created_at` → `resolved_at` and compared against a synthetic manual baseline per ticket.

## Results

### Classification accuracy (leave-one-out)

| Field | Accuracy |
|---|---|
| category | 40.0% |
| subcategory | 0.0% |
| priority | 60.0% |
| intent | 30.0% |

> Subcategory accuracy is low because the 10-ticket set contains mostly unique subcategories, so leave-one-out cannot learn them. This is a data-size limitation, not a ranking failure.

### Duplicate / similarity retrieval

- Hit@3 on tickets with a known related ticket: **83.33%** (6 queries evaluated).

| Query | Expected related | Top-3 retrieved | Hit |
|---|---|---|---|
| T001 | T005 | T007, T002, T009 | False |
| T002 | T006 | T004, T006, T009 | True |
| T005 | T001 | T003, T001, T006 | True |
| T006 | T002 | T002, T009, T004 | True |
| T007 | T010 | T010, T001, T002 | True |
| T010 | T007 | T007, T001, T002 | True |

### MTTR (synthetic baseline)

- Resolved tickets: 9
- Average MTTR with assistant: 123.67 min
- Average manual baseline: 172.22 min
- Improvement: 28.19%
- Average time to recommendation: 13.0 min

### Assistant usage summary

- Analyses: 4
- Escalation rate: 25.0%
- Low-confidence rate: 25.0%
- LLM answer rate: 100.0%
- Average classification confidence: 35.78%
- Average recommendation confidence: 71.7%

## Observed errors

- Ambiguous tickets with no matching service produce low similarity; the assistant escalates instead of inventing a resolution.
- Logistic-regression classification is weak on subcategory because of the tiny, sparse label set.
- Gemini wording varies between runs; the structured schema keeps fields stable but narrative text is non-deterministic.

## Known limitations

- Only 10 synthetic tickets; accuracy estimates are indicative only.
- Baseline MTTR values are synthetic, not measured from real analysts.
- Retrieval is rebuilt in-process from SQLite and is not yet a sharded/ANN index; fine for this scale, needs scaling for production.
- Sensitive-content handling is out of scope for the prototype; no PII redaction is applied.
