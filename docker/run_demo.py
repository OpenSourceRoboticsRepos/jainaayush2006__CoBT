#!/usr/bin/env python3
"""CoBT (ICRA 2024) replication demo.

The repository releases data only (demonstration memories, segmentation
figures, generated BT figures, user-study responses) plus Memory/reader.py.
This script:
  1. runs a headless copy of Memory/reader.py on all 7 demonstration memories
     (hard-coded path replaced, plt.show() -> savefig) -> /out/reader_<task>.png
  2. checks internal consistency of each memory (segment indices, DMP weights
     per action = segments - 1, Post_conditions == Segmented_dataset)
  3. recomputes the pilot-study numbers reported in Sec. IV of the paper from
     User-study_Responses/*.xlsx and compares them with the paper.
Prints "[demo] RESULT: PASS|FAIL".
"""
import glob, os, pickle, re, subprocess, sys
import numpy as np
import pandas as pd

REPO = os.environ.get("COBT_REPO", "/work/CoBT")
OUT = os.environ.get("OUT", "/out")
os.makedirs(OUT, exist_ok=True)
ok = True

def check(name, cond, info=""):
    global ok
    ok &= bool(cond)
    print(f"[demo] {'OK  ' if cond else 'FAIL'} {name} {info}")

# 1. reader.py on every memory -------------------------------------------
src = open(os.path.join(REPO, "Memory/reader.py")).read()
mems = sorted(glob.glob(os.path.join(REPO, "Memory/Memory_*.pkl")))
check("7 demonstration memories present", len(mems) == 7, f"({len(mems)})")
for m in mems:
    task = os.path.basename(m)[7:-4]
    png = os.path.join(OUT, f"reader_{task}.png")
    code = re.sub(r'memory_path = ".*"', f'memory_path = "{m}"', src)
    code = code.replace("plt.show()", f'plt.savefig("{png}", dpi=80)')
    tmp = f"/tmp/reader_{task}.py"
    open(tmp, "w").write(code)
    r = subprocess.run([sys.executable, tmp], capture_output=True, text=True)
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:]
    check(f"reader.py {task}", r.returncode == 0 and os.path.getsize(png) > 0,
          f"segments={last}")

# 2. memory consistency --------------------------------------------------
print("[demo] task       N_samples segments actions W1 shape  relobj gripper-states")
for m in mems:
    task = os.path.basename(m)[7:-4]
    d = pickle.load(open(m, "rb"))
    seg = np.asarray(d["Segmented_dataset"])
    idx = seg[:, 0].astype(int)
    post = np.asarray(d["Post_conditions"])
    W1, W2 = d["Weights_1"], d["Weights_2"]
    print(f"[demo] {task:10s} {d['Dataset'].shape[0]:9d} {len(idx):8d} {W1.shape[0]:7d} "
          f"{str(W1.shape):10s} {len(d['Relative_Object']):6d} "
          f"{sorted(set(np.round(seg[:,1],3)))}")
    good = (np.all(np.diff(idx) > 0) and idx[-1] < d["Dataset"].shape[0]
            and W1.shape == W2.shape and W1.shape[0] == len(idx) - 1
            and np.allclose(post[:, -1], idx)
            and np.allclose(post[:, [0, 4, 2]], seg[:, 1:4]))
    check(f"memory {task} consistent", good)

# 3. pilot study (paper Sec. IV-C) ---------------------------------------
tlx = pd.read_excel(os.path.join(REPO, "User-study_Responses/NASA-TLX.xlsx"))
sus = pd.read_excel(os.path.join(REPO, "User-study_Responses/SUS.xlsx"), header=None)
sus = sus.iloc[2:12, :11].astype(float)  # 10 participants, ID + 10 items
sus.columns = ["ID"] + [f"Q{i}" for i in range(1, 11)]
check("10 participants", len(tlx) == 10 and len(sus) == 10)
paper = {
    "NASA-TLX mental demand (1-7)": (tlx["Mental Demand"].mean(), 2.1),
    "NASA-TLX effort (1-7)": (tlx["Effort"].mean(), 2.7),
    "NASA-TLX physical demand (1-7)": (tlx["Physical Demand"].mean(), 3.10),
    "SUS 'easy to use' Q3 (x/5*100)": (sus["Q3"].mean() / 5 * 100, 92),
    "SUS 'need to learn a lot' Q9 (x/5*100)": (sus["Q9"].mean() / 5 * 100, 28),
}
for k, (got, exp) in paper.items():
    check(k, abs(got - exp) < 0.051 * max(1, exp / 10), f"computed={got:.2f} paper={exp}")
print("[demo] other TLX means:", tlx.iloc[:, 1:6].mean().round(2).to_dict())
print("[demo] SUS item means:", sus.iloc[:, 1:].mean().round(2).to_dict())

print(f"[demo] RESULT: {'PASS' if ok else 'FAIL'}")
sys.exit(0 if ok else 1)
