import glob
import json
import os
import sys
import unittest

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(RAIZ, "hts"))
from frontend import (analisar, analisar_rotulo, cardinal,  # noqa: E402
                      pronunciar_palavra, rotulos_texto)


def fonemas(texto):
    return [r.fonema for r in rotulos_texto(texto)]


class TestFrontend(unittest.TestCase):
    def test_r_paulista_coda(self):
        self.assertIn("R", fonemas("A porta ficou aberta."))
        self.assertIn("R", fonemas("carta, verde, corpo, barco"))
        # R inicial e rr são x; r intervocálico é tepe.
        self.assertIn("x", fonemas("O rato roeu a roupa."))
        self.assertIn("x", fonemas("carro"))
        self.assertIn("ɾ", fonemas("para você"))

    def test_ingles_como_ingles(self):
        seq = fonemas("O Muse abriu o GitHub.")
        self.assertEqual(seq[seq.index("m"):seq.index("m") + 4],
                         ["m", "j", "u", "z"])
        self.assertIn("ɪ", seq)
        self.assertIn("ʌ", seq)
        self.assertIn("download", "download")  # sanidade do dicionário
        self.assertIn("a", fonemas("download"))
        self.assertIn("ʊ", fonemas("download"))

    def test_acentuacao_e_silabas(self):
        self.assertEqual(pronunciar_palavra("porta").tonica, 0)
        self.assertEqual(pronunciar_palavra("janela").tonica, 1)
        self.assertEqual(pronunciar_palavra("computador").tonica, 3)
        self.assertEqual(pronunciar_palavra("árvore").tonica, 0)
        self.assertEqual(pronunciar_palavra("de").tonica, -1)
        self.assertGreaterEqual(len(pronunciar_palavra("acessibilidade").silabas), 5)

    def test_reducao_e_palatalizacao(self):
        self.assertEqual(fonemas("de")[1:-1], ["dʒ", "i"])
        self.assertEqual(fonemas("gente")[1:-1], ["ʒ", "ẽ", "tʃ", "i"])
        self.assertEqual(fonemas("casa")[1:-1], ["k", "a", "z", "ɐ"])
        self.assertEqual(fonemas("janela")[1:-1],
                         ["ʒ", "a", "n", "ɛ", "l", "ɐ"])

    def test_nasal_e_ditongo(self):
        self.assertIn("ɐ̃", fonemas("coração"))
        self.assertIn("w̃", fonemas("coração"))
        self.assertIn("ẽ", fonemas("tempo"))
        self.assertIn("j̃", fonemas("bem"))

    def test_pausas_e_tipo_frase(self):
        rotulos = rotulos_texto("Você vem, ou fica?")
        self.assertEqual(rotulos[0].fonema, "sil")
        self.assertEqual(rotulos[-1].fonema, "sil")
        self.assertIn("pau", [r.fonema for r in rotulos])
        campos = analisar_rotulo(rotulos[1].contexto)
        self.assertEqual(campos["c"][0], 1)  # interrogativa

    def test_numeros(self):
        self.assertEqual(cardinal(0), "zero")
        self.assertEqual(cardinal(21), "vinte e um")
        self.assertEqual(cardinal(100), "cem")
        self.assertEqual(cardinal(1250), "mil duzentos e cinquenta")
        self.assertIn("p", fonemas("15%"))
        self.assertTrue(fonemas("São 8:30."))

    def test_soletrado_e_sigla(self):
        seq = fonemas("Soletrando: J, O, Ã, O.")
        self.assertIn("ʒ", seq)
        self.assertIn("ɐ̃", seq)
        self.assertIn("ɛ", fonemas("O NVDA anuncia."))

    def test_rotulo_parseavel(self):
        for r in rotulos_texto("A porta do carro ficou aberta a noite inteira."):
            campos = analisar_rotulo(r.contexto)
            self.assertEqual(campos["p0"], r.fonema)
            self.assertEqual(len(campos["a"]), 7)
            self.assertEqual(len(campos["b"]), 7)
            self.assertEqual(len(campos["c"]), 5)

    def test_dataset_rotulos(self):
        # labels/ é gerado localmente do dataset privado e fica fora do Git.
        if not os.path.exists(os.path.join(RAIZ, "labels", "cobertura.json")):
            self.skipTest("labels locais ausentes (dataset privado fora do repo)")
        arquivos = sorted(glob.glob(os.path.join(RAIZ, "labels", "full", "*.lab")))
        self.assertEqual(len(arquivos), 897)
        with open(os.path.join(RAIZ, "labels", "cobertura.json"),
                  encoding="utf-8") as f:
            cobertura = json.load(f)
        self.assertEqual(cobertura["frases"], 897)
        self.assertGreater(cobertura["rotulos"], 50000)
        self.assertGreater(cobertura["fonemas"]["R"], 500)
        for caminho in arquivos[::149]:
            with open(caminho, encoding="utf-8") as f:
                linhas = [l.strip() for l in f if l.strip()]
            self.assertIn("-sil+", linhas[0])
            self.assertIn("-sil+", linhas[-1])
            for linha in linhas:
                analisar_rotulo(linha)

    def test_analisar_vazio(self):
        self.assertEqual(analisar(""), [])
        self.assertEqual(rotulos_texto(""), [])


if __name__ == "__main__":
    unittest.main()
