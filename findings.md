# Rendezvous (CAMMA) Reproduction — Initial Results

**Subject:** Rendezvous (CAMMA) Reproduction — Initial Results

---

Hi,

First-pass reproduction of the Rendezvous surgical action-triplet model on CholecT50 is complete. Numbers below, along with caveats.

## Setup
- Hardware: NVIDIA RTX 3050 Laptop GPU, Windows 11
- Env: Python 3.9, torch 2.1.2+cu118, numpy 1.26.4, ivtmetrics 0.1.5
- Weights: `rendezvous_l8_cholect50_challenge_k0_batchnorm_lowres.pth` (official CAMMA S3)
- Dataset: CholecT50 from Kaggle (yogeshwartheboss mirror) — 15 videos of 50
- Eval split (`cholect50-challenge` test fold): VID92, VID96, VID103, VID110, VID111 — all 5 present
- Batch size: 8, num_workers: 0 (Windows multiprocessing compat)

## Results vs Paper Benchmark

| Metric | Paper | This Run | Δ |
|---|---:|---:|---:|
| AP_I   | 92.0 | 77.86 | −14.14 |
| AP_V   | 60.7 | 46.37 | −14.33 |
| AP_T   | 38.3 | 29.36 |  −8.94 |
| AP_IV  |   —  | 21.74 |   —   |
| AP_IT  |   —  | 16.11 |   —   |
| **AP_IVT** | **29.9** | **9.19** | **−20.71** |

## Observations
1. **AP_IVT is ~1/3 of paper.** Individual-component scores (I, V, T) are in a plausible range but the composition metrics (IV, IT, IVT) collapse disproportionately. This is the signature of a label-alignment issue, not a model/weight issue.
2. **Kaggle mirror ships the newer JSON format** (`labels/VIDxx.json` with per-frame rows `[triplet, instr, ix,iy,iw,ih, verb, ..., target, tx,ty,tw,th, phase]`), while the rendezvous dataloader expects legacy per-category `.txt` files. I wrote `convert_labels.py` to multi-hot each category from the row dimensions. The resulting component APs (I/V/T) look reasonable, so images and per-category labels are aligned; but if the JSON's triplet column encodes the triplet **id** (1..100), and the legacy txt encodes co-occurrence patterns differently, the IV/IT/IVT mAPs — which reference `ivtmetrics`' internal maps — would read stale labels and underperform exactly as seen. Worth cross-checking one video against an upstream CAMMA CholecT50 sample.
3. **Subset caveat.** Kaggle bundle only included 15 of 50 videos. The full test fold (5 videos) is present, so the reported APs are on the official test set — but the missing train/val videos would only matter if we were reproducing training, not eval.
4. **Runtime:** ~17 min end-to-end on the RTX 3050 at batch=8 with `num_workers=0`.

## Next Steps
- Validate the JSON→txt conversion against the `official_cholect50` format (ivtmetrics ships maps). Expect AP_IVT to jump once the triplet row format matches.
- If alignment is confirmed, rerun and then try `batch=4` with `num_workers=0` baseline timing for RTX 3050 reference.
- Optionally pull the full 50-video CholecT50 from the CAMMA-hosted source to rule out Kaggle mirror quality issues.

Raw log: `rendezvous/pytorch/__checkpoint__/run_1/rendezvous_l8_cholectcholect50-challenge_k0_batchnorm_lowres.log`

— Hari
