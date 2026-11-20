from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any


@dataclass
class Paragrafo:
    """Representa um parágrafo segmentado com ID determinístico e hot phrases detetadas."""
    id: str
    indice: int
    texto: str
    hot_phrases_presentes: List[str] = field(default_factory=list)


@dataclass
class DocumentoSegmentado:
    """Objeto de domínio produzido pelo Gestor de Conteúdos a partir do recurso externo."""
    activity_id: str
    url_origem: str
    formato_detetado: str
    paragrafos: List[Paragrafo] = field(default_factory=list)
    hot_phrases_configuradas: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
