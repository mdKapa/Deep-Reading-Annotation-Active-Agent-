"""
Padrão de Criação: Factory Method (Gamma et al., 1995, p. 107)
com variante de Factory Method Parametrizado / Registo de Criadores (pp. 110-112).

Participantes (GoF):
- Product (IExtratorTexto): Define a interface comum dos objetos criados pelo factory method.
- ConcreteProduct (ExtratorHTML, ExtratorPDF, ExtratorTextoSimples): Implementam a interface Product.
- Creator (CriadorExtrator): Declara o factory method abstrato `criar_extrator()` e o método
  template `extrair_paragrafos(conteudo_bruto)` que usa o produto sem conhecer a classe concreta.
- ConcreteCreator (CriadorExtratorHTML, CriadorExtratorPDF, CriadorExtratorTextoSimples):
  Redefinem `criar_extrator()` para devolver uma instância do ConcreteProduct respetivo.
- FabricaExtratores (Parameterized Factory Method / Registry): Seleciona o ConcreteCreator
  em tempo de execução a partir do formato/MIME type ou extensão do URL configurado na Inven!RA,
  eliminando blocos condicionais `if/elif` e o acoplamento a classes concretas no Gestor de Conteúdos.
"""

from abc import ABC, abstractmethod
from html.parser import HTMLParser
import re
from typing import Dict, List, Type


# =====================================================================
# 1. PRODUCT & CONCRETE PRODUCTS (Interface e Estratégias de Extração)
# =====================================================================

class IExtratorTexto(ABC):
    """[Product] Interface comum para os extratores de texto."""

    @abstractmethod
    def extrair(self, conteudo_bruto: str) -> List[str]:
        """Extrai e limpa o conteúdo bruto, devolvendo uma lista de parágrafos."""
        pass

    @property
    @abstractmethod
    def formato(self) -> str:
        """Identificador do formato processado."""
        pass


class _HTMLTextParser(HTMLParser):
    """Parser auxiliar da biblioteca standard para extração limpa de parágrafos HTML."""

    def __init__(self) -> None:
        super().__init__()
        self._blocos: List[str] = []
        self._buffer_atual: List[str] = []
        self._ignorar_tags = {"script", "style", "head", "nav", "footer"}
        self._nivel_ignorado = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        tag_lower = tag.lower()
        if tag_lower in self._ignorar_tags:
            self._nivel_ignorado += 1
        elif tag_lower in {"p", "div", "article", "section", "li", "h1", "h2", "h3", "blockquote"}:
            self._fechar_bloco()

    def handle_endtag(self, tag: str) -> None:
        tag_lower = tag.lower()
        if tag_lower in self._ignorar_tags and self._nivel_ignorado > 0:
            self._nivel_ignorado -= 1
        elif tag_lower in {"p", "div", "article", "section", "li", "h1", "h2", "h3", "blockquote"}:
            self._fechar_bloco()

    def handle_data(self, data: str) -> None:
        if self._nivel_ignorado == 0:
            texto = data.strip()
            if texto:
                self._buffer_atual.append(texto)

    def _fechar_bloco(self) -> None:
        if self._buffer_atual:
            bloco = " ".join(self._buffer_atual).strip()
            if bloco:
                self._blocos.append(bloco)
            self._buffer_atual = []

    def obter_paragrafos(self) -> List[str]:
        self._fechar_bloco()
        return self._blocos


class ExtratorHTML(IExtratorTexto):
    """[ConcreteProduct] Extrai texto limpo e parágrafos a partir de documentos HTML."""

    @property
    def formato(self) -> str:
        return "text/html"

    def extrair(self, conteudo_bruto: str) -> List[str]:
        parser = _HTMLTextParser()
        parser.feed(conteudo_bruto)
        paragrafos = parser.obter_paragrafos()
        if not paragrafos and conteudo_bruto.strip():
            # Fallback caso o HTML não tenha tags de bloco explícitas
            texto_sem_tags = re.sub(r"<[^>]+>", " ", conteudo_bruto)
            return [p.strip() for p in texto_sem_tags.split("\n\n") if p.strip()]
        return paragrafos


class ExtratorPDF(IExtratorTexto):
    """[ConcreteProduct] Extrai texto e parágrafos a partir de recursos PDF."""

    @property
    def formato(self) -> str:
        return "application/pdf"

    def extrair(self, conteudo_bruto: str) -> List[str]:
        # Normaliza quebras de página/linha típicas de fluxos de texto extraídos de PDF
        texto_normalizado = conteudo_bruto.replace("\r\n", "\n").replace("\f", "\n\n")
        blocos = re.split(r"\n\s*\n", texto_normalizado)
        paragrafos: List[str] = []
        for bloco in blocos:
            # Junta linhas hifenizadas ou quebradas dentro da mesma mancha gráfica do PDF
            linha_unida = re.sub(r"-\n\s*", "", bloco)
            linha_unida = re.sub(r"\s*\n\s*", " ", linha_unida).strip()
            if linha_unida:
                paragrafos.append(linha_unida)
        return paragrafos


