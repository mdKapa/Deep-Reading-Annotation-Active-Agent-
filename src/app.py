"""
Activity Provider: Deep Reading & Annotation (Active Agent)
Autor: Alberto Carlos Pereira (a2501417)
Unidade Curricular: Arquitetura e Padrões de Software (UAb / UTAD)

Implementação dos 5 Web Services RESTful da especificação Inven!RA (ATP 04 - Parte 1)
e integração com o Padrão de Criação Factory Method no Gestor de Conteúdos (ATP 04 - Parte 2):

1. GET  /configuracao-atividade    (config_url)
2. GET  /json-params-atividade     (json_params_url)
3. GET  /deploy-atividade          (user_url)
4. GET  /lista-analytics-atividade (analytics_list_url)
5. POST /analytics-atividade       (analytics_url)

Endpoints complementares para validação, registo e demonstração do Padrão de Criação:
- GET  /                           (Página de estado / Manifesto JSON da atividade na Inven!RA)
- POST /preparar-conteudo          (Demonstração e teste direto do Factory Method no Gestor de Conteúdos)
- GET  /relatorio/<act_id>/<std>   (Página HTML do relatório detalhado de leitura - qualAnalytics URL)
"""

import os
from flask import Flask, jsonify, request, Response
from core.repository import RepositorioDados
from core.content_manager import GestorConteudos

app = Flask(__name__)
app.json.ensure_ascii = False

repositorio = RepositorioDados()
gestor_conteudos = GestorConteudos(repositorio=repositorio)


# =====================================================================
# DADOS DE ESPECIFICAÇÃO DA ATIVIDADE (Anexos II e III da Proposta)
# =====================================================================

JSON_PARAMS_ATIVIDADE = [
    {"name": "url_recurso_leitura", "type": "URL"},
    {"name": "instrucoes_atividade", "type": "text/plain"},
    {"name": "conceitos_chave_hot_phrases", "type": "text/plain"},
    {"name": "limite_inatividade_segundos", "type": "integer"},
    {"name": "tempo_estimado_leitura_segundos", "type": "integer"},
]

LISTA_ANALYTICS_ATIVIDADE = {
    "quantAnalytics": [
        {"name": "tempo_dedicacao_real_segundos", "type": "integer"},
        {"name": "velocidade_media_scroll", "type": "integer"},
        {"name": "percentagem_texto_percorrida", "type": "integer"},
        {"name": "num_marcacoes_texto", "type": "integer"},
        {"name": "num_hot_phrases_marcadas", "type": "integer"},
    ],
    "qualAnalytics": [
        {"name": "anotacoes_aluno_ancoradas", "type": "text/plain"},
        {"name": "padroes_releitura_scroll_reverso", "type": "text/plain"},
        {"name": "relatorio_detalhado_leitura_url", "type": "URL"},
    ],
}

PAGINA_CONFIGURACAO_HTML = """<!DOCTYPE html>
<html lang="pt">
<head>
  <meta charset="UTF-8">
  <title>Configuração — Deep Reading &amp; Annotation</title>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; margin: 16px; color: #1f2937; background: #f9fafb; }
    .ap-config-box { max-width: 680px; background: #ffffff; border: 1px solid #d1d5db; border-radius: 8px; padding: 20px; }
    h2 { margin-top: 0; color: #111827; font-size: 1.25rem; border-bottom: 2px solid #2563eb; padding-bottom: 8px; }
    .field-group { margin-bottom: 14px; }
    label { display: block; font-weight: 600; margin-bottom: 4px; font-size: 0.9rem; }
    input[type="url"], input[type="text"], input[type="number"], textarea {
      width: 100%; padding: 8px 10px; border: 1px solid #9ca3af; border-radius: 4px;
      font-size: 0.95rem; box-sizing: border-box;
    }
    .hint { font-size: 0.8rem; color: #4b5563; margin-top: 3px; }
  </style>
</head>
<body>
  <div class="ap-config-box">
    <h2>Deep Reading &amp; Annotation — Configuração da Atividade</h2>

    <div class="field-group">
      <label for="url_recurso_leitura">1. URL do Recurso de Leitura (HTML, PDF ou Texto):</label>
      <input type="url" id="url_recurso_leitura" name="url_recurso_leitura"
             placeholder="https://exemplo.edu/artigo_design_patterns.html"
             value="https://exemplo.edu/artigo_design_patterns.html" required>
      <div class="hint">Endereço do documento que será extraído e segmentado em parágrafos pelo Activity Provider.</div>
    </div>

    <div class="field-group">
      <label for="instrucoes_atividade">2. Instruções para o Estudante:</label>
      <textarea id="instrucoes_atividade" name="instrucoes_atividade" rows="3"
                placeholder="Leia atentamente o artigo, marque os conceitos-chave e elabore notas críticas ancoradas aos parágrafos.">Leia atentamente o artigo, identifique os conceitos-chave com o marcador e registe as suas reflexões críticas ancoradas aos parágrafos.</textarea>
    </div>

    <div class="field-group">
      <label for="conceitos_chave_hot_phrases">3. Conceitos-Chave (Hot Phrases separadas por vírgula):</label>
      <input type="text" id="conceitos_chave_hot_phrases" name="conceitos_chave_hot_phrases"
             placeholder="programar para uma interface, composição de objetos, factory method"
             value="programar para uma interface, composição de objetos, factory method">
      <div class="hint">Termos monitorizados para métricas de marcação e inferência de revisão cognitiva (scroll reverso).</div>
    </div>

    <div class="field-group">
      <label for="limite_inatividade_segundos">4. Limite de Inatividade / Idle Time (segundos):</label>
      <input type="number" id="limite_inatividade_segundos" name="limite_inatividade_segundos"
             min="10" max="600" value="60">
      <div class="hint">Tempo sem interação após o qual o cronómetro de leitura ativa é pausado.</div>
    </div>

    <div class="field-group">
      <label for="tempo_estimado_leitura_segundos">5. Tempo Estimado de Leitura (segundos):</label>
      <input type="number" id="tempo_estimado_leitura_segundos" name="tempo_estimado_leitura_segundos"
             min="60" max="7200" value="900">
    </div>
  </div>
</body>
</html>
"""


