"""Convert CholecT50 JSON labels → legacy txt format required by rendezvous dataloader.
Each annotation row: [triplet, instrument, instr_prob, ix,iy,iw,ih, verb, verb_prob, target, tx,ty,tw,th, phase]
Negative id == no label.
"""
import json, os, glob

SRC_LABELS = "C:/cholect50/CholecT50/labels"
DST = "C:/cholect50"
N = {"triplet": 100, "instrument": 6, "verb": 10, "target": 15}
COL = {"triplet": 0, "instrument": 1, "verb": 7, "target": 8}

for cat in N:
    os.makedirs(os.path.join(DST, cat), exist_ok=True)

for jp in sorted(glob.glob(os.path.join(SRC_LABELS, "VID*.json"))):
    vid = os.path.splitext(os.path.basename(jp))[0]
    d = json.load(open(jp))
    anns = d["annotations"]
    frames = sorted(int(k) for k in anns)
    files = {cat: open(os.path.join(DST, cat, vid + ".txt"), "w") for cat in N}
    for f in frames:
        rows = anns[str(f)]
        multi = {cat: [0] * N[cat] for cat in N}
        for r in rows:
            for cat, col in COL.items():
                idx = r[col]
                if idx is None:
                    continue
                idx = int(idx)
                if idx >= 0 and idx < N[cat]:
                    multi[cat][idx] = 1
        for cat in N:
            files[cat].write(",".join([str(f)] + [str(v) for v in multi[cat]]) + "\n")
    for fh in files.values():
        fh.close()
    print(vid, "frames:", len(frames))
print("done")
