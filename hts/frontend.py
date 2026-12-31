#!/usr/bin/env python3
"""Frontend pt-BR da Luna para a reconstrução do HTS clássico.

Converte texto em fonemas estruturados (sílaba, acento, palavra e frase)
e em rótulos de contexto completo no espírito do HTS: quinphone mais
contextos de sílaba, palavra e frase. Sem HTK e sem rede neural.

Convenções importantes:
- R de coda é o fonema ``R`` (arrastado paulista), distinto do ``x``
  inicial/de ``rr`` e do tepe ``ɾ`` intervocálico.
- Palavras inglesas conhecidas têm pronúncia inglesa própria, com
  fonemas distintos quando o português não tem o som (ɪ, ʊ, æ, ʌ, ə, ɹ).
- ``sil`` marca silêncio de início/fim de frase; ``pau`` marca pausa
  interna (vírgula, ponto e vírgula, dois-pontos).
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

VOGAIS = set("aeiouɛɔɐɪʊæʌə")
VOGAIS_NASAIS = {"ã", "õ", "ẽ", "ĩ", "ũ", "ɐ̃", "õ"}
GLIDES = {"j", "w", "j̃", "w̃"}
PAUSAS = {"sil", "pau"}

# Palavras gramaticais normalmente átonas.
ATONAS = {
    "a", "o", "as", "os", "um", "uns", "de", "do", "da", "dos", "das",
    "em", "no", "na", "nos", "nas", "por", "pelo", "pela", "pelos",
    "pelas", "que", "se", "me", "te", "lhe", "lhes", "e", "ou", "com",
    "sem", "sob", "ao", "à", "aos", "às", "num", "numa", "dum", "duma",
    "para", "pra", "pro", "pras", "pros",
}

# Pronúncias inglesas: (sílabas, índice da sílaba tônica).
INGLES = {
    "muse": ([["m", "j", "u", "z"]], 0),
    "github": ([["g", "ɪ", "t"], ["h", "ʌ", "b"]], 0),
    "windows": ([["w", "ɪ", "n"], ["d", "o", "ʊ", "z"]], 0),
    "android": ([["æ", "n"], ["d", "ɹ", "ɔ", "ɪ", "d"]], 0),
    "nvda": ([["ɛ", "n"], ["v", "e"], ["d", "e"], ["a"]], 3),
    "python": ([["p", "a", "ɪ"], ["θ", "ə", "n"]], 0),
    "download": ([["d", "a", "ʊ", "n"], ["l", "o", "ʊ", "d"]], 0),
    "upload": ([["ʌ", "p"], ["l", "o", "ʊ", "d"]], 0),
    "online": ([["ɔ", "n"], ["l", "a", "ɪ", "n"]], 1),
    "offline": ([["ɔ", "f"], ["l", "a", "ɪ", "n"]], 1),
    "login": ([["l", "ɔ", "g"], ["ɪ", "n"]], 0),
    "logout": ([["l", "ɔ", "g"], ["a", "ʊ", "t"]], 0),
    "software": ([["s", "ɔ", "f", "t"], ["w", "ɛ", "ɹ"]], 0),
    "hardware": ([["h", "a", "ɹ", "d"], ["w", "ɛ", "ɹ"]], 0),
    "notebook": ([["n", "o", "ʊ", "t"], ["b", "ʊ", "k"]], 0),
    "smartphone": ([["s", "m", "a", "ɹ", "t"], ["f", "o", "ʊ", "n"]], 0),
    "headset": ([["h", "ɛ", "d"], ["s", "ɛ", "t"]], 0),
    "streaming": ([["s", "t", "ɹ", "i"], ["m", "ɪ", "ŋ"]], 0),
    "podcast": ([["p", "ɔ", "d"], ["k", "æ", "s", "t"]], 0),
    "browser": ([["b", "ɹ", "a", "ʊ"], ["z", "ə", "ɹ"]], 0),
    "email": ([["i"], ["m", "e", "ɪ", "l"]], 0),
    "e-mail": ([["i"], ["m", "e", "ɪ", "l"]], 0),
    "site": ([["s", "a", "ɪ", "t"]], 0),
    "delivery": ([["d", "ɪ"], ["l", "ɪ"], ["v", "ə"], ["ɹ", "i"]], 0),
    "shopping": ([["ʃ", "ɔ"], ["p", "ɪ", "ŋ"]], 0),
    "loading": ([["l", "o", "ʊ"], ["d", "ɪ", "ŋ"]], 0),
    "javascript": ([["dʒ", "a", "v", "ə"], ["s", "k", "ɹ", "ɪ", "p", "t"]], 0),
    "kotlin": ([["k", "ɔ", "t"], ["l", "ɪ", "n"]], 0),
    "wi-fi": ([["w", "a", "ɪ"], ["f", "a", "ɪ"]], 0),
    "wifi": ([["w", "a", "ɪ"], ["f", "a", "ɪ"]], 0),
    "usb": ([["j", "u"], ["ɛ", "s"], ["b", "i"]], 2),
    "zoom": ([["z", "u", "m"]], 0),
    "pix": ([["p", "i", "k", "s"]], 0),
    "check-in": ([["tʃ", "ɛ", "k"], ["ɪ", "n"]], 0),
    "backup": ([["b", "æ"], ["k", "ʌ", "p"]], 0),
    "link": ([["l", "ɪ", "ŋ", "k"]], 0),
    "enter": ([["ɛ", "n"], ["t", "ə", "ɹ"]], 0),
    "escape": ([["ɪ", "s"], ["k", "e", "ɪ", "p"]], 1),
    "google": ([["g", "u"], ["g", "ə", "l"]], 0),
    "youtube": ([["j", "u"], ["t", "u", "b"]], 0),
    "whatsapp": ([["w", "ɔ", "t", "s"], ["æ", "p"]], 0),
    "instagram": ([["ɪ", "n", "s", "t", "ə"], ["g", "ɹ", "æ", "m"]], 0),
    "facebook": ([["f", "e", "ɪ", "s"], ["b", "ʊ", "k"]], 0),
    "linux": ([["l", "ɪ"], ["n", "ə", "k", "s"]], 0),
    "java": ([["dʒ", "a"], ["v", "ə"]], 0),
    "teamtalk": ([["t", "i", "m"], ["t", "ɔ", "k"]], 0),
}

# Nomes das letras para soletração.
LETRAS = {
    "a": [["a"]], "b": [["b", "e"]], "c": [["s", "e"]], "d": [["d", "e"]],
    "e": [["e"]], "f": [["ɛ", "f", "i"]], "g": [["ʒ", "e"]],
    "h": [["a", "g", "a"]], "i": [["i"]], "j": [["ʒ", "ɔ", "t", "ɐ"]],
    "k": [["k", "a"]], "l": [["ɛ", "l", "i"]], "m": [["ɛ", "m", "i"]],
    "n": [["ɛ", "n", "i"]], "o": [["o"]], "p": [["p", "e"]],
    "q": [["k", "e"]], "r": [["ɛ", "R", "i"]], "s": [["ɛ", "s", "i"]],
    "t": [["t", "e"]], "u": [["u"]], "v": [["v", "e"]],
    "w": [["d", "a", "b", "l", "j", "u"]], "x": [["ʃ", "i", "s"]],
    "y": [["i", "p", "s", "i", "l", "õ", "n"]], "z": [["z", "e"]],
    "ã": [["ɐ̃"]], "õ": [["õ"]], "ç": [["s", "e"], ["s", "e", "d", "i"], ["ʎ", "ɐ"]],
    "á": [["a"]], "é": [["ɛ"]], "í": [["i"]], "ó": [["ɔ"]], "ú": [["u"]],
    "â": [["ɐ̃"]], "ê": [["e"]], "ô": [["o"]], "à": [["a"]],
}

# Vogal tônica aberta em palavras comuns sem acento gráfico.
VOGAL_ABERTA = {
    "porta": "ɔ", "corpo": "ɔ", "certo": "ɛ", "perto": "ɛ", "forte": "ɔ",
    "norte": "ɔ", "sorte": "ɔ", "morte": "ɔ", "festa": "ɛ", "terra": "ɛ",
    "guerra": "ɛ", "pedra": "ɛ", "janela": "ɛ", "escola": "ɔ", "bola": "ɔ",
    "hora": "ɔ", "agora": "ɔ", "embora": "ɔ", "fora": "ɔ", "logo": "ɔ",
    "novo": "ɔ", "homem": "ɔ", "ontem": "ɔ", "sete": "ɛ", "dez": "ɛ",
    "vez": "e", "mes": "e", "mês": "e", "povo": "o", "ovo": "o",
    "olho": "o", "sonho": "o", "nome": "o", "casa": "a", "mesa": "e",
    "peso": "e", "medo": "e", "cedo": "e", "dedo": "e", "rede": "e",
    "sede": "e", "parede": "e", "verde": "e", "tarde": "a", "parte": "a",
    "arte": "a", "carta": "a", "barco": "a", "parque": "a", "quarto": "a",
    "campo": "ɐ̃", "tempo": "ẽ", "sempre": "ẽ", "exemplo": "ẽ",
}

UNIDADES = ["zero", "um", "dois", "três", "quatro", "cinco", "seis",
            "sete", "oito", "nove", "dez", "onze", "doze", "treze",
            "quatorze", "quinze", "dezesseis", "dezessete", "dezoito",
            "dezenove"]
DEZENAS = ["", "", "vinte", "trinta", "quarenta", "cinquenta",
           "sessenta", "setenta", "oitenta", "noventa"]
CENTENAS = ["", "cento", "duzentos", "trezentos", "quatrocentos",
            "quinhentos", "seiscentos", "setecentos", "oitocentos",
            "novecentos"]


def cardinal(n: int) -> str:
    if n < 0:
        return "menos " + cardinal(-n)
    if n < 20:
        return UNIDADES[n]
    if n < 100:
        d, u = divmod(n, 10)
        return DEZENAS[d] + (f" e {UNIDADES[u]}" if u else "")
    if n == 100:
        return "cem"
    if n < 1000:
        c, r = divmod(n, 100)
        return CENTENAS[c] + (f" e {cardinal(r)}" if r else "")
    if n < 1_000_000:
        m, r = divmod(n, 1000)
        cabeca = "mil" if m == 1 else f"{cardinal(m)} mil"
        if not r:
            return cabeca
        lig = " e " if r < 100 or r % 100 == 0 else " "
        return cabeca + lig + cardinal(r)
    if n < 1_000_000_000:
        m, r = divmod(n, 1_000_000)
        cabeca = "um milhão" if m == 1 else f"{cardinal(m)} milhões"
        return cabeca + (f" e {cardinal(r)}" if r else "")
    return " ".join(UNIDADES[int(d)] for d in str(n))


@dataclass
class Fonema:
    p: str
    nucleo: bool = False
    acento_grafico: bool = False


@dataclass
class Palavra:
    texto: str
    silabas: list[list[str]]
    tonica: int  # índice da sílaba tônica, -1 se átona

    @property
    def fonemas(self) -> list[str]:
        return [p for s in self.silabas for p in s]


@dataclass
class Item:
    """Palavra ou pausa dentro da frase."""
    palavra: Palavra | None = None
    pausa: str | None = None  # 'pau' interno; sil é acrescentado nas bordas


@dataclass
class Frase:
    itens: list[Item]
    tipo: int = 0  # 0 declarativa, 1 interrogativa, 2 exclamativa


def _eh_vogal_grafica(c: str) -> bool:
    return c in "aeiouáéíóúâêôãõàèäëïöü"


def _fonemizar(w: str) -> list[Fonema]:
    """Grafema -> fonema (antes de silabificação e redução átona)."""
    out: list[Fonema] = []
    i = 0
    n = len(w)

    def prox(k: int = 1) -> str:
        return w[i + k] if i + k < n else ""

    while i < n:
        c = w[i]
        dois = w[i:i + 2]
        if dois == "ch":
            out.append(Fonema("ʃ")); i += 2; continue
        if dois == "lh":
            out.append(Fonema("ʎ")); i += 2; continue
        if dois == "nh":
            out.append(Fonema("ɲ")); i += 2; continue
        if dois == "rr":
            out.append(Fonema("x")); i += 2; continue
        if dois == "ss":
            out.append(Fonema("s")); i += 2; continue
        if dois in ("sc", "sç") and prox(2) in "eiéí":
            out.append(Fonema("s")); i += 2; continue
        if dois in ("ão", "ãe", "õe"):
            base = "ɐ̃" if dois != "õe" else "õ"
            glide = "w̃" if dois == "ão" else "j̃"
            out.append(Fonema(base, nucleo=True))
            out.append(Fonema(glide)); i += 2; continue
        if c in "qg" and prox() == "u":
            suave = prox(2) in "eiéí"
            out.append(Fonema("k" if c == "q" else "g"))
            if not suave and prox(2) and _eh_vogal_grafica(prox(2)):
                out.append(Fonema("w"))
            i += 2; continue
        if c == "ç":
            out.append(Fonema("s"))
        elif c == "c":
            out.append(Fonema("s" if prox() in "eiéí" else "k"))
        elif c == "g":
            out.append(Fonema("ʒ" if prox() in "eiéí" else "g"))
        elif c == "j":
            out.append(Fonema("ʒ"))
        elif c == "x":
            ant = w[i - 1] if i else ""
            if i == 0:
                out.append(Fonema("ʃ"))
            elif ant == "e" and _eh_vogal_grafica(prox()):
                out.append(Fonema("z"))  # exame, exemplo, exercício
            elif prox() and not _eh_vogal_grafica(prox()):
                out.append(Fonema("s"))  # texto, próximo
            elif w in ("táxi", "taxi", "fixo", "sexo", "tóxico"):
                out += [Fonema("k"), Fonema("s")]
            else:
                out.append(Fonema("ʃ"))
        elif c == "r":
            if i == 0:
                out.append(Fonema("x"))
            elif not prox() or not _eh_vogal_grafica(prox()):
                out.append(Fonema("R"))  # coda paulista
            else:
                out.append(Fonema("ɾ"))
        elif c == "s":
            ant_v = i > 0 and _eh_vogal_grafica(w[i - 1])
            out.append(Fonema("z" if ant_v and _eh_vogal_grafica(prox()) else "s"))
        elif c == "z":
            out.append(Fonema("z" if prox() else "s"))
        elif c == "l":
            out.append(Fonema("w" if not prox() or not _eh_vogal_grafica(prox()) else "l"))
        elif c in "mn":
            if prox() and _eh_vogal_grafica(prox()):
                out.append(Fonema(c))
            else:
                # Coda nasal: nasaliza a vogal anterior.
                if out and out[-1].nucleo and "̃" not in out[-1].p:
                    mapa = {"a": "ɐ̃", "e": "ẽ", "i": "ĩ", "o": "õ", "u": "ũ",
                            "ɛ": "ẽ", "ɔ": "õ", "ɐ": "ɐ̃"}
                    out[-1].p = mapa.get(out[-1].p, out[-1].p + "̃")
                if i == n - 1 and c == "m" and out:
                    # bem -> bẽj, falam -> falɐ̃w̃, bom -> bõw
                    glide = "j̃" if out[-1].p in ("ẽ", "ĩ") else "w̃"
                    out.append(Fonema(glide))
        elif c == "h":
            pass
        elif c == "y":
            out.append(Fonema("i", nucleo=True))
        elif c == "w":
            out.append(Fonema("w"))
        elif c == "k":
            out.append(Fonema("k"))
        elif _eh_vogal_grafica(c):
            mapa = {"á": "a", "à": "a", "é": "ɛ", "ê": "e", "í": "i",
                    "ó": "ɔ", "ô": "o", "ú": "u", "ã": "ɐ̃", "õ": "õ", "â": "ɐ",
                    "è": "ɛ", "ä": "a", "ë": "e", "ï": "i", "ö": "o", "ü": "u"}
            p = mapa.get(c, c)
            # Ditongo decrescente: vogal + i/u átono na mesma sílaba.
            if (c in "aeo" and prox() in "iu" and not prox(2) in "áéíóú"
                    and not (prox() == "i" and prox(2) and _eh_vogal_grafica(prox(2)))):
                out.append(Fonema(p, nucleo=True))
                out.append(Fonema("j" if prox() == "i" else "w"))
                i += 2; continue
            out.append(Fonema(p, nucleo=True,
                              acento_grafico=c in "áéíóúâêô"))
        else:
            out.append(Fonema(c))
        i += 1
    return out


_ONSET_DUPLO = {(a, b) for a in "pbtdkgfv" for b in ("ɾ", "l")}


def _silabificar(fonemas: list[Fonema]) -> list[list[Fonema]]:
    nucleos = [k for k, f in enumerate(fonemas) if f.nucleo]
    if not nucleos:
        return [fonemas] if fonemas else []
    cortes = [0]
    for a, b in zip(nucleos, nucleos[1:]):
        entre = list(range(a + 1, b))
        if not entre:
            cortes.append(b)
            continue
        # Glides de ditongo ficam com a sílaba anterior; glide antes da
        # vogal seguinte (água) abre a sílaba seguinte com a consoante.
        onset = 1
        if len(entre) >= 2:
            p1, p2 = fonemas[entre[-2]].p, fonemas[entre[-1]].p
            if (p1, p2) in _ONSET_DUPLO or p2 == "w" and p1 not in GLIDES:
                onset = 2
        if fonemas[entre[-1]].p in GLIDES and len(entre) == 1:
            onset = 0  # ditongo da sílaba anterior
        cortes.append(b - onset)
    cortes.append(len(fonemas))
    return [fonemas[cortes[k]:cortes[k + 1]] for k in range(len(cortes) - 1)
            if cortes[k + 1] > cortes[k]]


def _indice_tonica(w: str, silabas: list[list[Fonema]]) -> int:
    if w in ATONAS:
        return -1
    for k, s in enumerate(silabas):
        if any(f.acento_grafico for f in s):
            return k
    if len(silabas) == 1:
        return 0
    if re.search(r"(a|e|o|as|es|os|am|em|ens)$", w):
        return len(silabas) - 2
    return len(silabas) - 1


def pronunciar_palavra(w_original: str) -> Palavra:
    w = w_original.lower()
    if w in INGLES:
        silabas, tonica = INGLES[w]
        return Palavra(w_original, [list(s) for s in silabas], tonica)
    if len(w) == 1 and w in LETRAS and w_original.isupper():
        silabas = LETRAS[w]
        return Palavra(w_original, [list(s) for s in silabas], 0)
    if "-" in w:
        partes = [pronunciar_palavra(p) for p in w.split("-") if p]
        silabas = [s for p in partes for s in p.silabas]
        tonica = -1
        base = 0
        for p in partes:
            if p.tonica >= 0:
                tonica = base + p.tonica
            base += len(p.silabas)
        return Palavra(w_original, silabas, tonica)
    fonemas = _fonemizar(w)
    silabas_f = _silabificar(fonemas)
    tonica = _indice_tonica(w, silabas_f)
    # Vogal tônica aberta de palavra conhecida.
    if w in VOGAL_ABERTA and tonica >= 0:
        for f in silabas_f[tonica]:
            if f.nucleo:
                f.p = VOGAL_ABERTA[w]
                break
    # Redução de vogal átona final: e->i, o->u, a->ɐ.
    for k, s in enumerate(silabas_f):
        for f in s:
            if not f.nucleo:
                continue
            if k == len(silabas_f) - 1 and k != tonica and f.p == "a":
                f.p = "ɐ"
            if k == len(silabas_f) - 1 and k != tonica:
                if f.p == "e":
                    f.p = "i"
                elif f.p == "o":
                    f.p = "u"
    if w == "e":
        silabas_f = [[Fonema("i", nucleo=True)]]
    # Palatalização de t/d antes de i.
    planos = [f for s in silabas_f for f in s]
    for a, b in zip(planos, planos[1:]):
        if b.p in ("i", "ĩ"):
            if a.p == "t":
                a.p = "tʃ"
            elif a.p == "d":
                a.p = "dʒ"
    silabas = [[f.p for f in s] for s in silabas_f]
    return Palavra(w_original, silabas, tonica)


def _expandir_numero(tok: str) -> str:
    tok = tok.strip()
    if re.fullmatch(r"\d{1,2}:\d{2}", tok):
        h, m = tok.split(":")
        return f"{cardinal(int(h))} horas" + (
            f" e {cardinal(int(m))} minutos" if int(m) else "")
    if re.fullmatch(r"\d{1,2}/\d{1,2}/\d{2,4}", tok):
        d, m, a = tok.split("/")
        return f"{cardinal(int(d))} do {cardinal(int(m))} de {cardinal(int(a))}"
    if tok.endswith("%"):
        return _expandir_numero(tok[:-1]) + " por cento"
    if re.fullmatch(r"\d+[ºª]", tok):
        return cardinal(int(tok[:-1])) + ("o" if tok[-1] == "º" else "a")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?", tok) or re.fullmatch(r"\d+,\d+", tok):
        inteiro, _, frac = tok.partition(",")
        texto = cardinal(int(inteiro.replace(".", "")))
        if frac:
            texto += " vírgula " + " ".join(UNIDADES[int(d)] for d in frac)
        return texto
    if re.fullmatch(r"\d+\.\d+", tok):
        inteiro, frac = tok.split(".")
        return (cardinal(int(inteiro)) + " ponto " +
                " ".join(UNIDADES[int(d)] for d in frac))
    if re.fullmatch(r"\d+", tok):
        if len(tok) > 1 and tok.startswith("0"):
            return " ".join(UNIDADES[int(d)] for d in tok)
        return cardinal(int(tok))
    return tok


_TOKEN = re.compile(
    r"\d{1,2}:\d{2}|\d{1,2}/\d{1,2}/\d{2,4}|\d{1,3}(?:\.\d{3})+(?:,\d+)?%?"
    r"|\d+,\d+%?|\d+\.\d+%?|\d+[ºª%]?|[A-Za-zÀ-ÿ]+(?:[-'][A-Za-zÀ-ÿ]+)*"
    r"|[.!?…]+|[,;:()\[\]{}—–\-/\\|@#=+*<>\"'“”‘’]")


def analisar(texto: str) -> list[Frase]:
    """Texto -> frases com palavras estruturadas e pausas internas."""
    texto = unicodedata.normalize("NFC", texto)
    texto = (texto.replace("R$", " reais ").replace("$", " dólares ")
             .replace("&", " e ").replace("…", "."))
    frases: list[Frase] = []
    itens: list[Item] = []

    def fechar(tipo: int) -> None:
        nonlocal itens
        if any(it.palavra for it in itens):
            while itens and itens[-1].pausa:
                itens.pop()
            frases.append(Frase(itens, tipo))
        itens = []

    for tok in _TOKEN.findall(texto):
        if re.fullmatch(r"[.!?…]+", tok):
            fechar(1 if "?" in tok else 2 if "!" in tok else 0)
        elif tok in ",;:()[]{}—–":
            if itens and itens[-1].palavra:
                itens.append(Item(pausa="pau"))
        elif tok in "@#=+*/\\|<>\"'“”‘’-":
            nomes = {"@": "arroba", "#": "cerquilha", "=": "igual",
                     "+": "mais", "*": "asterisco", "/": "barra",
                     "\\": "barra invertida", "|": "barra vertical",
                     "<": "menor que", ">": "maior que", "-": "hífen"}
            if tok in nomes:
                for p in nomes[tok].split():
                    itens.append(Item(palavra=pronunciar_palavra(p)))
        elif re.match(r"\d", tok):
            for p in _expandir_numero(tok).split():
                itens.append(Item(palavra=pronunciar_palavra(p)))
        else:
            # Sigla soletrada: 2-5 letras maiúsculas sem vogal ou conhecida.
            if (tok.isupper() and 2 <= len(tok) <= 5
                    and tok.lower() not in INGLES
                    and not re.search(r"[AEIOUÁÉÍÓÚÂÊÔÃÕ]", tok)):
                for letra in tok:
                    itens.append(Item(palavra=pronunciar_palavra(letra)))
            else:
                itens.append(Item(palavra=pronunciar_palavra(tok)))
    fechar(0)
    return frases


@dataclass
class Rotulo:
    fonema: str
    contexto: str

    def __str__(self) -> str:
        return self.contexto


def _cap(v: int, teto: int = 99) -> int:
    return max(0, min(v, teto))


def rotulos_frase(frase: Frase) -> list[Rotulo]:
    """Rótulos full-context de uma frase, com sil nas bordas."""
    # Sequência plana com metadados por fonema.
    seq: list[dict] = [{"p": "sil", "pausa": True}]
    palavras = [it.palavra for it in frase.itens if it.palavra]
    total_palavras = len(palavras)
    indice_palavra = 0
    pausa_antes = 2
    for it in frase.itens:
        if it.pausa:
            seq.append({"p": "pau", "pausa": True})
            pausa_antes = 1
            continue
        pal = it.palavra
        assert pal is not None
        total_fon_palavra = len(pal.fonemas)
        pos_fon_palavra = 0
        for si, silaba in enumerate(pal.silabas):
            if pal.tonica < 0:
                acento = 0
            elif si == pal.tonica:
                acento = 2
            elif (len(pal.silabas) >= 4 and si == pal.tonica - 2):
                acento = 1  # acento secundário
            else:
                acento = 0
            for fi, p in enumerate(silaba):
                seq.append({
                    "p": p, "pausa": False,
                    "pos_sil": fi + 1, "pos_sil_rev": len(silaba) - fi,
                    "tam_sil": len(silaba), "acento": acento,
                    "sil_pos": si + 1, "sil_pos_rev": len(pal.silabas) - si,
                    "pal_silabas": len(pal.silabas),
                    "pal_fonemas": total_fon_palavra,
                    "tonica_pos": pal.tonica + 1,
                    "dist_tonica": (si - pal.tonica) if pal.tonica >= 0 else 0,
                    "pal_pos": indice_palavra + 1,
                    "pal_pos_rev": total_palavras - indice_palavra,
                    "palavras": total_palavras,
                    "pausa_antes": pausa_antes if pos_fon_palavra == 0 else 0,
                })
                pos_fon_palavra += 1
        indice_palavra += 1
        pausa_antes = 0
    seq.append({"p": "sil", "pausa": True})
    total = len(seq)
    rotulos: list[Rotulo] = []
    for k, m in enumerate(seq):
        def viz(d: int) -> str:
            j = k + d
            return seq[j]["p"] if 0 <= j < total else "x"
        pausa_depois = 0
        if k + 1 < total and seq[k + 1]["p"] == "pau":
            pausa_depois = 1
        elif k + 1 < total and seq[k + 1]["p"] == "sil":
            pausa_depois = 2
        if m["pausa"]:
            a = "0_0_0_0_0_0_0"
            b = "0_0_0_0_0_0_0"
        else:
            a = (f"{_cap(m['pos_sil'])}_{_cap(m['pos_sil_rev'])}_{_cap(m['tam_sil'])}"
                 f"_{m['acento']}_{_cap(m['sil_pos'])}_{_cap(m['sil_pos_rev'])}"
                 f"_{m['dist_tonica'] + 9}")
            b = (f"{_cap(m['pal_silabas'])}_{_cap(m['pal_fonemas'])}"
                 f"_{_cap(m['tonica_pos'])}_{_cap(m['pal_pos'])}"
                 f"_{_cap(m['pal_pos_rev'])}_{_cap(m['palavras'])}"
                 f"_{m['pausa_antes']}")
        c = (f"{frase.tipo}_{_cap(k + 1)}_{_cap(total - k)}"
             f"_{pausa_depois}_{_cap(total)}")
        contexto = (f"{viz(-2)}^{viz(-1)}-{m['p']}+{viz(1)}={viz(2)}"
                    f"/A:{a}/B:{b}/C:{c}")
        rotulos.append(Rotulo(m["p"], contexto))
    return rotulos


def rotulos_texto(texto: str) -> list[Rotulo]:
    rotulos: list[Rotulo] = []
    for frase in analisar(texto):
        rotulos.extend(rotulos_frase(frase))
    return rotulos


_PADRAO_ROTULO = re.compile(
    r"^(?P<p2>[^^\s]+)\^(?P<p1>[^-\s]+)-(?P<p0>[^+\s]+)\+(?P<p1d>[^=\s]+)"
    r"=(?P<p2d>[^/\s]+)/A:(?P<a>[\d_]+)/B:(?P<b>[\d_]+)/C:(?P<c>[\d_]+)$")


def analisar_rotulo(contexto: str) -> dict:
    """Quebra um rótulo full-context em campos (para treino e perguntas)."""
    m = _PADRAO_ROTULO.match(contexto)
    if not m:
        raise ValueError(f"rótulo inválido: {contexto}")
    d = m.groupdict()
    return {
        "p2": d["p2"], "p1": d["p1"], "p0": d["p0"],
        "p1d": d["p1d"], "p2d": d["p2d"],
        "a": [int(v) for v in d["a"].split("_")],
        "b": [int(v) for v in d["b"].split("_")],
        "c": [int(v) for v in d["c"].split("_")],
    }
