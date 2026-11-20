# ATP 04 — Implementação dos Web Services Inven!RA e Padrão de Criação (*Factory Method*)

**Autor:** Alberto Carlos Pereira (`a2501417`)  
**Unidade Curricular:** Arquitetura e Padrões de Software (UAb / UTAD — 2025/2026)  
**Activity Provider:** *Deep Reading & Annotation (Active Agent)*  

---

## 1. Estrutura da Entrega

* **Código-Fonte do Servidor Python/Flask (`src/`):**
  * [app.py](file:///d:/%23UAb/Arquitetura%20e%20Padr%C3%B5es%20de%20Software/Projeto/ATP_04/src/app.py) — Ponto de entrada RESTful com os **5 endpoints da Inven!RA** (Parte 1) e o endpoint de demonstração do **Factory Method** (`/preparar-conteudo`).
  * [extractors.py](file:///d:/%23UAb/Arquitetura%20e%20Padr%C3%B5es%20de%20Software/Projeto/ATP_04/src/core/extractors.py) — Implementação do padrão de criação **Factory Method** (GoF, 1995, p. 107):
    * `IExtratorTexto` (*Product*)
    * `ExtratorHTML`, `ExtratorPDF`, `ExtratorTextoSimples` (*ConcreteProducts*)
    * `CriadorExtrator` (*Creator* com o *Factory Method* `criar_extrator()`)
    * `CriadorExtratorHTML`, `CriadorExtratorPDF`, `CriadorExtratorTextoSimples` (*ConcreteCreators*)
    * `FabricaExtratores` (*Parameterized Factory Method* / registo de criadores)
  * [content_manager.py](file:///d:/%23UAb/Arquitetura%20e%20Padr%C3%B5es%20de%20Software/Projeto/ATP_04/src/core/content_manager.py) — Componente `GestorConteudos` (*Client* do padrão) que prepara, segmenta em parágrafos `p-001`..`p-NNN` e mapeia *hot phrases* sem acoplamento às classes concretas de extração.
  * [models.py](file:///d:/%23UAb/Arquitetura%20e%20Padr%C3%B5es%20de%20Software/Projeto/ATP_04/src/core/models.py) — Entidades `Paragrafo` e `DocumentoSegmentado`.
  * [repository.py](file:///d:/%23UAb/Arquitetura%20e%20Padr%C3%B5es%20de%20Software/Projeto/ATP_04/src/core/repository.py) — Persistência SQLite (`RepositorioDados`) e payloads analíticos da Inven!RA.
  * [test_app.py](file:///d:/%23UAb/Arquitetura%20e%20Padr%C3%B5es%20de%20Software/Projeto/ATP_04/src/tests/test_app.py) — Suite de 7 testes unitários automatizados (`unittest`).
* **Diagramas UML 2 do Padrão de Criação (Parte 2 — a partir de 23 de Novembro):**
  * [diagrama_componentes_factory_method.drawio](file:///d:/%23UAb/Arquitetura%20e%20Padr%C3%B5es%20de%20Software/Projeto/ATP_04/diagrama_componentes_factory_method.drawio) — Diagrama de Componentes focado no padrão *Factory Method*.
  * [diagrama_sequencia_factory_method.drawio](file:///d:/%23UAb/Arquitetura%20e%20Padr%C3%B5es%20de%20Software/Projeto/ATP_04/diagrama_sequencia_factory_method.drawio) — Diagrama de Sequência focado no processo de instanciação e extração via *Factory Method*.
* **Ficheiros de Registo e Deploy:**
  * [registo_atividade_invenira.json](file:///d:/%23UAb/Arquitetura%20e%20Padr%C3%B5es%20de%20Software/Projeto/ATP_04/registo_atividade_invenira.json) — Manifesto JSON com os 5 URLs para registo na Inven!RA.
  * [render.yaml](file:///d:/%23UAb/Arquitetura%20e%20Padr%C3%B5es%20de%20Software/Projeto/ATP_04/render.yaml) — Configuração de deploy no Render.

---

## 2. Os 5 Web Services da Inven!RA (Parte 1)

| # | Campo no Registo Inven!RA | Método e Rota | Descrição e Retorno |
|---|---|---|---|
| **1** | `config_url` | `GET /configuracao-atividade` | Devolve o formulário HTML de configuração da atividade (com os 5 campos e **sem** botão OK/Guardar). |
| **2** | `json_params_url` | `GET /json-params-atividade` | Devolve o array JSON com os 5 parâmetros (`url_recurso_leitura`, `instrucoes_atividade`, `conceitos_chave_hot_phrases`, `limite_inatividade_segundos`, `tempo_estimado_leitura_segundos`). |
| **3** | `user_url` | `GET /deploy-atividade?activityID=act_001` | 1.ª fase do deploy: regista o `activityID`, aciona o *Factory Method* no `GestorConteudos` e devolve o URL de acesso à atividade (`text/plain`). |
| **4** | `analytics_list_url` | `GET /lista-analytics-atividade` | Devolve o catálogo das 5 métricas `quantAnalytics` e 3 métricas `qualAnalytics`. |
| **5** | `analytics_url` | `POST /analytics-atividade` | Recebe `{"activityID": "..."}` e devolve a lista JSON com os valores analíticos de todos os alunos (`inveniraStdID`: `1001`, `1002`). |

> **Nota:** Se aceder à raiz `GET /` no browser depois de alojado no Render, o servidor gera automaticamente o JSON de registo da Inven!RA com o domínio real do Render preenchido nos 5 URLs.

---

## 3. Como Alojar no Render (Passo a Passo)

1. Faça *commit* e *push* da pasta do projeto para o seu repositório GitHub.
2. No painel do **Render** (`https://dashboard.render.com`), clique em **New +** → **Web Service** e ligue o repositório GitHub.
3. Configure os campos do serviço:
   * **Name:** `ap-deep-reading-annotation` (ou outro nome à escolha)
   * **Root Directory:** `Projeto/ATP_04/src` *(caso o repositório Git tenha a raiz na pasta da UC; se criar um repositório só com o conteúdo de `src/`, deixe em branco)*
   * **Runtime:** `Python 3`
   * **Build Command:** `pip install -r requirements.txt`
   * **Start Command:** `gunicorn app:app`
   * **Instance Type:** `Free`
4. Assim que o deploy ficar **Live** (ex.: `https://ap-deep-reading-annotation.onrender.com`), abra esse endereço raiz no browser (`GET /`): verá imediatamente o JSON de registo com os 5 URLs prontos a copiar.

---

## 4. Como Testar Localmente e via `curl`

### Executar os testes unitários automatizados
```powershell
python -m unittest discover -s Projeto/ATP_04/src/tests -p "test_*.py" -v
```

### Testar os endpoints com `curl` (substitua `http://localhost:5000` pelo seu URL do Render)
```bash
# 1. Página de Configuração (config_url)
curl -i http://localhost:5000/configuracao-atividade

# 2. Parâmetros JSON (json_params_url)
curl -i http://localhost:5000/json-params-atividade

# 3. Deploy de Atividade - 1.ª Fase (user_url)
curl -i "http://localhost:5000/deploy-atividade?activityID=instancia_uab_01"

# 4. Catálogo de Analytics (analytics_list_url)
curl -i http://localhost:5000/lista-analytics-atividade

# 5. Valores de Analytics dos Alunos (analytics_url)
curl -i -X POST http://localhost:5000/analytics-atividade \
  -H "Content-Type: application/json" \
  -d "{\"activityID\": \"instancia_uab_01\"}"

# 6. Demonstração direta do Padrão de Criação Factory Method (HTML, PDF ou TXT)
curl -i -X POST http://localhost:5000/preparar-conteudo \
  -H "Content-Type: application/json" \
  -d "{\"activityID\": \"demo_pdf\", \"url_recurso_leitura\": \"https://uab.pt/artigo.pdf\", \"conceitos_chave_hot_phrases\": \"programar para uma interface, factory method\"}"
```

---

## 5. Justificação Técnica e Consequências do Padrão de Criação (*Factory Method* — Parte 2)

### Problema Arquitetural Identificado
No Activity Provider *Deep Reading & Annotation*, o docente configura um `url_recurso_leitura` que pode apontar para documentos em múltiplos formatos (**HTML**, **PDF** ou **Texto Simples/Markdown**). O componente `Gestor de Conteúdos` necessita de extrair o texto limpo de cada formato para o normalizar numa lista ordenada de parágrafos indexados (`p-001` a `p-NNN`) e mapear a presença das *hot phrases*.

Se o `Gestor de Conteúdos` contivesse blocos condicionais (`if/elif/else`) e diferenciasse diretamente a criação com `ExtratorHTML()`, `ExtratorPDF()` ou `ExtratorTextoSimples()`, ficaria fortemente acoplado às classes concretas de extração, violando o primeiro princípio fundamental de Gamma et al. (1995, secção 1.6, p. 18):
> *"Program to an interface, not an implementation."*

Como sublinham Gamma et al. (1995, p. 18 e p. 24), mesmo quando um sistema separa estratégias ou algoritmos através de uma interface polimórfica (`IExtratorTexto`), **o cliente que instancia diretamente a classe concreta continua preso à implementação**. Os padrões de criação resolvem exatamente esta falha ao abstrair o processo de instanciação.

### Solução Aplicada: *Factory Method* (GoF, 1995, pp. 107–112)
Aplicou-se o padrão **Factory Method** combinando:
1. **`IExtratorTexto` (*Product*)**: Interface abstrata que declara `extrair(conteudo_bruto)` e `formato_suportado()`.
2. **`ExtratorHTML`, `ExtratorPDF`, `ExtratorTextoSimples` (*ConcreteProducts*)**: Implementações concretas da extração e limpeza para cada formato documental.
3. **`CriadorExtrator` (*Creator*)**: Classe abstrata que declara o método de fábrica `criar_extrator() -> IExtratorTexto`.
4. **`CriadorExtratorHTML`, `CriadorExtratorPDF`, `CriadorExtratorTextoSimples` (*ConcreteCreators*)**: Subclasses que redefinem `criar_extrator()` para devolver a instância do extrator concreto respetivo.
5. **`FabricaExtratores` (*Parameterized Factory Method* — GoF, p. 110)**: Encapsula o registo de extensões/MIME types e devolve o `CriadorExtrator` adequado.

### Consequências no Desenho do Sistema (GoF, pp. 109–110)
* **Benefício 1 — Eliminação do acoplamento a classes concretas:** O `GestorConteudos` interage exclusivamente com a abstração `CriadorExtrator` e com a interface `IExtratorTexto`.
* **Benefício 2 — Extensibilidade (*Open/Closed Principle*):** Para suportar um novo formato no futuro (por exemplo, `EPUB` ou `DOCX`), basta adicionar `ExtratorEPUB` e `CriadorExtratorEPUB` e registar a extensão em `FabricaExtratores.registar_criador()`, sem modificar o código do `GestorConteudos`.
* **Custo / *Trade-off*:** Introduz uma hierarquia paralela de classes criadoras (`CriadorExtrator*`) a par das classes de produto (`Extrator*`), um custo estrutural documentado por Gamma et al. (1995, p. 109) que aqui é plenamente compensado pelo isolamento das dependências de *parsing* de documentos.