# =====================================================================
# ROTA DE MANIFESTO / ESTADO DO SERVIÇO
# =====================================================================

@app.route("/", methods=["GET"])
def index():
    """
    Devolve o ficheiro de registo (manifesto JSON) do Activity Provider na Inven!RA,
    com os 5 URLs resolvidos dinamicamente para o domínio onde o serviço está alojado (ex.: Render).
    """
    base = request.url_root.rstrip("/")
    registo_invenira = {
        "name": "Deep Reading & Annotation (Leitura e Investigação)",
        "author": "Alberto Carlos Pereira (a2501417)",
        "status": "online",
        "creational_pattern": "Factory Method (CriadorExtrator / FabricaExtratores -> IExtratorTexto)",
        "config_url": f"{base}/configuracao-atividade",
        "json_params_url": f"{base}/json-params-atividade",
        "user_url": f"{base}/deploy-atividade",
        "analytics_url": f"{base}/analytics-atividade",
        "analytics_list_url": f"{base}/lista-analytics-atividade",
    }
    return jsonify(registo_invenira), 200


# =====================================================================
# 1. PÁGINA DE CONFIGURAÇÃO DA ATIVIDADE (config_url) - E1
# =====================================================================

@app.route("/configuracao-atividade", methods=["GET"])
@app.route("/configuracao-atividade.html", methods=["GET"])
def obter_pagina_configuracao():
    """
    Pedido 1 da Inven!RA (GET config_url):
    Devolve o bloco HTML de configuração da atividade (sem botão OK/Guardar).
    """
    return Response(PAGINA_CONFIGURACAO_HTML, mimetype="text/html; charset=utf-8"), 200


# =====================================================================
# 2. LISTA DE PARÂMETROS DE CONFIGURAÇÃO (json_params_url) - E2
# =====================================================================

@app.route("/json-params-atividade", methods=["GET"])
def obter_parametros_configuracao():
    """
    Pedido 2 da Inven!RA (GET json_params_url):
    Devolve a lista JSON com os nomes e tipos dos parâmetros recolhidos na página de configuração.
    """
    return jsonify(JSON_PARAMS_ATIVIDADE), 200


# =====================================================================
# 3. DEPLOY DE ATIVIDADE — 1.ª FASE (user_url) - E4
# =====================================================================

@app.route("/deploy-atividade", methods=["GET"])
@app.route("/deploy-atividade/<activity_id>", methods=["GET"])
def deploy_atividade(activity_id=None):
    """
    Pedido 3 da Inven!RA (GET user_url):
    Recebe o identificador da instância da atividade na Inven!RA (via query parameter
    `?activityID=...` ou `?id=...` ou no path), prepara o Activity Provider para guardar
    analytics e prepara o documento inicial usando o Factory Method no Gestor de Conteúdos.
    Devolve o URL de acesso à atividade.
    """
    act_id = (
        activity_id
        or request.args.get("activityID")
        or request.args.get("id")
        or request.args.get("activity_id")
        or "instancia-demo-001"
    )
    url_recurso = request.args.get(
        "url_recurso_leitura", "https://exemplo.edu/artigo_design_patterns.html"
    )
    hot_phrases = request.args.get(
        "conceitos_chave_hot_phrases",
        "programar para uma interface, composição de objetos, factory method",
    )

    # Regista a instância no Repositório SQLite
    repositorio.guardar_instancia(
        act_id,
        {"url_recurso_leitura": url_recurso, "conceitos_chave_hot_phrases": hot_phrases},
    )

    # Aciona o Gestor de Conteúdos que utiliza o Factory Method para extrair e segmentar o documento
    gestor_conteudos.preparar_documento(
        activity_id=act_id,
        url_recurso=url_recurso,
        hot_phrases_str=hot_phrases,
    )

    base = request.url_root.rstrip("/")
    deploy_url = f"{base}/atividade/{act_id}"
    return Response(deploy_url, mimetype="text/plain; charset=utf-8"), 200


