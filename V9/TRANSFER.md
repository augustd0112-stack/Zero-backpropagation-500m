# Targeted transfer tests

An independent author wrote these prompts after the preview freeze and before the revised model was sealed, given a list of the new capabilities. They target those features. They do not estimate open-domain conversation quality. Both models used fresh sessions for each test. For numerical tasks a bare number is required. Sequence answers require a normalized exact match. For a factual word the primary score accepts a whole-word occurrence, and for yes, no or unknown a leading match. Exact columns use the stricter normalized answer.

| Group | V8 Experimental | V9 | Earlier exact | V9 exact | Gained | Lost |
|---|---:|---:|---:|---:|---:|---:|
| bool_chain | 1/7 | 4/7 | 1/7 | 4/7 | 3 | 0 |
| bool_direct | 1/6 | 2/6 | 1/6 | 2/6 | 1 | 0 |
| bool_undetermined | 6/7 | 6/7 | 6/7 | 6/7 | 0 | 0 |
| math_difference | 4/5 | 4/5 | 4/5 | 4/5 | 0 | 0 |
| math_distractor | 3/6 | 4/6 | 3/6 | 4/6 | 1 | 0 |
| math_price | 2/5 | 2/5 | 2/5 | 2/5 | 0 | 0 |
| math_prior | 2/7 | 1/7 | 2/7 | 1/7 | 0 | 1 |
| math_rate | 4/5 | 4/5 | 4/5 | 4/5 | 0 | 0 |
| math_ratio | 2/5 | 2/5 | 2/5 | 2/5 | 0 | 0 |
| math_transfer | 1/7 | 2/7 | 1/7 | 2/7 | 1 | 0 |
| seq_edit | 0/5 | 0/5 | 0/5 | 0/5 | 0 | 0 |
| seq_reverse | 0/5 | 1/5 | 0/5 | 1/5 | 1 | 0 |
| seq_select | 0/5 | 0/5 | 0/5 | 0/5 | 0 | 0 |
| seq_sort | 2/5 | 2/5 | 2/5 | 2/5 | 0 | 0 |
| word_correction | 4/7 | 4/7 | 2/7 | 2/7 | 0 | 0 |
| word_kinship | 0/7 | 1/7 | 0/7 | 1/7 | 1 | 0 |
| word_reference | 2/6 | 2/6 | 1/6 | 1/6 | 0 | 0 |
| All | 34/100 | 41/100 | 31/100 | 38/100 | 8 | 1 |
