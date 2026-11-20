"""
Componente: Repositório de Dados (SQLite / Memória) e dados de exemplo para os pedidos da Inven!RA.

Suporta:
- Guardar e consultar instâncias de atividades criadas no deploy (`user_url`);
- Guardar e consultar documentos segmentados pelo `Gestor de Conteúdos`;
- Fornecer dados analíticos realistas (quantAnalytics e qualAnalytics) para os alunos
  de uma instância de atividade (`analytics_url`), bem como relatórios detalhados de leitura.
"""

import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from core.models import DocumentoSegmentado, Paragrafo


class RepositorioDados:
    """Implementa a persistência SQLite do Activity Provider (ATP 03 / ATP 04)."""

    def __init__(self, db_path: Optional[str] = None) -> None:
        if db_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(base_dir, "ap_deep_reading.db")
        self.db_path = db_path
        self._inicializar_bd()

    def _ligar(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _inicializar_bd(self) -> None:
        with closing(self._ligar()) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS instancias (
                    activity_id TEXT PRIMARY KEY,
                    criado_em TEXT NOT NULL,
                    params_json TEXT
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS documentos (
                    activity_id TEXT PRIMARY KEY,
                    url_origem TEXT NOT NULL,
                    formato_detetado TEXT NOT NULL,
                    hot_phrases_json TEXT NOT NULL,
                    paragrafos_json TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def guardar_instancia(self, activity_id: str, params: Optional[Dict[str, Any]] = None) -> None:
        agora = datetime.now(timezone.utc).isoformat()
        params_str = json.dumps(params or {}, ensure_ascii=False)
        with closing(self._ligar()) as conn:
            conn.execute(
                """
                INSERT INTO instancias (activity_id, criado_em, params_json)
                VALUES (?, ?, ?)
                ON CONFLICT(activity_id) DO UPDATE SET params_json = excluded.params_json
                """,
                (activity_id, agora, params_str),
            )
            conn.commit()

    def guardar_documento(self, doc: DocumentoSegmentado) -> None:
        with closing(self._ligar()) as conn:
            conn.execute(
                """
                INSERT INTO documentos (activity_id, url_origem, formato_detetado, hot_phrases_json, paragrafos_json)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(activity_id) DO UPDATE SET
                    url_origem = excluded.url_origem,
                    formato_detetado = excluded.formato_detetado,
                    hot_phrases_json = excluded.hot_phrases_json,
                    paragrafos_json = excluded.paragrafos_json
                """,
                (
                    doc.activity_id,
                    doc.url_origem,
                    doc.formato_detetado,
                    json.dumps(doc.hot_phrases_configuradas, ensure_ascii=False),
                    json.dumps([vars(p) for p in doc.paragrafos], ensure_ascii=False),
                ),
            )
            conn.commit()

    def obter_documento(self, activity_id: str) -> Optional[DocumentoSegmentado]:
        with closing(self._ligar()) as conn:
            row = conn.execute(
                "SELECT * FROM documentos WHERE activity_id = ?", (activity_id,)
            ).fetchone()
            if not row:
                return None
            paragrafos_raw = json.loads(row["paragrafos_json"])
            paragrafos = [Paragrafo(**p) for p in paragrafos_raw]
            return DocumentoSegmentado(
                activity_id=row["activity_id"],
                url_origem=row["url_origem"],
                formato_detetado=row["formato_detetado"],
                paragrafos=paragrafos,
                hot_phrases_configuradas=json.loads(row["hot_phrases_json"]),
            )

    def obter_analytics_exemplo(self, activity_id: str, base_url: str) -> List[Dict[str, Any]]:
        """
        Gera a lista de analytics de todos os alunos da instância `activity_id`
        respeitando rigorosamente o contrato JSON da Inven!RA e as 5 métricas quantitativas
        e 3 métricas qualitativas registadas em `lista-analytics-atividade.json`.
        """
        base = base_url.rstrip("/")
        return [
            {
                "inveniraStdID": "1001",
                "quantAnalytics": [
                    {"name": "tempo_dedicacao_real_segundos", "type": "integer", "value": 845},
                    {"name": "velocidade_media_scroll", "type": "integer", "value": 120},
                    {"name": "percentagem_texto_percorrida", "type": "integer", "value": 100},
                    {"name": "num_marcacoes_texto", "type": "integer", "value": 6},
                    {"name": "num_hot_phrases_marcadas", "type": "integer", "value": 4},
                ],
                "qualAnalytics": [
                    {
                        "name": "anotacoes_aluno_ancoradas",
                        "type": "text/plain",
                        "value": (
                            "[p-002] O princípio de programar para uma interface desacopla o cliente "
                            "das classes concretas. | [p-004] O Factory Method evita especificar a "
                            "classe concreta no momento de instanciar a estratégia de extração."
                        ),
                    },
                    {
                        "name": "padroes_releitura_scroll_reverso",
                        "type": "text/plain",
                        "value": (
                            "3 episódios de scroll reverso detetados sobre os parágrafos p-002 e p-004 "
                            "(incidência em hot phrases: 'programar para uma interface', 'factory method')."
                        ),
                    },
                    {
                        "name": "relatorio_detalhado_leitura_url",
                        "type": "URL",
                        "value": f"{base}/relatorio/{activity_id}/1001",
                    },
                ],
            },
            {
                "inveniraStdID": "1002",
                "quantAnalytics": [
                    {"name": "tempo_dedicacao_real_segundos", "type": "integer", "value": 510},
                    {"name": "velocidade_media_scroll", "type": "integer", "value": 240},
                    {"name": "percentagem_texto_percorrida", "type": "integer", "value": 75},
                    {"name": "num_marcacoes_texto", "type": "integer", "value": 2},
                    {"name": "num_hot_phrases_marcadas", "type": "integer", "value": 1},
                ],
                "qualAnalytics": [
                    {
                        "name": "anotacoes_aluno_ancoradas",
                        "type": "text/plain",
                        "value": "[p-003] A composição de objetos favorece a substituição dinâmica em run-time.",
                    },
                    {
                        "name": "padroes_releitura_scroll_reverso",
                        "type": "text/plain",
                        "value": "1 episódio de scroll reverso no parágrafo p-003 (hot phrase: 'composição de objetos').",
                    },
                    {
                        "name": "relatorio_detalhado_leitura_url",
                        "type": "URL",
                        "value": f"{base}/relatorio/{activity_id}/1002",
                    },
                ],
            },
        ]
