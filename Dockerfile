# CoBT (ICRA 2024) - data-only release: demonstration memories + reader.py + user study.
# The CoBT method code (segmentation, DMP learning, BT generation) is NOT released;
# this image runs the released reader on all 7 demonstrations and recomputes the
# pilot-study numbers of the paper.
#
#   docker build --progress=plain -t osrr/jainaayush2006__cobt:demo .
#   docker run --rm --name osrr_cobt -e NVIDIA_VISIBLE_DEVICES=void \
#       -v $PWD/out:/out osrr/jainaayush2006__cobt:demo
#
# Output: /out/reader_<task>.png (EE trajectory + segment points), console
# checks, final line "[demo] RESULT: PASS|FAIL". CPU only.
FROM python:3.8-slim
ENV MPLBACKEND=Agg PYTHONUNBUFFERED=1
# reader.py uses fig.gca(projection='3d'), removed in matplotlib 3.6 -> pin 3.5
RUN pip install --no-cache-dir "numpy==1.24.4" "pandas==2.0.3" "matplotlib==3.5.3" \
      "ruptures==1.1.9" "openpyxl==3.1.5"
WORKDIR /work/CoBT
COPY Memory /work/CoBT/Memory
COPY User-study_Responses /work/CoBT/User-study_Responses
COPY docker /work/CoBT/docker
CMD ["python3", "/work/CoBT/docker/run_demo.py"]
