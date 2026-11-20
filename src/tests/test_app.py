"""
Suite de testes automatizados para validar:
1. Os 5 Web Services RESTful exigidos pela Inven!RA (ATP 04 - Parte 1);
2. O Padrão de Criação Factory Method no Gestor de Conteúdos (ATP 04 - Parte 2)
   para extração e segmentação de documentos HTML, PDF e Texto Simples.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app
from core.extractors import (
    FabricaExtratores,
    CriadorExtratorHTML,
    CriadorExtratorPDF,
    CriadorExtratorTextoSimples,
    ExtratorHTML,
    ExtratorPDF,
    ExtratorTextoSimples,
)


class TestActivityProviderATP04(unittest.TestCase):
    def setUp(self) -> None:
        self.client = app.test_client()

    # =================================================================
    # TESTES PARTE 1: 5 ENDPOINTS FIXOS DA INVEN!RA
    # =================================================================

    def test_1_pagina_configuracao_url(self) -> None:
        resp = self.client.get("/configuracao-atividade")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        for campo in [
            "url_recurso_leitura",
            "instrucoes_atividade",
            "conceitos_chave_hot_phrases",
            "limite_inatividade_segundos",
            "tempo_estimado_leitura_segundos",
        ]:
            self.assertIn(f'name="{campo}"', html)

    def test_2_json_params_url(self) -> None:
        resp = self.client.get("/json-params-atividade")
        self.assertEqual(resp.status_code, 200)
        dados = resp.get_json()
        self.assertIsInstance(dados, list)
        self.assertEqual(len(dados), 5)
        nomes = [p["name"] for p in dados]
        self.assertIn("url_recurso_leitura", nomes)
        self.assertIn("conceitos_chave_hot_phrases", nomes)

    def test_3_deploy_user_url(self) -> None:
        resp = self.client.get("/deploy-atividade?activityID=act_teste_99")
        self.assertEqual(resp.status_code, 200)
        url_devolvido = resp.get_data(as_text=True)
        self.assertIn("/atividade/act_teste_99", url_devolvido)

    def test_4_lista_analytics_url(self) -> None:
        resp = self.client.get("/lista-analytics-atividade")
        self.assertEqual(resp.status_code, 200)
        dados = resp.get_json()
        self.assertIn("quantAnalytics", dados)
        self.assertIn("qualAnalytics", dados)
        self.assertEqual(len(dados["quantAnalytics"]), 5)
        self.assertEqual(len(dados["qualAnalytics"]), 3)

    def test_5_analytics_atividade_post(self) -> None:
        resp = self.client.post("/analytics-atividade", json={"activityID": "act_teste_99"})
        self.assertEqual(resp.status_code, 200)
        lista_alunos = resp.get_json()
        self.assertIsInstance(lista_alunos, list)
        self.assertGreaterEqual(len(lista_alunos), 2)
        primeiro = lista_alunos[0]
        self.assertIn("inveniraStdID", primeiro)
        self.assertEqual(len(primeiro["quantAnalytics"]), 5)
        self.assertEqual(len(primeiro["qualAnalytics"]), 3)

    # =================================================================
    # TESTES PARTE 2: PADRÃO DE CRIAÇÃO FACTORY METHOD
    # =================================================================

    def test_factory_method_seleciona_criador_correto(self) -> None:
        c_html = FabricaExtratores.obter_criador(url_recurso="https://uab.pt/artigo.html")
        self.assertIsInstance(c_html, CriadorExtratorHTML)
        self.assertIsInstance(c_html.criar_extrator(), ExtratorHTML)

        c_pdf = FabricaExtratores.obter_criador(url_recurso="https://uab.pt/paper.pdf")
        self.assertIsInstance(c_pdf, CriadorExtratorPDF)
        self.assertIsInstance(c_pdf.criar_extrator(), ExtratorPDF)

        c_txt = FabricaExtratores.obter_criador(url_recurso="https://uab.pt/notas.txt")
        self.assertIsInstance(c_txt, CriadorExtratorTextoSimples)
        self.assertIsInstance(c_txt.criar_extrator(), ExtratorTextoSimples)

    def test_endpoint_preparar_conteudo_com_factory_method(self) -> None:
        for ext, mime_esperado in [
            ("html", "text/html"),
            ("pdf", "application/pdf"),
            ("txt", "text/plain"),
        ]:
            resp = self.client.post(
                "/preparar-conteudo",
                json={
                    "activityID": f"act_{ext}",
                    "url_recurso_leitura": f"https://exemplo.edu/recurso.{ext}",
                    "conceitos_chave_hot_phrases": "programar para uma interface, factory method",
                },
            )
            self.assertEqual(resp.status_code, 200)
            doc = resp.get_json()
            self.assertEqual(doc["formato_detetado"], mime_esperado)
            self.assertGreater(len(doc["paragrafos"]), 0)
            self.assertEqual(doc["paragrafos"][0]["id"], "p-001")


if __name__ == "__main__":
    unittest.main(verbosity=2)
