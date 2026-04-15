# Rendezvous Reproduction — Hari Vignesh BALAJI
## Claude Code Project Brain

> Read `memory.md` first at every session to restore current state before doing anything.

---

## Project Mission
Reproduce the **Rendezvous (CAMMA)** surgical action triplet recognition model on **CholecT50** dataset using pretrained weights and evaluate it on **RTX 3050** GPU. Goal: verify AP_IVT score vs paper's benchmark of 29.9.

---

## Machine Context
- OS: Windows 11
- GPU: NVIDIA RTX 3050 (4–8GB VRAM)
- IDE: VS Code with Claude Code
- Python env manager: conda
- Kaggle credentials: `C:\Users\harip\.kaggle\kaggle.json` ✅
- Dataset target: `C:/cholect50/`
- Weights target: `C:/rendezvous/weights/`
- Project root: wherever this CLAUDE.md lives

---

## Execution Philosophy
1. **Always check memory.md first** — do not re-run completed phases
2. **Verify before assuming** — check if a file/folder exists before creating it
3. **Small batches** — always use `--batch=8` or lower for RTX 3050
4. **Fix silently** — apply numpy patch automatically, no approval needed
5. **Log everything** — update memory.md after every phase completes
6. **Non-destructive** — never delete existing weights or dataset files

---

## Phase Definitions

### Phase 1 — Environment Setup
**Status tracked in**: memory.md → `phase1_done`
**Steps**:
```bash
conda create -n rendezvous python=3.9 -y
conda activate rendezvous
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
pip install ivtmetrics scikit-learn Pillow numpy
```
**Verify**: `python -c "import torch; print(torch.cuda.is_available())"`
**Then**: Clone repo if not present
```bash
git clone https://github.com/CAMMA-public/rendezvous.git
```
**Success condition**: `torch.cuda.is_available()` returns `True`

---

### Phase 2 — Dataset + Weights
**Status tracked in**: memory.md → `phase2_done`

#### Dataset (CholecT50 from Kaggle — Fully Automated)

**Kaggle credentials**: `C:\Users\harip\.kaggle\kaggle.json` ✅ (confirmed present)

Check if `C:/cholect50/data/` exists with at least one VID folder.
If it exists AND has VID subfolders → skip this block entirely.

If NOT present, run these commands automatically (no pause needed):
```bash
pip install kaggle
kaggle datasets download -d yogeshwartheboss/cholect50 -p C:/cholect50 --unzip
```

This will download ~13GB and unzip automatically. It may take 20–40 min.
Print progress updates every 2 minutes so the user knows it's running.

After download, verify structure:
```
C:/cholect50/
├── data/VID01/ ... VID111/    ← check at least 10 VID folders exist
├── triplet/VID01.txt ...
├── instrument/VID01.txt ...
├── verb/VID01.txt ...
└── target/VID01.txt ...
```

If Kaggle unzips into a nested subfolder (e.g. `C:/cholect50/cholect50/data/`),
automatically detect and move contents up one level to match expected structure.

If kaggle.json is missing or invalid, PAUSE and instruct:
```
PAUSE: Kaggle credentials missing.
Go to: https://www.kaggle.com/settings → API → Create New Token
Save kaggle.json to: C:\Users\harip\.kaggle\kaggle.json
Then type: continue
```

#### Pretrained Weights
Create folder `C:/rendezvous/weights/` if not exists.
Download this file:
```
URL: https://s3.unistra.fr/camma_public/github/rendezvous/rendezvous_l8_cholect50_challenge_k0_batchnorm_lowres.pth
Save to: C:/rendezvous/weights/challenge_k0.pth
```
Use Python requests or curl — whichever works on the system.

**Success condition**: Both `C:/cholect50/data/` and `C:/rendezvous/weights/challenge_k0.pth` exist.

---

### Phase 3 — Patch + Run Eval
**Status tracked in**: memory.md → `phase3_done`

#### Apply NumPy Patch
Navigate to `rendezvous/pytorch/`
In `dataloader.py`, replace ALL occurrences of `dtype=np.int,` with `dtype=np.int32,`
Do this silently using file edit — no confirmation needed.

#### Run Evaluation
```bash
cd rendezvous/pytorch
conda activate rendezvous
python run.py -e \
  --data_dir="C:/cholect50" \
  --dataset_variant=cholect50-challenge \
  --batch=8 \
  --version=1 \
  --test_ckpt="C:/rendezvous/weights/challenge_k0.pth"
```

**If OOM error**: Retry with `--batch=4`
**If CUDA not found**: Add `--gpu=0`
**Watch for**: Log file created at `./__checkpoint__/run_1/*.log`

---

### Phase 4 — Read Results + Draft Email
**Status tracked in**: memory.md → `phase4_done`

Read the `.log` file from `./__checkpoint__/run_1/`
Extract the final line matching:
```
:::::: : {AP_I} | {AP_V} | {AP_T} | {AP_IV} | {AP_IT} | {AP_IVT}
```

Compare to paper benchmarks:
| Metric | Paper | Your Run | Delta |
|---|---|---|---|
| AP_I | 92.0 | ? | ? |
| AP_V | 60.7 | ? | ? |
| AP_T | 38.3 | ? | ? |
| AP_IVT | **29.9** | ? | ? |

Then draft a research observation email with:
- Subject: "Rendezvous (CAMMA) Reproduction — Initial Results"
- Body: actual numbers, observations, delta from paper, hardware notes
- Save as `research_email_draft.md` in project root

---

## Error Handling Rules

| Error | Claude Code should |
|---|---|
| `CUDA out of memory` | Retry with `--batch=4` automatically |
| `No module named ivtmetrics` | Run `pip install ivtmetrics` and retry |
| `dtype=np.int` DeprecationWarning | Apply patch and retry |
| `FileNotFoundError VID*.txt` | Check dataset structure, print clear guidance |
| Dataset zip has different structure | Reorganise folders to match expected structure |
| Weight download fails | Try `requests.get()` with stream=True fallback |

---

## Custom Slash Commands (place in .claude/commands/)

`/status` — read memory.md and report current phase
`/run-eval` — skip to Phase 3 directly (assumes Phase 1+2 done)
`/read-results` — read log and show metric table
`/draft-email` — trigger Phase 4 email draft

---

## Important File Paths
```
CLAUDE.md          ← you are here
memory.md          ← state tracker
rendezvous/pytorch/run.py         ← eval entry point
rendezvous/pytorch/dataloader.py  ← needs np.int patch
C:/cholect50/                     ← dataset root
C:/rendezvous/weights/            ← pretrained weights
./__checkpoint__/run_1/*.log      ← eval results
research_email_draft.md           ← final output
```