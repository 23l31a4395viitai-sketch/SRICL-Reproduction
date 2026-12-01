# SRICL Reproduction

An independent reproduction of the framework described in **“Job Skill Extraction via LLM-Centric Multi-Module Framework”** (Li et al., arXiv:2604.21525v1, 23 April 2026).

> **Status:** The QLoRA fine-tuning run has completed. The SkillSpan test-set predictions have been generated. The evaluation parser and metric protocol are still being checked, so reported scores are preliminary and should not be treated as final reproduction results.

## Project overview

This project explores reproducing the paper's job-skill extraction approach using **Qwen2.5-7B-Instruct** with **QLoRA** fine-tuning.

The paper describes a multi-module framework involving semantic retrieval, in-context examples, supervised fine-tuning, and a deterministic verifier. This repository currently documents the fine-tuned model experiment; it does not yet claim a complete reproduction of every module in the paper.

## Current experiment

| Item | Configuration |
|---|---|
| Base model | [Qwen/Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) |
| Fine-tuning | QLoRA, 4-bit NF4 |
| LoRA rank | 16 |
| LoRA alpha | 32 |
| LoRA dropout | 0.05 |
| LoRA target modules | q, k, v, o projections |
| Training sequence length | 512 |
| Training examples | 38,541 prepared examples |
| Training steps | 4,818 |
| Final training loss | 0.0351 |

The final training loss is a training statistic, **not** a validation or test metric.

The adapter was trained on a Google Colab Tesla T4 GPU. The base model is not stored in this GitHub repository.

## Repository contents

The repository is being built incrementally. The intended layout is:

```text
SRICL-Reproduction/
├── README.md
├── requirements.txt
├── notebooks/
│   └── SRICL_Reproduction.ipynb
├── src/
│   ├── inference.py
│   └── evaluation.py
├── results/
│   └── evaluation_report.md
└── research/
    ├── paper_notes.md
    └── experiment_log.md
```

Files will be added as they are prepared and checked.

## Running the experiment

A Colab notebook with an **Open in Colab** link will be added here. The planned workflow is:

1. Open the notebook in Google Colab.
2. Select a GPU runtime.
3. Install the required Python packages.
4. Download the Qwen2.5-7B-Instruct base model from Hugging Face.
5. Download the trained LoRA adapter from its Hugging Face Hub location (to be published and linked here).
6. Load the adapter and run inference/evaluation on the supported test split.
7. Save predictions and evaluation outputs.

**The adapter download link and runnable notebook are not published yet.** Until those files are added, this README is a project description rather than a one-click runnable release.

## Datasets

The experiments use job-skill extraction datasets including SkillSpan, Kompetencer, Sayfullina, Gnehm, Green, and FIJO.

Dataset files are not included in this repository at present. Please obtain each dataset from its original source and follow its licence, terms of use, and citation requirements. Do not redistribute dataset contents unless the relevant licence explicitly permits it.

## Evaluation status

SkillSpan test predictions have been generated for 3,569 examples. An initial custom span-level evaluation produced a provisional F1 score, but inspection found edge cases in marker parsing and token alignment. The evaluator is being corrected before any score is presented as a final result.

There is also a methodological distinction to keep in mind: this experiment's supervised fine-tuning targets use anchored span markers (`@@...##`), while the paper's main comparison describes a BIO-only decoding interface. Results from the current custom evaluation therefore should not be presented as directly comparable to the paper's reported numbers without resolving that difference and matching the evaluation protocol.

## Reproducibility notes

- The fine-tuned artifact is a LoRA adapter; users need the base model as well.
- Training data preparation and evaluation code should be inspected alongside the notebook before interpreting results.
- GPU availability and runtime limits vary across Colab sessions. Full inference over the SkillSpan test set took approximately 92 minutes in the original T4 session; your runtime may differ.
- The project is an independent reproduction attempt, not an official implementation from the paper's authors.

## Citation

If you use the paper's method or discuss its results, cite:

Li, G. et al. **Job Skill Extraction via LLM-Centric Multi-Module Framework.** arXiv:2604.21525v1, 23 April 2026.

## License

A repository licence has not yet been selected. Until one is added, do not assume that this repository's contents are available for unrestricted reuse. The base model and datasets remain subject to their own licences and terms.


## Trained adapter

The QLoRA adapter is hosted on Hugging Face:

**[ShasankP/SRICL-Qwen2.5-7B-SRICL](https://huggingface.co/ShasankP/SRICL-Qwen2.5-7B-SRICL)**

The adapter repository contains the LoRA weights and configuration. The base model,
[Qwen/Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct),
is downloaded separately when loading the adapter. The full base model is not stored
in this GitHub repository.

## Current reproduction status

- QLoRA training completed: 4,818 steps.
- Adapter weights and model card published on Hugging Face.
- SkillSpan test predictions generated and saved locally during the experiment.
- Evaluation metric implementation is still being audited. Previously calculated
  custom scores are preliminary and should not be treated as final or paper-comparable.
- A public, end-to-end Colab evaluation notebook is still being prepared.

## Run in Google Colab

The planned notebook will install the required dependencies, load the Qwen base model
and published adapter, run inference/evaluation, and save the output artifacts.
A compatible GPU runtime is recommended; CPU-only execution may be extremely slow
for inference with this 7B model.

Dataset access and redistribution are subject to each dataset's original license.
