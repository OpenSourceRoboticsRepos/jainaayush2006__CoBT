---
venue: ICRA
year: 2024
repo: jainaayush2006__CoBT
url: https://github.com/jainaayush2006/CoBT
commit: ea1e957
paper: "CoBT: Collaborative Programming of Behaviour Trees from One Demonstration for Robot Manipulation"
languages: Python (reader script only)
ros: none
upstream_docker: none
replication_files: CLAUDE.md, Dockerfile, docker/run_demo.py
base_image: python:3.8-slim
gpu_required: "no"
data: bundled (7 demonstration memories .pkl, 32 MB; user-study xlsx)
demo: released reader.py run headless on all 7 demonstrations (EE trajectory + segment plots), memory consistency checks, pilot-study statistics recomputed vs paper
run_command: docker build --progress=plain -t osrr/jainaayush2006__cobt:demo . && docker run --rm --name osrr_cobt -e NVIDIA_VISIBLE_DEVICES=void -v $PWD/out:/out osrr/jainaayush2006__cobt:demo
result: not_replicable
result_detail: "data-only release, CoBT method code (segmentation, DMP learning, BT generation) and UR robot setup not released; released reader.py runs on 7/7 memories, memories consistent, pilot-study numbers reproduced exactly (TLX 2.1/2.7/3.1, SUS 92/28); RESULT: PASS for the data check"
fixes: reader.py hard-coded path and plt.show() replaced in a runtime copy; matplotlib pinned 3.5.3 for fig.gca(projection='3d'); SUS item 7 column empty in xlsx (not used by paper numbers)
image_size: 501 MB
build_minutes: 1
work_minutes: 20
date: "2026-12-11"
---

## Summary
The CoBT repository contains only data and figures: one recorded kinesthetic demonstration ("memory") per task
for 7 tasks, a small `reader.py` plotting script, PNG figures of segmentation graphs, segmented state
variables and generated behaviour trees, and the pilot user-study responses. The method itself (change-point
segmentation, DMP primitive learning, behaviour-tree generation, UR robot execution) is not released, so the
paper's main results (about 93% success rate, 7.5 s programming time) cannot be reproduced: **not_replicable**.
What is released was checked in Docker: `reader.py` runs on all 7 memories, the memories are internally
consistent, and the pilot-study numbers in Sec. IV are reproduced exactly from the xlsx files.

## Repository
- Files: `Memory/*.pkl` (7, about 4-5 MB each), `Memory/reader.py`, `Segmentation_graphs/*.png`,
  `Segmented_state_Variables/*.png`, `Generated_BTs/*.png`, `User-study_Responses/*.xlsx`.
- No Dockerfile, no requirements, no package. `reader.py` imports numpy, pandas, matplotlib, ruptures; has a
  hard-coded path `/home/imr/CoBT/Memory/Memory_Cube2.pkl` and uses `fig.gca(projection='3d')` (removed in matplotlib 3.6).
- Memory dict keys: Dataset (N x 35), Segmented_dataset (B x 4), Post_conditions, Relative_Object,
  Relative_Transformation, Weights_1/Weights_2 ((B-1) x 700 DMP weights), Target/Goal object IDs.

## Steps
1. Read README, reader.py and the paper (arXiv 2404.05870v1). Confirmed no implementation of Algorithms 1-4.
2. Inspected memories on the host: 6-7 segments per task, weights rows = segments - 1.
3. Paper Sec. IV-C reports NASA-TLX mental 2.1, effort 2.7, physical 3.10, SUS "easy to use" 92 and
   "prior knowledge" 28. Mapped to xlsx columns: Q3 ("easy to understand and utilize", mean 4.6/5 = 92) and Q9
   ("need to learn a lot", 1.4/5 = 28). SUS Q7 column is empty for all participants (header row offset in the sheet).
4. Wrote `Dockerfile` (python:3.8-slim, numpy 1.24.4, pandas 2.0.3, matplotlib 3.5.3, ruptures 1.1.9, openpyxl)
   and `docker/run_demo.py` (patched reader copy per memory with savefig; consistency checks; study statistics).
5. Built (about 1 min) and ran; all checks passed first time.

## Result
```
[demo] OK   reader.py Cube segments=[ 316 1597 3192 5000 7701 8397]
...
[demo] Bottle         13477        7       6 (6, 700)        6 [0.046, 0.363]
[demo] OK   memory Bottle consistent
...
[demo] OK   NASA-TLX mental demand (1-7) computed=2.10 paper=2.1
[demo] OK   NASA-TLX effort (1-7) computed=2.70 paper=2.7
[demo] OK   NASA-TLX physical demand (1-7) computed=3.10 paper=3.1
[demo] OK   SUS 'easy to use' Q3 (x/5*100) computed=92.00 paper=92
[demo] OK   SUS 'need to learn a lot' Q9 (x/5*100) computed=28.00 paper=28
[demo] RESULT: PASS
```
`out/reader_<task>.png`: 3D EE trajectory with segment points for each of the 7 tasks.

## How to reproduce
```
git clone -b osrr-replication https://github.com/OpenSourceRoboticsRepos/jainaayush2006__CoBT.git
cd jainaayush2006__CoBT
docker build --progress=plain -t osrr/jainaayush2006__cobt:demo .
mkdir -p out && docker run --rm --name osrr_cobt -v $PWD/out:/out osrr/jainaayush2006__cobt:demo
```
(Add `-e NVIDIA_VISIBLE_DEVICES=void` on hosts whose default Docker runtime is nvidia; no GPU is needed.)

## Limitations / notes
- The core contribution (segmentation, DMP learning, BT generation and robot execution, Table III success rates and
  programming times) cannot be run: the code is not in the repository and the experiments need a UR robot with
  object tracking.
- The demo only validates the released data and the user-study statistics.
- Duster memory has 6 DMP weight rows but 5 Relative_Object/Relative_Transformation entries (not checked; data as released).
