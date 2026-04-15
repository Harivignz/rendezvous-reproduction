# Rendezvous Reproduction — One-Shot Claude Code Prompt

Copy and paste the text below into Claude Code (in VS Code terminal).
That's all you need to do. Claude Code will run the entire pipeline.

---

## The Prompt (paste this into Claude Code):

```
Read CLAUDE.md and memory.md carefully. 

Execute the full Rendezvous (CAMMA) reproduction pipeline from Phase 1 to Phase 4 as documented.

Rules:
- Check memory.md before starting each phase — skip any already marked done
- Update memory.md after each phase completes
- If you need to pause for a user action (dataset download), print PAUSE clearly and wait
- Use conda activate rendezvous before any python commands
- Always use --batch=8, fall back to --batch=4 on OOM
- Apply the numpy patch silently without asking
- At the end, read the results log and save research_email_draft.md

Begin with Phase 1. Go.
```

---

## What Claude Code Will Do Automatically:

| Step | Action |
|---|---|
| 1 | Creates `rendezvous` conda env, installs PyTorch + deps |
| 2 | Clones `github.com/CAMMA-public/rendezvous` |
| 3 | Pauses → asks you to download CholecT50 from Kaggle |
| 4 | Downloads pretrained weights from s3.unistra.fr |
| 5 | Patches `dataloader.py` (np.int fix) |
| 6 | Runs `python run.py -e` with correct flags |
| 7 | Monitors for errors, auto-retries with smaller batch |
| 8 | Reads log file, extracts AP metrics |
| 9 | Drafts research email with results |

---

## Resume After Interruption

If session breaks mid-way, just type:
```
Resume the Rendezvous pipeline. Check memory.md for current state.
```

---

## Quick Commands (after setup)

| Type this | Effect |
|---|---|
| `/status` | Shows which phases are done |
| `/run-eval` | Jumps straight to eval (skip Phase 1+2) |
| `/read-results` | Extracts and displays final AP metrics |

---

*Hari Vignesh BALAJI — Surgical AI Reproduction Study*
