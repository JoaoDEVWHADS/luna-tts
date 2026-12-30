# Luna para NVDA e Android

Voz feminina jovem em português brasileiro, com meta de sotaque paulista
(R de coda arrastado), português correto e palavras em inglês pronunciadas
em inglês. Dois destinos a partir do mesmo modelo: complemento para o NVDA
e serviço de texto para fala (TTS) para Android.

## Estado atual (honesto)

- Dataset de frases e pipeline de treino: prontos neste repositório.
- Modelo de voz treinado: **sim**, HMM paramétrico próprio em CPU
  (`modelo/luna-hmm.json`), equivalente livre ao espírito do HTS.
  HTS clássico exige HTK com cadastro/licença do titular; detalhes e
  o que falta em `docs/hts.md`. Nada de HTK versionado aqui.
- Complemento NVDA e aplicativo Android: usam o mesmo modelo HMM
  embutido, com pré-processamento de palavras em inglês e síntese
  por trechos curtos.
- Sotaque paulista: **não alcançado ainda**. A voz base aprovada é neutra;
  o sotaque depende de dataset com esse sotaque ou de ajuste fino posterior.
  Não prometemos sotaque que o áudio não tem.

## Por que não HTS clássico

O HTS clássico é um patch sobre o HTK, cuja licença proíbe redistribuição,
e não inclui analisador de texto para português brasileiro. Treinar e
distribuir uma voz HTS pt-BR pública esbarra em licença e em frontend.
Detalhes em `docs/viabilidade.md`.

## Rota atual: HMM paramétrico (CPU, sem GPU)

Treino em minutos em CPU, modelo de dezenas de KB, latência de
primeira cláusula medida em dezenas de ms. Piper/VITS segue como
rota futura de qualidade, exigindo GPU.

## Rota futura: Piper/VITS leve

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
