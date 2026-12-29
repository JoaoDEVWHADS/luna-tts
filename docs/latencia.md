# Latência

Requisito do projeto: sem latência perceptível no leitor de tela.
Referências: Eloquence/IBM TTS atrasa (ruim); eSpeak integrado ao NVDA,
Windows OneCore e Vocalizer respondem na hora ou com mini latência.

Medidas adotadas:
1. Modelo `low`/`x_low` (16 kHz), dezenas de MB no máximo, pouca memória.
2. Síntese por trechos curtos: quebra em cláusula/frase e toca o primeiro
   trecho enquanto sintetiza o resto (streaming).
3. Motor pré-aquecido na inicialização do driver/serviço.
4. Cache LRU de frases curtas repetidas (rótulos de interface).
5. Sem rede, sem nuvem, sem espera de servidor.

Medição de referência feita em desenvolvimento com modelo Piper pt-BR
público equivalente está registrada no relatório de entrega; meça de novo
com o modelo final usando `tools/medir_latencia.py`.

## Medição de referência (2026-12-29, máquina de desenvolvimento, CPU limitada)
Modelo Piper pt-BR público `medium` (61 MB, maior que a meta low/x_low):
- Carga do modelo: 882 ms (uma vez, na inicialização; motor pré-aquecido).
- Primeira sílaba/trecho curto aquecido: 111–203 ms.
- Frase curta completa: 163–191 ms para 1,30 s de áudio (RTF 0,125–0,147).
- Frase média: 508 ms para 3,33 s de áudio (RTF 0,152).
Com modelo low/x_low (16 kHz, menor) e trechos curtos, a meta é ficar
abaixo disso. eSpeak continua mais rápido (formante); a Luna troca um
pouco de latência por timbre natural, mantendo resposta sem espera longa.
Processo Piper persistente (sem reiniciar a cada frase) é obrigatório no
driver do NVDA e no serviço Android.
