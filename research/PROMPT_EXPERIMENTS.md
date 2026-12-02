# Controlled Prompt Experiments — SkillSpan Validation

**Branch:** `research/improvements-baseline`  
**Model:** Qwen2.5-7B-Instruct with the existing SRICL LoRA adapter  
**Split:** SkillSpan validation  
**Sample:** 300 identical examples for baseline, Experiment A, and Experiment B  
**Evaluator:** `custom_strict_token_span_v1`

## Experimental conditions

- **Baseline:** original extraction instruction.
- **Experiment A:** expanded skill-category guidance.
- **Experiment B:** baseline instruction plus precise span-boundary guidance: mark complete skill expressions, avoid unrelated surrounding words, and keep adjacent distinct skills separate.
- Same model, adapter, validation examples, gold labels, evaluator, and generation settings for all conditions.
- Greedy decoding (`do_sample=False`), `max_new_tokens=256`.
- No model training or adapter updates.

A and B are separate prompt variants; B does not combine A's category expansion with its boundary guidance.

## Results

| Metric | Baseline | Experiment A | Experiment B |
|---|---:|---:|---:|
| Examples | 300 | 300 | 300 |
| Gold spans | 117 | 117 | 117 |
| Predicted spans | 84 | 87 | 90 |
| True positives | 51 | 53 | 56 |
| False positives | 33 | 34 | 34 |
| False negatives | 66 | 64 | 61 |
| Precision | 60.71% | 60.92% | **62.22%** |
| Recall | 43.59% | 45.30% | **47.86%** |
| F1 | 50.75% | 51.96% | **54.11%** |

Experiment B is strongest on this sample: +3.36 F1 percentage points over baseline and +2.15 points over A.

## Paired bootstrap

10,000 paired resamples were drawn over the same 300 examples. Corpus-level F1 was recomputed from summed TP, FP, and FN counts.

| Contrast | Observed F1 difference | 95% bootstrap interval | Positive resamples |
|---|---:|---:|---:|
| A − Baseline | +1.21 pp | [−6.37, +9.35] pp | 61.49% |
| B − Baseline | +3.36 pp | [−3.04, +10.01] pp | 84.36% |
| B − A | +2.15 pp | [−3.36, +7.69] pp | 75.83% |

All intervals include zero. The results are **promising but statistically inconclusive**. Positive-resample percentages are descriptive bootstrap statistics, not probabilities that an improvement is true.

## Limitations

- This is an exploratory 300-example validation comparison, not a full-validation result or held-out test result.
- The metric is the project's custom strict span evaluator, using marker parsing and heuristic `SequenceMatcher` token alignment. It is not verified as the paper's official evaluator.
- These results do not establish a statistically significant improvement and must not be presented as official SRICL paper scores or a complete reproduction claim.

## Reproduce the reported comparison

Open [the CPU-only evaluation notebook](../notebooks/SRICL_Prompt_Experiments_Evaluation.ipynb) in Colab and choose **Runtime → Run all**. It downloads the saved per-example evaluation counts and runs `scripts/evaluate_prompt_experiments.py`. No model, adapter, GPU, or Google Drive access is required.

The included counts reproduce aggregate metrics and paired bootstrap intervals. **Raw generated validation prediction text is not included in this branch package**, so the notebook does not independently rerun marker parsing from raw generations. The raw predictions remain in the experimenter's working results folder.

Respect the SkillSpan dataset attribution and licence terms documented in the repository README.
