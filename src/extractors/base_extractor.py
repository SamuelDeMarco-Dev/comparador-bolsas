from abc import ABC, abstractmethod
from src.models.document import Documento
from src.models.extraction import DadosExtraidos


class BaseExtractor(ABC):
    @abstractmethod
    def extrair(self, doc: Documento) -> DadosExtraidos:
        ...
