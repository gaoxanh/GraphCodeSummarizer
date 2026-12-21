# Hybrid CodeT5–Relation-Aware GGNN: Pilot Results

## 1. Experiment overview

This experiment evaluates a hybrid code summarization architecture that combines the CodeT5 encoder–decoder with a relation-aware GGNN over program-graph information. The current artifacts represent a **pilot run**, not a completed full-training or final test evaluation. Training this hybrid architecture is time-consuming, and the available runs have repeatedly been interrupted before completing the intended training schedule. Therefore, the results documented here are partial results from the training that could be completed, rather than results from a finished run.

## 2. Pilot training results

The pilot completed two epochs. Both training and validation loss decreased:

| Epoch | Training loss | Validation loss |
|---:|---:|---:|
| 1 | 5.035943 | 3.714584 |
| 2 | 3.841056 | 3.380781 |

- Training loss decreased by **23.73%** from epoch 1 to epoch 2.
- Validation loss decreased by **8.99%** from epoch 1 to epoch 2.

The decreasing validation loss is an encouraging sign that the model is learning on the pilot split. In particular, both training and validation loss improved over the two recorded epochs despite the run being interrupted. This is a positive preliminary training signal, but two epochs are insufficient to establish convergence or generalization performance.

## 3. Prediction diversity

The pilot prediction file contains 128 validation predictions.

| Diagnostic | Result |
|---|---:|
| Number of predictions | 128 |
| Unique predictions | 127 |
| Unique prediction rate | 99.22% |
| Top-1 prediction share | 1.56% |
| Empty prediction rate | 0.00% |
| Mean prediction length | 5.17 words |

The high unique prediction rate and low top-1 share indicate that the model did not collapse to repeatedly generating a single summary during this pilot. This is a useful decoding diagnostic, but prediction diversity alone does not demonstrate semantic correctness or summary quality.

## 4. Comparison with existing baselines

The repository contains completed CodeT5 evaluation results, including the following test-set metrics:

| Model / evaluation artifact | BLEU-4 | METEOR | ROUGE-L |
|---|---:|---:|---:|
| CodeT5 (existing test evaluation) | 0.0322* | 0.2471* | 0.3307* |
| Hybrid CodeT5–GGNN (current pilot) | Not evaluated | Not evaluated | Not evaluated |

* The CodeT5 values above are taken from the existing `results/codet5_small/test_metrics.json` artifact. They are reported as reference context only. The Hybrid pilot file contains generated predictions but no paired reference summaries or computed evaluation metrics. Therefore, these values must **not** be interpreted as a direct, controlled comparison.

A valid comparison requires evaluating Hybrid and CodeT5 on the **same held-out examples**, with the same reference summaries, decoding configuration, tokenization, and metric implementation.

## 5. Current interpretation

The pilot provides two positive preliminary signals:

1. Validation loss decreased across the two completed epochs.
2. The generated summaries show high lexical diversity, with no obvious single-output collapse.

Nevertheless, there is currently **no evidence that Hybrid outperforms the CodeT5 baseline** on BLEU-4, METEOR, or ROUGE-L. The current artifacts do not support a claim of improved summarization quality. The defensible conclusion is narrower: although long training time has repeatedly prevented completion of the full run, the available pilot shows an encouraging learning trend through decreasing training and validation loss, together with diverse generated predictions.

## 6. Limitations and next steps

- Training is time-consuming, and runs have been interrupted before the planned training schedule was completed; the available history contains only two epochs.
- Full training and final evaluation are not confirmed.
- The pilot prediction CSV does not include reference summaries, source code, or evaluation metrics.
- The pilot validation sample (128 examples) must be checked against the exact evaluation split used for the baseline.
- The current repository artifacts do not establish that a resumable full-training checkpoint was saved.

Before making a performance-improvement claim:

1. Confirm whether the interrupted run has a valid checkpoint and resume state.
2. Complete training or resume from the verified checkpoint.
3. Generate Hybrid predictions for the same held-out examples used by the CodeT5 baseline.
4. Compute BLEU-4, METEOR, and ROUGE-L using the same evaluation protocol.
5. Add a qualitative comparison of representative examples, including cases involving nested logic or data-flow dependencies.

## 7. Conclusion

The Hybrid pilot provides **encouraging preliminary training signals**, but it has not yet demonstrated better code summarization quality than CodeT5. Because training is time-consuming and the runs have been interrupted before completion, the current evidence is limited to the two recorded epochs and 128 generated predictions. The decreasing training and validation losses suggest that the model is learning; however, a matched quantitative evaluation is still required before claiming an improvement over CodeT5.
