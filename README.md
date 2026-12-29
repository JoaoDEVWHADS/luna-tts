# Luna para NVDA e Android

Voz feminina jovem em português brasileiro, com meta de sotaque paulista
(R de coda arrastado), português correto e palavras em inglês pronunciadas
em inglês. Dois destinos a partir do mesmo modelo: complemento para o NVDA
e serviço de texto para fala (TTS) para Android.

## Estado atual (honesto)

- Dataset de frases e pipeline de treino: prontos neste repositório.
- Modelo de voz treinado: **ainda não**. O treino exige GPU; esta máquina
  de desenvolvimento não tem GPU. Nenhum arquivo aqui finge ser o modelo final.
- Complemento NVDA e aplicativo Android: estrutura funcional que carrega o
  modelo Piper (`.onnx` + `.onnx.json`) quando ele existir, com
  pré-processamento de palavras em inglês e síntese por trechos curtos.
- Sotaque paulista: **não alcançado ainda**. A voz base aprovada é neutra;
  o sotaque depende de dataset com esse sotaque ou de ajuste fino posterior.
  Não prometemos sotaque que o áudio não tem.

## Por que não HTS clássico

O HTS clássico é um patch sobre o HTK, cuja licença proíbe redistribuição,
e não inclui analisador de texto para português brasileiro. Treinar e
distribuir uma voz HTS pt-BR pública esbarra em licença e em frontend.
Detalhes em `docs/viabilidade.md`.

## Rota escolhida: Piper/VITS leve

- Modelo pequeno (qualidade `low`/`x_low`, 16 kHz), offline, ONNX.
- Mesmo modelo no NVDA (executável Piper) e no Android (sherpa-onnx).
- Latência manda: síntese por trechos curtos (frase/cláusula), motor
  pré-aquecido, cache de frases repetidas. Meta: primeira sílaba sem
  atraso perceptível, no nível de eSpeak/OneCore/Vocalizer, não de
  Eloquence. Medições em `docs/latencia.md`.

## Estrutura

- `dataset/frases.txt` — frases de treino (fonemas, números, pontuação,
  maiúsculas, inglês).
- `scripts/` — geração do dataset, pré-processamento, treino e empacotamento.
- `nvda-addon/` — complemento do NVDA.
- `android/` — aplicativo Android com `TextToSpeechService`.
- `.github/workflows/` — compilação do complemento e do APK no GitHub Actions.

## Licença

Código sob GPL-3.0. O áudio gerado para treino não é versionado neste
repositório; gere o seu com `scripts/gerar_dataset.py`.
