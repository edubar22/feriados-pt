import unittest
from datetime import date

from feriados_pt import feriados, municipio, municipios, pascoa, pontes
from feriados_pt.core import data_da_regra
from feriados_pt.ics import calendario


class TestPascoa(unittest.TestCase):
    def test_datas_conhecidas(self):
        for ano, d in [(2024, date(2024, 3, 31)), (2025, date(2025, 4, 20)),
                       (2026, date(2026, 4, 5)), (2027, date(2027, 3, 28)), (2038, date(2038, 4, 25))]:
            self.assertEqual(pascoa(ano), d)


class TestRegras(unittest.TestCase):
    def test_semana(self):
        # Maia: segunda-feira após o 2.º domingo de julho de 2026 (domingo 12) -> 13
        r = {"tipo": "semana", "mes": 7, "ordem": 2, "dia_semana": 7, "dias": 1}
        self.assertEqual(data_da_regra(r, 2026), date(2026, 7, 13))
        # Lousada: segunda após o último domingo de julho de 2026 (26) -> 27
        r = {"tipo": "semana", "mes": 7, "ordem": -1, "dia_semana": 7, "dias": 1}
        self.assertEqual(data_da_regra(r, 2026), date(2026, 7, 27))
        # Último domingo de dezembro de 2026 é dia 27
        r = {"tipo": "semana", "mes": 12, "ordem": -1, "dia_semana": 7}
        self.assertEqual(data_da_regra(r, 2026), date(2026, 12, 27))

    def test_ascensao(self):
        self.assertEqual(data_da_regra({"tipo": "pascoa", "dias": 39}, 2026), date(2026, 5, 14))


class TestDados(unittest.TestCase):
    def test_308_concelhos_unicos(self):
        ms = municipios()
        self.assertEqual(len(ms), 308)
        self.assertEqual(len({m.id for m in ms}), 308)
        self.assertEqual(len({m.codigo for m in ms}), 308)

    def test_todas_as_regras_funcionam(self):
        for m in municipios():
            for ano in range(2020, 2040):
                data_da_regra(m.feriado["regra"], ano)

    def test_porto(self):
        f = feriados("porto", 2026)
        self.assertIn(date(2026, 6, 24), [x.data for x in f])
        self.assertEqual(len([x for x in f if not x.facultativo]), 14)

    def test_feriados_municipais_verificados(self):
        for concelho, esperado in [
            ("castelo-branco", date(2025, 5, 6)),
            ("castelo-branco", date(2026, 4, 21)),
            ("santa-marta-de-penaguiao", date(2026, 7, 29)),
            ("carrazeda-de-ansiaes", date(2026, 8, 31)),
            # Em 2024, a terceira segunda-feira foi dia 15.
            ("carregal-do-sal", date(2024, 7, 22)),
            ("lajes-das-flores", date(2024, 7, 22)),
            ("felgueiras", date(2026, 6, 29)),
        ]:
            with self.subTest(concelho=concelho, ano=esperado.year):
                m = municipio(concelho)
                self.assertTrue(m.fonte.startswith("https://"))
                self.assertFalse(m.verificar)
                self.assertEqual([f.data for f in feriados(m, esperado.year)
                                  if f.ambito == "municipal"], [esperado])

    def test_povoacao_sexta_feira_apos_corpo_de_deus(self):
        for ano, esperado in [(2019, date(2019, 6, 21)),
                              (2026, date(2026, 6, 5)),
                              (2027, date(2027, 5, 28))]:
            with self.subTest(ano=ano):
                municipais = [f for f in feriados("povoacao", ano) if f.ambito == "municipal"]
                self.assertEqual([(f.data, f.nome) for f in municipais],
                                 [(esperado, "Sexta-feira após o Corpo de Deus")])

    def test_distrito_do_porto_tem_fontes(self):
        porto = [m for m in municipios() if m.distrito == "Porto"]
        self.assertEqual(len(porto), 18)
        for m in porto:
            with self.subTest(concelho=m.id):
                self.assertTrue(m.fonte.startswith("https://"))

    def test_funchal_tem_regionais(self):
        f = feriados("funchal", 2026)
        self.assertTrue(any(x.ambito == "regional" and x.data == date(2026, 7, 1) for x in f))

    def test_nomes_limpos(self):
        for m in municipios():
            self.assertNotIn("<", m.nome)
            self.assertRegex(m.id, r"^[a-z0-9-]+$")

    def test_procura_por_nome_e_codigo(self):
        self.assertEqual(municipio("Vila Real").id, "vila-real")
        self.assertEqual(municipio("ÉVORA".lower()).nome, "Évora")


class TestPontes(unittest.TestCase):
    def test_ponte_de_terca_e_quinta(self):
        # 2026: 1 de dezembro é terça -> ponte a 30 de novembro; Corpo de Deus (4 jun) é quinta -> 5 jun
        dias = [d for d, _ in pontes(feriados(None, 2026))]
        self.assertIn(date(2026, 11, 30), dias)
        self.assertIn(date(2026, 6, 5), dias)


class TestIcs(unittest.TestCase):
    def test_formato(self):
        txt = calendario("Feriados Porto", "x", feriados("porto", 2026), "porto")
        self.assertTrue(txt.startswith("BEGIN:VCALENDAR\r\n"))
        self.assertTrue(txt.endswith("END:VCALENDAR\r\n"))
        for linha in txt.split("\r\n"):
            self.assertLessEqual(len(linha.encode()), 75)
        self.assertIn("DTSTART;VALUE=DATE:20260624", txt)


if __name__ == "__main__":
    unittest.main()


class TestPaginas(unittest.TestCase):
    def test_regra_em_texto(self):
        from feriados_pt.paginas import regra_em_texto
        self.assertEqual(regra_em_texto({"tipo": "fixo", "data": "06-24"}), "todos os anos a 24 de junho")
        self.assertEqual(regra_em_texto({"tipo": "semana", "mes": 7, "ordem": 2, "dia_semana": 7, "dias": 1}),
                         "na segunda-feira a seguir ao segundo domingo de julho")

    def test_pagina_concelho(self):
        from feriados_pt.paginas import pagina_concelho
        m = municipio("porto")
        html = pagina_concelho(m, [m], date(2026, 12, 7))
        self.assertIn("<title>Feriado municipal do Porto 2026: 24 de junho · Feriados no Porto", html)
        self.assertIn('rel="canonical"', html)


class TestBuild(unittest.TestCase):
    def test_build_completo(self):
        import tempfile
        from pathlib import Path
        from feriados_pt.build import build
        with tempfile.TemporaryDirectory() as t:
            out = build(Path(t) / "dist", date(2026, 12, 7))
            self.assertTrue((out / "en" / "index.html").exists())
            self.assertTrue((out / "ics" / "pontes" / "porto.ics").exists())
            self.assertTrue((out / "ics" / "distritos" / "braga.ics").exists())
            html = (out / "concelho" / "ponte-de-lima" / "index.html").read_text(encoding="utf-8")
            self.assertIn("cm-pontedelima.pt", html)
            self.assertIn("wa.me", html)
