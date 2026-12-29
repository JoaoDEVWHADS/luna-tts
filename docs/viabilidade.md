# Viabilidade

## HTS clássico
- Treino é patch sobre o HTK; aplicada a correção, vale a licença do HTK,
  que proíbe redistribuição e uso comercial.
- Sem analisador de texto (frontend) para pt-BR; seria preciso construir
  grafema-fonema, normalização e prosódia do zero.
- Conclusão: inviável para um repositório público distribuível nesta escala.

## Alternativas avaliadas
- eSpeak-NG: latência quase zero, minúsculo, mas voz formante robótica e
  não carrega o timbre da voz base aprovada.
- RHVoice: HMM leve e rápido, existe voz pt-BR, mas treinar voz nova exige
  ferramentas e alinhamento próprios, sem caminho simples de dataset sintético.
- Piper/VITS: neural leve, ONNX, offline, mesmo modelo em desktop e
  Android (sherpa-onnx). Treino/fine-tune a partir de dataset sintético é
  caminho documentado. Exige GPU para treinar.
- Flite: leve, sem caminho prático para voz pt-BR nova com esse timbre.

## Decisão
Piper/VITS em qualidade baixa (`low`/`x_low`) por latência e tamanho,
aceitando alguma perda de qualidade em troca de resposta imediata.
