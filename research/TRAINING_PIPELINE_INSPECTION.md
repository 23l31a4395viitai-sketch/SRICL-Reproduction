# Training Pipeline Inspection and Validation Audit Plan

Branch: `research/improvements-baseline`

## Scope

The original `SRICL_Reproduction.ipynb` was inspected directly. It contains 345 cells. The original notebook was not modified.

## What the original pipeline does

### 1. Dataset handling

The notebook loads these six datasets from the `jjzha` Hugging Face dataset namespace:

- SkillSpan
- Kompetencer
- Sayfullina
- Gnehm
- Green
- FIJO

It maps each dataset to its language and retains the original dataset splits when creating the unified representation.

### 2. Target construction

The training target is generated from the `tags_skill` BIO annotations. The `tags_knowledge` field is retained in the unified data but is not used as the extraction target.

The final BIO-to-anchored conversion inserts `@@` before a skill span and `##` after it. The conversion handles BIO entity-type transitions and treats an orphan `I` tag as the beginning of a span. The resulting target retains the sentence text, with markers inserted around the skill tokens.

### 3. Instruction and input format

The instruction asks the model to identify professional skill-related spans, interpret the sentence in its original language, preserve the sentence exactly, and mark each skill with `@@...##`. It asks for the unchanged sentence when no skill is present.

The input contains the dataset name, language, and sentence. The same general instruction is applied across datasets.

### 4. Chunking and training data

Long training examples are split into chunks. The chunking routine checks candidate boundaries so that it does not split a continuing skill span. It reconstructs each original training example from its chunks and asserts that the tokens and BIO tags are preserved.

The actual chunk-building loop iterates over `splits["train"]` only. The resulting examples from all six datasets are combined into one shared training dataset. The notebook reports 38,541 prepared training chunks.

During tokenization, prompt tokens receive label `-100`, so they are excluded from the language-model loss. The response tokens, including the anchored markers, are trained. An EOS token is appended to the response.

### 5. Validation and test usage

The notebook creates anchored targets for the dataset splits and checks that validation/test split sizes remain unchanged. However, the training dataset is built from the prepared training examples only. The inspected training path does not use validation data for checkpoint selection, early stopping, or model selection.

This means validation data is available for a controlled development stage, but a validation evaluation protocol still needs to be established. The test split must remain reserved for final comparison.

## Research implication

The existing training pipeline already teaches the model the anchored output format. Therefore, we should not assume that the issue is simply that the training targets lack markers. A better first step is to establish how the current adapter behaves on held-out validation data and inspect its errors there.

The first hypothesis to investigate is whether the existing prompt/target setup has a boundary-marking weakness, rather than assuming that it does. We should compare the baseline adapter's validation predictions against gold anchored targets and classify:
- skill phrase omitted;
- skill phrase generated but unmarked;
- boundary too wide or too narrow;
- sentence text modified or omitted;
- malformed or incomplete markers;
- no-skill examples handled incorrectly.

The test-set audit already completed is descriptive evidence only. It must not be used to select prompts, thresholds, or training changes.

## Next artifact

`notebooks/SRICL_Validation_Split_Audit.ipynb` is a CPU-only notebook that:
- loads only the validation split for each of the six datasets;
- reproduces the original BIO-to-anchored conversion;
- reports examples, positive/negative examples, skill spans, and token counts;
- checks token/tag length consistency and marker-count consistency;
- prints one positive and one negative validation example per dataset;
- does not load a model, run inference, train, or access test examples.

## Next steps after running the audit

1. Confirm all six validation splits load and inspect their summary.
2. Generate baseline adapter predictions on validation data only, using the existing inference prompt and decoding settings as closely as possible.
3. Categorize validation errors and decide whether a boundary-aware intervention is justified.
4. Only then create a separate experimental notebook and run one controlled change at a time.

No model weights or original training files were changed.
