# CLAUDE.md

## What this is
Companion repository of "CoBT: Collaborative Programming of Behaviour Trees from One
Demonstration for Robot Manipulation" (Jain et al., ICRA 2024, arXiv 2404.05870).
It is a **data-only release**: the CoBT framework itself (velocity-based segmentation
with change-point detection, DMP primitive learning, automatic behaviour-tree generation,
execution on a UR robot) is not included.

## Contents
- `Memory/Memory_<task>.pkl` - one recorded demonstration per task (Bottle=pouring, Cube/Cube2/Cuboid=pick-and-place,
  Duster=erasing, Handle=drawer, Insert=insertion). Dict keys: `Dataset` (N x 35: time + EE pose
  [x,y,z,w,qx,qy,qz] + gripper + object poses), `Segmented_dataset` (B x 4: [index, gripper, dist-to-target,
  dist-to-goal]), `Post_conditions`, `Relative_Object`, `Relative_Transformation`, `Weights_1/2` ((B-1) x 700 DMP weights),
  `Target_Object`, `Goal_Object`, `Object_IDs`.
- `Memory/reader.py` - loads one memory and plots the EE trajectory with segment points (hard-coded path, `plt.show()`).
- `Segmentation_graphs/`, `Segmented_state_Variables/`, `Generated_BTs/` - PNG figures of the paper's results.
- `User-study_Responses/*.xlsx` - pilot-study answers (general info, NASA-TLX, SUS), 10 participants.

## Docker (replication)
```
docker build --progress=plain -t osrr/jainaayush2006__cobt:demo .
docker run --rm --name osrr_cobt -e NVIDIA_VISIBLE_DEVICES=void -v $PWD/out:/out osrr/jainaayush2006__cobt:demo
```
`docker/run_demo.py`: runs a patched copy of `reader.py` (path substituted, savefig instead of show) on all 7
memories, checks memory consistency (segment indices, weights rows = segments-1), and recomputes the pilot-study
numbers of Sec. IV (NASA-TLX mental 2.1 / effort 2.7 / physical 3.1; SUS Q3 92, Q9 28). Ends with
`[demo] RESULT: PASS|FAIL`. Base `python:3.8-slim`, matplotlib pinned to 3.5.3 (`fig.gca(projection='3d')`
removed in 3.6). CPU only.
