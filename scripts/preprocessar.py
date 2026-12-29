#!/usr/bin/env python3
"""Pre-processamento: ingles pronunciado em ingles + quebra em trechos curtos.
A respelling abaixo guia o frontend pt-BR do Piper/eSpeak-NG para a
pronuncia inglesa. Muse -> miuz (ingles), nao 'muse' em portugues."""
import re
INGLES = {
 "Muse":"miúz","GitHub":"guithub","Windows":"uíndous","Android":"ándroid",
 "NVDA":"ene vê dê á","Python":"páithon","download":"dáunloud",
 "upload":"áploud","online":"onláin","offline":"ofláin","login":"lóguin",
 "logout":"logáut","software":"sóftuer","hardware":"hárdúer",
 "notebook":"nôutibuk","smartphone":"ismártifone","headset":"rédset",
 "streaming":"istrímin","podcast":"pódicast","browser":"bráuser",
 "email":"imeil","site":"sáiti","check-in":"tchék in",
 "delivery":"delíveri","shopping":"chópin","loading":"lôudin",
 "JavaScript":"djáva iscrípt","Kotlin":"cótlin","Wi-Fi":"uái fái",
 "USB":"u ésse bê","Zoom":"zum","Pix":"pícs",
}
def preparar(texto):
    for en, pron in sorted(INGLES.items(), key=lambda x:-len(x[0])):
        texto = re.sub(r"\b"+re.escape(en)+r"\b", pron, texto, flags=re.I)
    return texto
def trechos(texto, max_chars=90):
    """Quebra em clausulas curtas: primeiro trecho sai ja (latencia)."""
    partes = re.split(r"(?<=[.!?;:])\s+|(?<=,)\s+", preparar(texto))
    out, atual = [], ""
    for p in partes:
        if len(atual)+len(p) > max_chars and atual:
            out.append(atual); atual = p
        else:
            atual = (atual+" "+p).strip()
    if atual: out.append(atual)
    return out
if __name__ == "__main__":
    import sys; print(trechos(" ".join(sys.argv[1:]) or "Abri o Muse e o GitHub no Windows."))
