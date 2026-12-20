# Cách dùng: make setup · make test · make app · make features · make calibrate · make evaluate
PY ?= python3
SPLIT ?= data/interim/tach_tap.csv
LABELS ?= data/interim/nhan_tin.csv
FEATS ?= data/processed/dac_trung.npz
OUTDIR ?= data/processed/ds200_2r
CORES ?= 4

setup:
	$(PY) -m pip install -r requirements.txt && $(PY) -m pip install -e .

test:
	$(PY) -m pytest -q

app:
	cd app && streamlit run app.py

features:            ## Word2Vec + Hashing cho toàn bộ tập học (không dùng nhãn)
	$(PY) -m career_map.skills.features --tach $(SPLIT) --ra $(FEATS) --cores $(CORES)

calibrate:           ## 7 cấu hình: chọn và khóa ngưỡng trên 140 tin, chưa mở kiểm thử
	$(PY) experiments/ds200_2r/run_experiment.py --tach $(SPLIT) --nhan $(LABELS) --dac_trung $(FEATS) --ra $(OUTDIR)

evaluate:            ## Mở 280 tin kiểm thử một lần, dùng ngưỡng đã khóa
	$(PY) experiments/ds200_2r/run_experiment.py --tach $(SPLIT) --nhan $(LABELS) --dac_trung $(FEATS) --ra $(OUTDIR) --mo_kiem_thu

.PHONY: setup test app features calibrate evaluate
