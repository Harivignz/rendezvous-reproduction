# Project Memory — Rendezvous Reproduction
_Claude Code reads and updates this file to track state across sessions._

---

## Current Status
```
phase1_done: true     ← conda env + repo clone
phase2_done: true     ← dataset + weights downloaded
phase3_done: true     ← eval run completed
phase4_done: true     ← email draft created
```

## Last Action
```
Phase 1 complete — Miniconda installed, rendezvous env created, torch 2.1.2+cu118 + deps installed, repo cloned. CUDA verified on RTX 3050 Laptop GPU.
```

## Known Issues
```
none yet
```

## Resolved Issues
```
none yet
```

## Notes
```
- Dataset: waiting on Kaggle download (13 GB)
- GPU: RTX 3050 confirmed
- Target metric: AP_IVT ≈ 29.9 (paper benchmark)
- Eval split: cholect50-challenge
- Weights: challenge_k0_batchnorm_lowres.pth
```

## Phase 1 Log
```
- Miniconda3 py313 installed to C:/Users/harip/miniconda3 (silent install)
- Conda ToS accepted for main/r/msys2 channels
- Env `rendezvous` created with python=3.9.25
- torch wheel download took ~20 retries (flaky network, 2.7GB); torch/torchvision installed from locally cached wheels in C:/tmp/wheels
- numpy pinned to 1.26.4 (torch 2.1.2 incompatible with numpy 2.x)
- ivtmetrics 0.1.5, scikit-learn 1.6.1, Pillow 11.3.0 installed
- torch.cuda.is_available() = True on NVIDIA GeForce RTX 3050 Laptop GPU
- Repo cloned to ./rendezvous (pytorch/ contains dataloader.py, network.py, run.py)
```

## Phase 2 Log
```
- Dataset downloaded via Kaggle CLI (yogeshwartheboss/cholect50) to C:/cholect50/
- Kaggle zip structure used new JSON format: CholecT50/videos/VIDxx/*.png + CholecT50/labels/VIDxx.json
- Reorganised: videos/ → data/ at C:/cholect50/data/
- Converted JSON labels → legacy txt format (triplet/instrument/verb/target dirs, multi-hot per frame)
  via convert_labels.py. Row schema: [triplet, instr, instr_p, ix,iy,iw,ih, verb, verb_p, tgt, tx,ty,tw,th, phase]
- Pretrained weights already present: C:/rendezvous/weights/challenge_k0.pth
- dataloader.py patched: np.int → np.int32 (4 occurrences)
```

## Phase 3 Log
```
- dataloader.py: np.int → np.int32 patch applied
- Windows spawn error w/ DataLoader num_workers=3 → patched run.py to num_workers=0 (no
  prefetch_factor/persistent_workers flags)
- Train/val splits reduced to available VIDs (test split intact: 92,96,103,110,111)
- Eval ran ~17min on RTX 3050 @ batch=8
- Log: rendezvous/pytorch/__checkpoint__/run_1/rendezvous_l8_cholectcholect50-challenge_k0_batchnorm_lowres.log
```

## Phase 4 Log
```
- research_email_draft.md written with paper-vs-run delta table + observations
- Initially flagged likely label-conversion issue
- Verified triplet IDs in Kaggle JSON ARE 0-indexed official IDs: all 2560 non-null rows
  in VID01 decompose correctly via ivtmetrics/maps.txt (i,v,t) == (col1, col7, col8)
- Found bug in convert_labels.py: had target at col 9 (target_conf, always 1). Fixed to col 8.
- Re-ran eval: results IDENTICAL (AP_IVT=0.0919 unchanged).
- Reason: challenge eval (set_chlg_eval=True in run.py) only calls mAP.update(y4=triplet, pred).
  AP_I/V/T are derived from the triplet label by ivtmetrics, so target.txt is unused.
  triplet.txt was already correct (verified above), so fixing target.txt had no effect.
- Remaining gap (AP_IVT 9.19 vs paper 29.9) is NOT a label-conversion issue.
  Likely causes: (a) k0 fold weights evaluated on the k0-challenge test set is a single-fold
  spot check vs paper's averaged number; (b) image preprocessing difference; (c) ivtmetrics
  version drift.
```

## Final Results
```
AP_I   : 77.86  (paper 92.0,  Δ −14.14)
AP_V   : 46.37  (paper 60.7,  Δ −14.33)
AP_T   : 29.36  (paper 38.3,  Δ  −8.94)
AP_IV  : 21.74
AP_IT  : 16.11
AP_IVT :  9.19  (paper 29.9,  Δ −20.71)
```
