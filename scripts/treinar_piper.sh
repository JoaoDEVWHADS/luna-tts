#!/usr/bin/env bash
# Treino/fine-tune Piper (VITS) — EXIGE GPU NVIDIA. Sem GPU, nao rode:
# levaria dias em CPU e o resultado seria ruim. Dataset em dataset/
# (metadata.csv + wavs/), gerado por scripts/gerar_dataset.py.
set -euo pipefail
: "${CHECKPOINT:?Defina CHECKPOINT para o .ckpt pt-BR medium do Piper}"
python3 -m piper_train.preprocess \
  --language pt-br --input-dir dataset --output-dir treino \
  --dataset-format ljspeech --single-speaker --sample-rate 16000
python3 -m piper_train \
  --dataset-dir treino --accelerator gpu --devices 1 \
  --batch-size 32 --validation-split 0.02 --num-test-examples 5 \
  --max_epochs 2000 --resume_from_checkpoint "$CHECKPOINT" \
  --checkpoint-epochs 100 --precision 32
# Exporta ONNX (modelo leve, qualidade low/x_low por latencia)
python3 -m piper_train.export_onnx treino/lightning_logs/version_0/checkpoints/last.ckpt luna.onnx
echo "Modelo: luna.onnx (+ .onnx.json gerado no preprocess)"
