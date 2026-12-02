# Baseline Error Analysis — Qwen2.5-7B SkillSpan

**Branch:** `research/improvements-baseline`  
**Baseline artifact:** `results/skillspan_test_predictions.jsonl`  
**Analysis notebook:** [`notebooks/SRICL_Baseline_Error_Analysis.ipynb`](../notebooks/SRICL_Baseline_Error_Analysis.ipynb)

## Purpose

This is a descriptive audit of the existing, fixed SkillSpan test predictions. It is intended to guide research hypotheses; it does not modify the model, adapter, training notebook, predictions, or baseline metrics.

The baseline's documented custom strict span-level result is P=62.13%, R=46.01%, F1=52.87% over 3,569 test examples. This is a custom evaluator and is not verified against the paper's official evaluator.

## Main findings

| Audit item | Count |
|---|---:|
| Test examples | 3,569 |
| Examples containing at least one gold skill span | 584 |
| Examples with no `@@` or `##` markers | 3,083 |
| Gold-positive examples with no markers | 158 |
| Gold-positive examples with markers | 426 |
| Gold-negative examples with markers | 60 |
| Gold spans in the 158 unmarked gold-positive examples | 227 |
| Those 227 gold phrases found in generated text | 227 |
| Records with mismatched opening/closing marker counts | 1 |

The single malformed-marker record is index **2522**, with six opening `@@` markers and seven closing `##` markers.

## Interpretation

The most useful signal is the group of **158 gold-positive examples with no extraction markers**. Together, these examples contain 227 gold skill spans. A diagnostic phrase-presence check found every one of those gold phrases as a contiguous token sequence in the corresponding generated text (after case-folding and trimming punctuation at token edges).

This suggests that, for this particular group, the model often generated the relevant words but failed to express the required extraction boundaries. It is evidence for investigating output-format adherence and boundary marking—not proof that the model semantically recognized every skill correctly, and not a replacement for span-level evaluation.

Examples include:
- Index 350: gold span `teamwork`; output is simply `teamwork`, without markers.
- Index 416: gold span `Contributions to open source projects`; the phrase appears in the output without markers.
- Index 523: gold spans `effective communication` and `documentation`; both phrases appear in the output without markers.
- Index 455: gold span `modernizing and transforming the platform`; the phrase appears in a longer generated sentence without markers.

## Research hypothesis

**Hypothesis:** A more consistent boundary-aware target/prompt design may improve skill-span extraction by reducing cases where the model generates the correct text but omits the required `@@...##` markers.

This is a hypothesis to test, not a result.

## Next steps

1. Inspect the training notebook's prompt construction and target formatting to understand how the `@@...##` output contract is taught.
2. Inspect corresponding validation examples and quantify the same marker-adherence pattern on validation data.
3. Design one controlled boundary-aware target/prompt modification.
4. Keep the base model, train/validation split, decoding settings, and evaluation implementation fixed where possible.
5. Select the change using validation results. Evaluate the held-out test set only after the experiment is frozen.
6. Record marker adherence, malformed-output rate, precision, recall, F1, inference time, and memory use.

## Limitations

- This audit uses the test prediction artifact for diagnosis; it must not be used as a tuning loop.
- Phrase-presence matching is a simple diagnostic, not semantic evaluation or exact span alignment.
- The existing custom evaluator uses heuristic token alignment and is not confirmed to match the paper's official evaluator.
- No improvement has been implemented or measured yet.
