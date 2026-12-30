# Luna e HTS: o que foi feito, honestamente

## HTS clássico: bloqueio de licença/cadastro

O HTS clássico (2.3) é um patch sobre o HTK 3.4.1. O patch é livre
(BSD modificada), mas o HTK exige cadastro no site da Universidade de
Cambridge e aceite da licença pelo titular para baixar, e a licença
proíbe redistribuição. Esse aceite não foi feito em nome do João.
Portanto **não há HTK/HTS clássico neste repositório nem no treino**.

Para usar HTS clássico de verdade, falta exatamente isto:
1. João se cadastrar em https://htk.eng.cam.ac.uk/ e aceitar a licença.
2. Baixar HTK 3.4.1 localmente (fora do repo).
3. Aplicar o patch HTS 2.3 e adaptar as receitas de treino para os
   rótulos gerados pelo frontend da Luna (`hts/motor.py`, função `g2p`).

## O que foi treinado: equivalente HMM paramétrico livre

Mesma ideia central do HTS, implementação própria sem HTK (`hts/`):
- Frontend pt-BR por regras + dicionário de inglês (Muse = "miúz").
- R de coda marcado como fonema próprio `R` (meta paulista arrastado).
- Cada fonema é um estado com média espectral mel (40 bandas),
  duração mediana e vozeamento, treinado por EM/Viterbi em CPU.
- Síntese: geração de parâmetros com suavização temporal + vocoder
  Griffin-Lim curto; trechos curtos e cache no NVDA/Android.
- Modelo final: `modelo/luna-hmm.json` (dezenas de KB), embutido no
  addon NVDA e nos assets do Android. Mesmo modelo nos dois.

Qualidade esperada: voz paramétrica tipo HTS, inteligível e rápida,
não é voz neural. Sotaque paulista: o frontend marca o R de coda e o
dataset tem frases de R, mas a voz base aprovada é neutra; o sotaque
final depende do ouvido do João e de ajuste posterior. Não prometemos
sotaque que o áudio não tem.
