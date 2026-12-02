# SRICL Reproduction — Qwen2.5-7B SkillSpan Experiment

An independent reproduction attempt based on **Li et al., “Job Skill Extraction via LLM-Centric Multi-Module Framework”** (arXiv:2604.21525v1, 23 April 2026).

> **Current status:** QLoRA training and SkillSpan test-set inference are complete. The saved predictions are published in this repository. The current custom strict span-level result is **52.87% F1** (62.13% precision, 46.01% recall) on 3,569 SkillSpan test examples. This is not verified against the paper's official evaluator and is not claimed as a complete reproduction of the multi-module SRICL framework.

## Start here: evaluate the completed predictions

**The recommended reviewer/guide workflow does not require training, inference, a GPU, Google Drive, or access to the author's accounts.**

1. Open the evaluation notebook in Colab:  
   [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/23l31a4395viitai-sketch/SRICL-Reproduction/blob/main/notebooks/SRICL_Evaluation.ipynb)
2. Choose **Runtime → Run all**.
3. The notebook downloads the published SkillSpan predictions, verifies the file checksum and all 3,569 records, recomputes the custom strict span-level metrics, and checks them against the versioned JSON report.

The evaluation notebook is a CPU-only artifact-validation and custom metric-recomputation workflow. It **does not** load Qwen, load the adapter, or run inference. The current custom result is 52.87% F1, but it remains distinct from—and is not verified against—the paper's official evaluator.

### Published evaluation artifacts

- [SkillSpan test predictions (JSONL, 3,569 records)](results/skillspan_test_predictions.jsonl)
- [Audited custom metrics (JSON)](results/skillspan_corrected_results.json)
- [Baseline preliminary metrics (JSON)](results/skillspan_baseline_results.json)
- [Alternative custom metrics (JSON)](results/skillspan_strict_custom_results.json)

Each prediction record contains the test example index, original tokens, gold BIO tags, and the model's anchored-span prediction.

## Optional: run fresh inference with the trained adapter

If a reviewer wants to independently run the model rather than inspect the already-generated predictions, use the separate [full inference notebook](notebooks/SRICL_Inference.ipynb):

[Open the inference notebook in Google Colab](https://colab.research.google.com/github/23l31a4395viitai-sketch/SRICL-Reproduction/blob/main/notebooks/SRICL_Inference.ipynb)

This optional workflow downloads the SkillSpan test split, loads the Qwen base model and published LoRA adapter, and generates predictions. It requires a compatible GPU and may take substantial time. It is **not** needed for the recommended evaluation-only workflow.

## Model and training details

| Item | Configuration |
|---|---|
| Base model | [Qwen/Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) |
| Trained adapter | [ShasankP/SRICL-Qwen2.5-7B-SRICL](https://huggingface.co/ShasankP/SRICL-Qwen2.5-7B-SRICL) |
| Fine-tuning | QLoRA, 4-bit NF4 |
| LoRA rank / alpha | 16 / 32 |
| LoRA dropout | 0.05 |
| Target modules | q, k, v, o projections |
| Prepared training examples | 38,541 |
| Training steps | 4,818 |
| Final training loss | 0.0351 |

The final training loss is a training statistic, not a validation or test metric. The base model is not stored in this GitHub repository; it is downloaded from its Hugging Face model page when fresh inference is requested.

The original full training notebook is preserved at [SRICL_Reproduction.ipynb](SRICL_Reproduction.ipynb).

## Evaluation caveats

The saved predictions cover 3,569 SkillSpan test examples. The prediction artifact has been checked for contiguous unique indices, required fields, token/gold-tag length agreement, valid BIO labels, and non-empty string predictions.

The current custom result is **P=62.13%, R=46.01%, F1=52.87%** (TP=502, FP=306, FN=589). It is a documented custom result, not a final claim that the paper has been exactly reproduced. In particular:

- The evaluator uses marker-aware parsing and `SequenceMatcher` token alignment. The alignment is heuristic when repeated tokens create ambiguity.
- Index 2522 contains one unmatched closing marker. It is reported as a parser diagnostic, not as a standalone false positive; the unpredicted gold span remains a false negative.
- Index 3105 contains a predicted span that cannot be aligned contiguously because the generated text omits a repeated token. It is counted as an unaligned false positive, and the missed gold span remains a false negative.
- The paper's short description of STRICT span matching does not fully specify an executable evaluator.
- This experiment's supervised targets use anchored markers (`@@...##`), while the paper's main comparison describes a BIO-only decoding interface.
- Dataset preparation counts differ from the counts reported in the paper and need investigation before claiming a faithful reproduction.

Do not compare the provisional score directly with the paper's reported score or describe this project as a complete reproduction of every SRICL module.

## Dataset provenance

SkillSpan: Zhang, M., Jensen, K., Sonniks, S., and Plank, B. (2022). *SkillSpan: Hard and Soft Skill Extraction from English Job Postings*. Proceedings of NAACL-HLT 2022, pp. 4962–4984. https://doi.org/10.18653/v1/2022.naacl-main.366

The source Hugging Face dataset card identifies the `jjzha/skillspan` release as CC-BY-4.0. Attribution and the dataset's licence terms must be respected. The predictions artifact includes test tokens and gold labels to make the evaluation pairing self-contained.

## Research direction

Future improvements will be developed in separate Git branches and evaluated against the same fixed test examples and a documented evaluator. Each experiment should record its code/configuration changes, metrics, and—when training is required—its own adapter artifact. Improvements should only be claimed when supported by comparable evaluation results.

## Citation

Li, G. et al. **Job Skill Extraction via LLM-Centric Multi-Module Framework.** arXiv:2604.21525v1, 23 April 2026.

## Licensing

The base model, adapter, datasets, paper, and this repository may have different licence terms. Check the licence and usage conditions of each component before redistribution or reuse. No blanket licence for all third-party assets is implied by this repository.


## Prompt improvement study — validation split

Two prompt-only experiments were completed on the same 300 SkillSpan validation examples. Experiment A expanded skill-category guidance; Experiment B added precise span-boundary guidance to the original baseline prompt. No model or adapter weights were changed, and no training was performed.

| Metric | Baseline | Experiment A | Experiment B |
|---|---:|---:|---:|
| Precision | 60.71% | 60.92% | **62.22%** |
| Recall | 43.59% | 45.30% | **47.86%** |
| F1 | 50.75% | 51.96% | **54.11%** |

Experiment B's observed F1 gain over baseline is **+3.36 percentage points**. Its paired-bootstrap 95% interval is **[−3.04, +10.01] points**, which includes zero. Treat this as promising but statistically inconclusive, and as an exploratory 300-example validation result—not a held-out test result or an official paper score.

- [Prompt experiment report](research/PROMPT_EXPERIMENTS.md)
- [CPU-only evaluation notebook](notebooks/SRICL_Prompt_Experiments_Evaluation.ipynb)
- [Per-example comparison counts (compressed CSV)](results/validation_prompt_study/experiment_A_B_per_example_counts.csv.gz)
- [Recorded metrics and bootstrap results](results/validation_prompt_study/experiment_A_B_final_comparison_metrics.json)
- [Experiment prompts and configuration](results/validation_prompt_study/experiment_A_B_metadata.json)

The CPU-only workflow recomputes aggregate metrics and paired bootstrap intervals from saved per-example TP/FP/FN and parser-diagnostic counts. Raw generated validation prediction text is not included in this branch package, so the workflow does not independently rerun marker parsing from raw generations. The raw predictions remain in the experimenter's working results folder.