class ExtratorTextoSimples(IExtratorTexto):
    """[ConcreteProduct] Extrai parágrafos a partir de texto simples (text/plain ou Markdown)."""

    @property
    def formato(self) -> str:
        return "text/plain"

    def extrair(self, conteudo_bruto: str) -> List[str]:
        texto_normalizado = conteudo_bruto.replace("\r\n", "\n")
        blocos = re.split(r"\n\s*\n", texto_normalizado)
        return [re.sub(r"\s+", " ", b).strip() for b in blocos if b.strip()]


# =====================================================================
# 2. CREATOR & CONCRETE CREATORS (Hierarquia Factory Method - GoF p. 108)
# =====================================================================

class CriadorExtrator(ABC):
    """
    [Creator] Declara o Factory Method `criar_extrator()` que devolve um objeto
    do tipo `IExtratorTexto` (Product).
    """

    @abstractmethod
    def criar_extrator(self) -> IExtratorTexto:
        """[Factory Method] As subclasses decidem qual a classe concreta a instanciar."""
        pass

    def processar_recurso(self, conteudo_bruto: str) -> List[str]:
        """
        Operação do Creator que invoca o Factory Method para obter o Product
        sem depender da classe concreta (Gamma et al., 1995, p. 108).
        """
        extrator = self.criar_extrator()
        return extrator.extrair(conteudo_bruto)


class CriadorExtratorHTML(CriadorExtrator):
    """[ConcreteCreator] Redefine o factory method para instanciar ExtratorHTML."""

    def criar_extrator(self) -> IExtratorTexto:
        return ExtratorHTML()


class CriadorExtratorPDF(CriadorExtrator):
    """[ConcreteCreator] Redefine o factory method para instanciar ExtratorPDF."""

    def criar_extrator(self) -> IExtratorTexto:
        return ExtratorPDF()


class CriadorExtratorTextoSimples(CriadorExtrator):
    """[ConcreteCreator] Redefine o factory method para instanciar ExtratorTextoSimples."""

    def criar_extrator(self) -> IExtratorTexto:
        return ExtratorTextoSimples()


# =====================================================================
# 3. PARAMETERIZED FACTORY METHOD / REGISTO DE CRIADORES (GoF pp. 110-112)
# =====================================================================

class FabricaExtratores:
    """
    Implementa a variante parametrizada do Factory Method com registo dinâmico de
    ConcreteCreators (Gamma et al., 1995, pp. 110-112).
    Permite associar novos formatos (MIME types ou extensões de URL) a novos
    ConcreteCreators sem modificar o Gestor de Conteúdos (Open/Closed Principle).
    """

    _registo_criadores: Dict[str, Type[CriadorExtrator]] = {
        "html": CriadorExtratorHTML,
        "htm": CriadorExtratorHTML,
        "text/html": CriadorExtratorHTML,
        "pdf": CriadorExtratorPDF,
        "application/pdf": CriadorExtratorPDF,
        "txt": CriadorExtratorTextoSimples,
        "md": CriadorExtratorTextoSimples,
        "text/plain": CriadorExtratorTextoSimples,
    }

    @classmethod
    def registar_criador(cls, chave_formato: str, criador_cls: Type[CriadorExtrator]) -> None:
        """Permite registar novos ConcreteCreators em tempo de execução sem alterar código existente."""
        cls._registo_criadores[chave_formato.lower().strip()] = criador_cls

    @classmethod
    def obter_criador(cls, url_recurso: str = "", mime_type: str = "") -> CriadorExtrator:
        """
        Determina a chave de formato a partir do MIME type ou da extensão do URL
        e instancia o ConcreteCreator correspondente.
        """
        chave = ""
        if mime_type:
            chave = mime_type.split(";")[0].strip().lower()

        if chave not in cls._registo_criadores and url_recurso:
            caminho_sem_query = url_recurso.split("?")[0].split("#")[0].lower()
            if "." in caminho_sem_query.rsplit("/", 1)[-1]:
                extensao = caminho_sem_query.rsplit(".", 1)[-1]
                chave = extensao

        criador_cls = cls._registo_criadores.get(chave, CriadorExtratorHTML)
        return criador_cls()

    @classmethod
    def criar_extrator(cls, url_recurso: str = "", mime_type: str = "") -> IExtratorTexto:
        """Atalho que delega no ConcreteCreator selecionado a criação do Product (`IExtratorTexto`)."""
        criador = cls.obter_criador(url_recurso=url_recurso, mime_type=mime_type)
        return criador.criar_extrator()
