"""
Componente: Gestor de Conteúdos (IPreparacaoConteudo / IConsultaDocumento).

Responsabilidades na Arquitetura do Activity Provider (ATP 03 / ATP 04):
1. Obter o recurso de leitura configurado pelo docente (`url_recurso_leitura`);
2. Recorrer ao Padrão de Criação Factory Method (`FabricaExtratores` -> `CriadorExtrator`)
   para instanciar o `IExtratorTexto` adequado ao formato (HTML, PDF ou Texto Simples)
   sem acoplamento a classes concretas nem blocos condicionais `if/elif`;
3. Segmentar o texto extraído em parágrafos numerados com IDs determinísticos (`p-001`, `p-002`, ...);
4. Localizar e indexar as `conceitos_chave_hot_phrases` em cada parágrafo;
5. Persistir o `DocumentoSegmentado` no Repositório de Dados.
"""

from typing import List, Optional, Tuple
from core.models import DocumentoSegmentado, Paragrafo
from core.extractors import FabricaExtratores


# Conteúdos de demonstração realistas para simular recursos externos (HTML, PDF, TXT)
# caso o URL configurado seja de exemplo ou quando o servidor opera sem acesso externo
CONTEUDOS_EXEMPLO = {
    "html": """
    <html>
      <head><title>Design Patterns - Introdução</title><script>console.log('ignorado');</script></head>
      <body>
        <h1>Padrões de Desenho Orientado a Objetos</h1>
        <p>Os padrões de software capturam soluções que evoluíram ao longo do tempo para resolver problemas recorrentes de desenho orientado a objetos.</p>
        <p>O princípio fundamental consiste em programar para uma interface e não para uma implementação, reduzindo o acoplamento entre subsistemas.</p>
        <p>Ao favorecer a composição de objetos em vez da herança de classes, o sistema ganha flexibilidade em tempo de execução e encapsulamento forte.</p>
        <p>Os padrões de criação abstraem o processo de instanciação e associam uma interface à sua implementação de forma transparente através de um factory method ou fábrica abstrata.</p>
      </body>
    </html>
    """,
    "pdf": (
        "Arquitetura de Software e Atributos de Qualidade\n\n"
        "A arquitetura de um sistema define os seus componentes de computação, os conec-\n"
        "tores que medeiam a comunicação entre eles e as restrições aplicáveis.\n\n"
        "Programar para uma interface e isolar o processo de criação com um factory method "
        "permite evoluir os algoritmos de extração mantendo baixo acoplamento.\n\f"
        "Na plataforma Inven!RA, os Activity Providers recolhem métricas quantitativas e "
        "qualitativas através de telemetria de leitura e composição de objetos."
    ),
    "txt": (
        "Nota de Investigação: Leitura Crítica na Era da IA Generativa\n\n"
        "A monitorização da leitura profunda analisa o tempo de dedicação real, a velocidade "
        "de scroll e os padrões de releitura sobre conceitos-chave.\n\n"
        "A aplicação de um factory method conjuntamente com o padrão Strategy garante "
        "que a adição de novos formatos documentais respeita o princípio de programar para uma interface."
    ),
}


class GestorConteudos:
    """
    Componente `Gestor de Conteúdos` do Activity Provider.
    Atua como cliente da fábrica (`FabricaExtratores` / `CriadorExtrator`) e do produto (`IExtratorTexto`).
    """

    def __init__(self, repositorio=None) -> None:
        self._repositorio = repositorio

    def preparar_documento(
        self,
        activity_id: str,
        url_recurso: str,
        hot_phrases_str: str = "",
        conteudo_bruto_override: Optional[str] = None,
        mime_type_override: str = "",
    ) -> DocumentoSegmentado:
        """
        Implementa a operação `prepararDocumento(activityID, url, hotPhrases)` da interface `IPreparacaoConteudo`.
        """
        conteudo_bruto, mime_detetado = self._obter_recurso_externo(
            url_recurso, conteudo_bruto_override, mime_type_override
        )

        # 1. Padrão de Criação (Factory Method):
        # Obtém o ConcreteCreator e invoca o Factory Method `criar_extrator()`
        criador = FabricaExtratores.obter_criador(url_recurso=url_recurso, mime_type=mime_detetado)
        extrator = criador.criar_extrator()

        # 2. Padrão Strategy (Polimorfismo através da interface Product `IExtratorTexto`):
        textos_paragrafos = extrator.extrair(conteudo_bruto)

        # 3. Processamento de domínio: segmentação determinística e deteção de hot phrases
        hot_phrases = [
            hp.strip() for hp in hot_phrases_str.split(",") if hp.strip()
        ]
        paragrafos_segmentados: List[Paragrafo] = []

        for idx, texto in enumerate(textos_paragrafos, start=1):
            p_id = f"p-{idx:03d}"
            texto_lower = texto.lower()
            presentes = [hp for hp in hot_phrases if hp.lower() in texto_lower]
            paragrafos_segmentados.append(
                Paragrafo(
                    id=p_id,
                    indice=idx,
                    texto=texto,
                    hot_phrases_presentes=presentes,
                )
            )

        documento = DocumentoSegmentado(
            activity_id=activity_id,
            url_origem=url_recurso,
            formato_detetado=extrator.formato,
            paragrafos=paragrafos_segmentados,
            hot_phrases_configuradas=hot_phrases,
        )

        if self._repositorio is not None:
            self._repositorio.guardar_documento(documento)

        return documento

    def obter_documento(self, activity_id: str) -> Optional[DocumentoSegmentado]:
        """Implementa a operação `obterDocumento(activityID)` da interface `IConsultaDocumento`."""
        if self._repositorio is not None:
            return self._repositorio.obter_documento(activity_id)
        return None

    def _obter_recurso_externo(
        self,
        url_recurso: str,
        conteudo_override: Optional[str],
        mime_override: str,
    ) -> Tuple[str, str]:
        """
        Simula ou obtém o recurso de leitura a partir do Servidor do Recurso de Leitura (E10).
        """
        if conteudo_override is not None:
            return conteudo_override, mime_override

        url_lower = (url_recurso or "").lower()
        if url_lower.endswith(".pdf") or "format=pdf" in url_lower:
            return CONTEUDOS_EXEMPLO["pdf"], "application/pdf"
        if url_lower.endswith(".txt") or url_lower.endswith(".md") or "format=txt" in url_lower:
            return CONTEUDOS_EXEMPLO["txt"], "text/plain"
        return CONTEUDOS_EXEMPLO["html"], "text/html"