# =====================================================================
# 4. LISTA DE ANALYTICS DISPONÍVEIS (analytics_list_url) - E3
# =====================================================================

@app.route("/lista-analytics-atividade", methods=["GET"])
def obter_lista_analytics():
    """
    Pedido 5 da especificação Inven!RA (GET analytics_list_url):
    Devolve o catálogo de métricas quantitativas (quantAnalytics) e qualitativas (qualAnalytics)
    disponibilizadas pelo Activity Provider.
    """
    return jsonify(LISTA_ANALYTICS_ATIVIDADE), 200


# =====================================================================
# 5. ANALYTICS DE UMA ATIVIDADE (analytics_url) - E8
# =====================================================================

@app.route("/analytics-atividade", methods=["POST", "GET"])
def obter_analytics_atividade():
    """
    Pedido 4 da especificação Inven!RA (POST analytics_url):
    Recebe JSON `{"activityID": "..."}` e devolve os valores dos analytics de todos
    os estudantes dessa instância de atividade.
    (Aceita também GET com `?activityID=...` para facilitar testes rápidos no browser).
    """
    dados_pedido = request.get_json(silent=True) or {}
    activity_id = (
        dados_pedido.get("activityID")
        or request.args.get("activityID")
        or "instancia-demo-001"
    )
    base = request.url_root.rstrip("/")
    resultado = repositorio.obter_analytics_exemplo(activity_id=activity_id, base_url=base)
    return jsonify(resultado), 200


# =====================================================================
# ENDPOINTS COMPLEMENTARES (Demonstração do Factory Method e Relatório)
# =====================================================================

@app.route("/preparar-conteudo", methods=["POST", "GET"])
def demonstrar_factory_method():
    """
    Endpoint para demonstrar e testar diretamente o funcionamento do Padrão de Criação
    (Factory Method) no `Gestor de Conteúdos` para qualquer formato (HTML, PDF ou TXT).
    """
    dados = request.get_json(silent=True) or {}
    activity_id = dados.get("activityID") or request.args.get("activityID") or "demo-factory-001"
    url_recurso = (
        dados.get("url_recurso_leitura")
        or request.args.get("url")
        or "https://exemplo.edu/documento.html"
    )
    hot_phrases = (
        dados.get("conceitos_chave_hot_phrases")
        or request.args.get("hot_phrases")
        or "programar para uma interface, composição de objetos, factory method"
    )
    conteudo_bruto = dados.get("conteudo_bruto")
    mime_type = dados.get("mime_type") or request.args.get("mime_type") or ""

    doc = gestor_conteudos.preparar_documento(
        activity_id=activity_id,
        url_recurso=url_recurso,
        hot_phrases_str=hot_phrases,
        conteudo_bruto_override=conteudo_bruto,
        mime_type_override=mime_type,
    )
    return jsonify(doc.to_dict()), 200


@app.route("/relatorio/<activity_id>/<std_id>", methods=["GET"])
def ver_relatorio_detalhado(activity_id: str, std_id: str):
    """
    Endpoint que serve a página HTML correspondente à analítica qualitativa
    `relatorio_detalhado_leitura_url` devolvida em `qualAnalytics` (E9).
    """
    doc = gestor_conteudos.obter_documento(activity_id)
    if doc is None:
        doc = gestor_conteudos.preparar_documento(
            activity_id=activity_id,
            url_recurso="https://exemplo.edu/artigo_design_patterns.html",
            hot_phrases_str="programar para uma interface, composição de objetos, factory method",
        )

    paragrafos_html = "".join(
        f"<li><strong>[{p.id}]</strong> {p.texto} "
        + (
            f"<span style='color:#2563eb;font-weight:600;'>"
            f"(Hot phrases: {', '.join(p.hot_phrases_presentes)})</span>"
            if p.hot_phrases_presentes
            else ""
        )
        + "</li>"
        for p in doc.paragrafos
    )

    html = f"""<!DOCTYPE html>
<html lang="pt">
<head>
  <meta charset="UTF-8">
  <title>Relatório de Leitura — Aluno {std_id}</title>
  <style>
    body {{ font-family: system-ui, sans-serif; margin: 24px; color: #1f2937; max-width: 820px; }}
    h1 {{ font-size: 1.35rem; color: #1e40af; }}
    .meta {{ background: #eff6ff; padding: 12px 16px; border-radius: 6px; margin-bottom: 16px; }}
    li {{ margin-bottom: 10px; line-height: 1.5; }}
  </style>
</head>
<body>
  <h1>Relatório Detalhado de Leitura e Anotação</h1>
  <div class="meta">
    <p><strong>Instância da Atividade (activityID):</strong> {activity_id}</p>
    <p><strong>Estudante (inveniraStdID):</strong> {std_id}</p>
    <p><strong>Recurso Origem:</strong> {doc.url_origem} (Formato extraído via Factory Method: <code>{doc.formato_detetado}</code>)</p>
  </div>
  <h2>Documento Segmentado e Hot Phrases Mapeadas</h2>
  <ul>{paragrafos_html}</ul>
</body>
</html>"""
    return Response(html, mimetype="text/html; charset=utf-8"), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
