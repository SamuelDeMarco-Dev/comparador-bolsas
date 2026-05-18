from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class TipoDocumento(str, Enum):
    HOLERITE = "HOLERITE"
    CNIS = "CNIS"
    IRPF = "IRPF"
    DECLARACAO_BENS = "DECLARACAO_BENS"
    DESCONHECIDO = "DESCONHECIDO"


class Documento(BaseModel):
    nome_arquivo: str
    caminho: str
    tipo: TipoDocumento = TipoDocumento.DESCONHECIDO
    texto_extraido: str = ""
    paginas: int = 0
    confianca_classificacao: float = 0.0
    erro_extracao: Optional[str] = None
