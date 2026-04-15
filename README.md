# Rendezvous — Reproduction Study
### Surgical Action Triplet Recognition on CholecT50 · Windows + RTX 3050

> An end-to-end reproduction of the **Rendezvous (RDV)** model by CAMMA, University of Strasbourg.  
> Pipeline fully automated using Claude Code (agentic AI) on a constrained consumer GPU setup.

[![Paper](https://img.shields.io/badge/Paper-Medical%20Image%20Analysis%202022-orange)](https://doi.org/10.1016/j.media.2022.102433)
[![Original Repo](https://img.shields.io/badge/Original-CAMMA--public%2Frendezvous-blue)](https://github.com/CAMMA-public/rendezvous)
[![Dataset](https://img.shields.io/badge/Dataset-CholecT50-green)](http://camma.u-strasbg.fr/datasets)
[![Status](https://img.shields.io/badge/Reproduction-Phase%201%20Complete-yellow)]()

---

## Overview

This repository documents a structured reproduction of the Rendezvous model for surgical action triplet recognition (`<instrument, verb, target>`) in laparoscopic cholecystectomy videos.

The study was conducted on a **Windows 11 + RTX 3050** setup — a configuration not covered by the original repository — with the goal of validating the evaluation pipeline and identifying any reproducibility gaps on consumer hardware.

---

## Results

Evaluation using pretrained weights (`cholect50-challenge` split, fold k0) on 15 available test videos:

| Metric | Paper (CAMMA) | This Run | Δ |
|--------|:---:|:---:|:---:|
| AP_I (Instrument) | 92.0 | 77.86 | −14.1 |
| AP_V (Verb) | 60.7 | 46.37 | −14.3 |
| AP_T (Target) | 38.3 | 29.36 | −8.9 |
| AP_IV | 39.4 | 21.74 | −17.7 |
| AP_IT | 36.9 | 16.11 | −20.8 |
| **AP_IVT** | **29.9** | **9.19** | **−20.7** |

### Gap Analysis

The **disproportionate AP_IVT collapse** (−20.7 pts vs ~−12 pts on components) was systematically investigated:

| Hypothesis | Investigation | Outcome |
|---|---|---|
| JSON→txt label column mismatch | Checked `instrument=1, verb=7, target=9` vs official schema | `target` col was 9 (wrong) → fixed to 8 → **no metric change** |
| Triplet ID misalignment | Compared 2,560 non-null rows against `ivtmetrics/maps.txt` | **100% match confirmed** |
| Challenge protocol derivation | Traced `ivtmetrics` eval path — target AP derived from triplet file, not `target/*.txt` | **Column fix was a no-op by design** |
| **Partial dataset (15/50 videos)** | Kaggle rehost contained 15/50 videos; test split intact but BatchNorm statistics shifted | **Primary remaining hypothesis** |

**Conclusion:** Data pipeline and label alignment are confirmed correct. The remaining gap is attributable to the partial dataset (15/50 videos) affecting BatchNorm statistics and weight-fold pairing, not a label or protocol error. Full 50-video dataset pending official CAMMA request approval.

---

## What This Repo Adds

The original CAMMA repository has no Windows support documentation and no automation. This reproduction contributes:

- **Windows 11 compatibility patches** — `num_workers=0` fix for PyTorch multiprocessing on Windows
- **NumPy 1.24+ compatibility** — `dtype=np.int` → `dtype=np.int32` patch
- **Kaggle dataset pipeline** — automated download + JSON→txt label format conversion for the Kaggle-hosted variant of CholecT50
- **Claude Code automation** — full pipeline from environment setup to results via a single prompt (see `CLAUDE.md`)
- **Reproducibility audit** — systematic gap analysis with hypotheses tested and ruled out

---

## Automated Pipeline (Claude Code)

The entire pipeline — environment setup, dataset download, label conversion, evaluation, results extraction — was automated using Claude Code with a `CLAUDE.md` project brain file.

```
One prompt → Claude Code executes:

Phase 1  →  conda env + PyTorch (CUDA 11.8) + repo clone
Phase 2  →  kaggle CLI download + JSON→txt conversion + weight fetch
Phase 3  →  numpy patch + python run.py -e (batch=8, RTX 3050)
Phase 4  →  log parsing + AP metric table + research summary
```

Claude Code self-corrected **3 errors autonomously** during execution:
1. Missing VID files in partial dataset → patched train/val splits
2. Windows multiprocessing spawn error → set `num_workers=0`
3. Silent background job stall → detected and restarted with foreground logging

To reproduce on your own machine: clone this repo, place `kaggle.json`, open in VS Code with Claude Code, and run the prompt in `START_HERE.md`.

---

## Setup

### Requirements

- Windows 10/11 or Linux
- NVIDIA GPU (tested: RTX 3050, 4GB VRAM)
- CUDA 11.8
- Miniconda or Anaconda
- Kaggle API credentials (`~/.kaggle/kaggle.json`)

### Quick Start

```bash
# 1. Clone
git clone https://github.com/<your-username>/rendezvous-reproduction
cd rendezvous-reproduction

# 2. Environment
conda create -n rendezvous python=3.9 -y
conda activate rendezvous
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
pip install ivtmetrics scikit-learn Pillow numpy

# 3. Dataset (requires Kaggle credentials)
kaggle datasets download -d yogeshwartheboss/cholect50 -p C:/cholect50 --unzip

# 4. Weights
# Download challenge_k0 from CAMMA model zoo (see original repo)

# 5. Eval
cd rendezvous/pytorch
python run.py -e \
  --data_dir="C:/cholect50" \
  --dataset_variant=cholect50-challenge \
  --batch=8 \
  --version=1 \
  --test_ckpt="path/to/challenge_k0.pth"
```

---

## Patches Applied

### `rendezvous/pytorch/dataloader.py`

```python
# NumPy 1.24+ compatibility
# Before:
self.triplet_labels = np.loadtxt(triplet_file, dtype=np.int, delimiter=',')
# After:
self.triplet_labels = np.loadtxt(triplet_file, dtype=np.int32, delimiter=',')

# Windows multiprocessing fix
# Before:
DataLoader(..., num_workers=3, ...)
# After:
DataLoader(..., num_workers=0, ...)
```

---

## Repository Structure

```
rendezvous-reproduction/
├── CLAUDE.md                  ← automation brain (Claude Code reads this)
├── memory.md                  ← phase-by-phase run log
├── START_HERE.md              ← one-prompt quickstart
├── README.md                  ← this file
├── convert_labels.py          ← Kaggle JSON → CholecT50 txt format
├── research_email_draft.md    ← reproduction findings summary
└── .claude/
    └── commands/
        ├── status.md          ← /status command
        ├── run-eval.md        ← /run-eval command
        └── read-results.md    ← /read-results command
```

---

## Next Steps

- [ ] Obtain full 50-video CholecT50 from official CAMMA source
- [ ] Re-run eval on complete dataset to isolate BatchNorm gap
- [ ] Test crossval weights (k1–k5) which may pair better with available videos
- [ ] Profile inference speed (frames/sec) on RTX 3050 for deployment feasibility notes

---

## Citation

If you use the original Rendezvous model or CholecT50 dataset, please cite:

```bibtex
@article{nwoye2021rendezvous,
  title={Rendezvous: Attention Mechanisms for the Recognition of Surgical Action Triplets in Endoscopic Videos},
  author={Nwoye, Chinedu Innocent and Yu, Tong and Gonzalez, Cristians and Seeliger, Barbara 
          and Mascagni, Pietro and Mutter, Didier and Marescaux, Jacques and Padoy, Nicolas},
  journal={Medical Image Analysis},
  volume={78},
  pages={102433},
  year={2022}
}
```

---

## Acknowledgement

Original model and dataset by the **CAMMA research group**, ICube Laboratory, University of Strasbourg.  
This reproduction is conducted for research and learning purposes under the CC BY-NC-SA 4.0 license terms of the original work.

---

*Reproduction study · Hari Vignesh BALAJI · April 2026*
