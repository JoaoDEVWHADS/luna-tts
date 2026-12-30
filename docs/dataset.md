# Dataset da Luna

Expandido em 2026-12-29 a pedido do João: pelo menos 1 hora de áudio.

## Números medidos (ffprobe, arquivo a arquivo)

- Frases: **897** (eram 141; 756 novas)
- Áudio gerado: **897 WAV**, 22050 Hz, mono, 205 MB locais
- Duração total: **4.823,8 segundos = 80,40 minutos**
- Duração média por frase: 5,38 s (mínima 2,60 s, máxima 11,28 s)
- Metadados: `dataset/metadata.csv` no formato `id|texto|texto`
  (897 linhas, ids `0001` a `0897`, casando com `dataset/wavs/`)
- Voz: a mesma da amostra 4 aprovada pelo João (feminina jovem,
  simpática, pt-BR), via `scripts/gerar_dataset.py`

O áudio **não é versionado** (`.gitignore`), por incerteza de licença
da voz gerada. Versionados: `dataset/frases.txt`,
`scripts/gerar_frases.py` (gera as frases novas) e
`scripts/gerar_dataset.py` (gera os WAVs e o `metadata.csv`).

## Cobertura das frases

- Cotidiano natural (sujeito, ação e lugar variados)
- R de coda paulista: porta, carta, verde, amor, professor, interior,
  verbos em -ar/-er/-ir e repetições para marcar o R arrastado
- Vogais nasais e dígrafos: coração, manhã, caminho, banho, olho,
  queijo, guerra, exemplo, xícara, chave, janela
- Encontros consonantais: prato, blusa, trem, planta, brisa, quatro
- Números por extenso, datas com todos os meses, horas, preços,
  porcentagens
- Pontuação e entonação: perguntas, exclamações, listas com vírgulas
- Maiúsculas e soletração letra por letra
- Termos de leitor de tela: botão, caixa de seleção, campo de edição,
  pasta documentos, menu, janela de diálogo, barra de progresso
- Inglês pronunciado como inglês, via dicionário de
  `scripts/preprocessar.py`: Muse, GitHub, Windows, Android, NVDA,
  download, online, login, software, notebook, streaming, podcast etc.
- Narrativas curtas e médias

## Limites honestos

- Sotaque paulista: as frases de R estão no dataset, mas a voz base
  aprovada é neutra. O sotaque de verdade depende de dataset com esse
  sotaque ou de ajuste fino posterior, validado pelo ouvido do João.
- Parte das frases de cotidiano é combinatória (mesma estrutura,
  sujeitos e ações variados): boa para cobertura fonética, menos
  variada em prosódia que fala espontânea.

## Próximo passo de treino

Com 80 minutos, o dataset passa do mínimo pedido. Para a rota
Piper/VITS de qualidade: treino/fine-tune em GPU NVIDIA (Colab ou
máquina com GPU), exportar ONNX `low`/`x_low`, embutir no addon NVDA
e no APK Android e medir a latência final no NVDA do João. O pipeline
está em `scripts/treinar_piper.sh`.
