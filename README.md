# GraphCodeSummarizer

Source code summarization for Python with a **Graph2Seq** model: a relation-aware **GGNN** encoder over the
AST (optionally with data-flow edges) and a **GRU decoder with Bahdanau attention**.
Course project for IE233, *Graph Neural Networks in Software Mining*. Data: CodeSearchNet (Python).

## Main results (1,100 fixed test samples, same metric code for all models)

| Model | Decoding | BLEU-4 (corpus) | ROUGE-L | METEOR |
|---|---|---|---|---|
| Packed GRU + Bahdanau (baseline) | greedy | 1.49 | 22.36 | 15.67 |
| GGNN, AST only | greedy | 1.68 | 25.84 | 17.93 |
| GGNN, AST + data-flow | greedy | 1.74 | 25.67 | 18.13 |
| Packed GRU + Bahdanau | beam 4 | 1.45 | 21.77 | 14.99 |
| GGNN, AST only | beam 4 | 1.60 | 25.77 | 18.07 |
| GGNN, AST + data-flow | beam 4 | 1.59 | 25.71 | 18.31 |

- GGNN beats the sequence baseline by about 3.3 ROUGE-L points (paired bootstrap, 95% CI [2.53, 4.08]).
- Adding data-flow edges gives no measurable gain over AST only (-0.17, CI [-0.70, 0.34]).
- Beam search does not improve the scores meaningfully over greedy decoding.
- Absolute scores are low and outputs are often repetitive; see *Limitations*.

## Repository layout

- `notebooks/` – experiments in order (00-28). Main notebooks:
  - `07B_Packed_GRU_Clean_Target_1100.ipynb` – baseline, metrics, bootstrap, beam search for the baseline
  - `18M_Fixed_Training_GGNN_GRU.ipynb` – final GGNN training (AST-only and AST+data-flow) and beam search
  - `00_Demo_Inference.ipynb` – inference demo
  - `archive/` – diagnostic and abandoned experiments, kept for history
- `results/` – metrics, predictions, training histories, figures data
- `reports/` – audit reports (training pipeline, graph contribution, target quality)
- `artifacts/` – vocabularies, configs, preprocessed data
- `checkpoints/`, `*.pt` – model weights tracked with Git LFS (pointer files if LFS is not fetched)
- `download_dataset.py` – downloads CodeSearchNet (Python)

## Setup

```bash
pip install -r requirements.txt
python download_dataset.py        # saves data to ./data/raw/codesearchnet_python
```

The notebooks were run on Google Colab with a T4 GPU and Google Drive for checkpoints.
Run them in numeric order; large graph shards and checkpoints are not stored in this repo.
If you only want to look at the results, open the files in `results/`.

## Evaluation protocol

BLEU-4 (corpus, smoothed and sentence-average), ROUGE-L F1 and METEOR on the same 1,100 test samples,
same tokenizer for every model. Differences are tested with a paired bootstrap on per-sample ROUGE-L
(3,000 resamples, seed 0).

## Limitations

- Only 1,100 of ~20k test samples were used for the final comparison.
- Baseline training targets only approximate the cleaning used for the GGNN.
- Metrics were re-implemented by the team and can differ slightly from library versions.
- Checkpoints were taken at steps 69,500 (AST+data-flow) and 71,500 (AST-only), not at the final step.

---

## Tóm tắt (Tiếng Việt)

Đồ án IE233: tóm tắt mã nguồn Python bằng Graph2Seq (encoder GGNN trên AST, decoder GRU + Bahdanau attention).
GGNN hơn baseline GRU khoảng 3,3 điểm ROUGE-L (có ý nghĩa thống kê); cạnh data-flow chưa cho thấy cải thiện so với
chỉ dùng AST; beam search không cải thiện đáng kể so với greedy.
Cài đặt: `pip install -r requirements.txt`, rồi `python download_dataset.py`. Chạy các notebook trong `notebooks/` theo thứ tự số.
Xem kết quả nhanh: thư mục `results/` hoặc bản dashboard đính kèm.
