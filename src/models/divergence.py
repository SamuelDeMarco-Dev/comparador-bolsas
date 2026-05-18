from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum
from .document import TipoDocumento


class Severidade(str, Enum):
    BAIXA = "BAIXA"
    MEDIA = "MEDIA"
    ALTA = "ALTA"
    CRITICA = "CRITICA"


class StatusDivergencia(str, Enum):
    PENDENTE_REVISAO = "PENDENTE_REVISAO"
    CONFIRMADA = "CONFIRMADA"
    IGNORADA = "IGNORADA"
    FALSO_POSITIVO = "FALSO_POSITIVO"
    CORRIGIDA = "CORRIGIDA"


class Divergencia(BaseModel):
    campo: str
    pessoa: str
    valor_declarado: str
    valor_encontrado: str
    tipo_documento: TipoDocumento
    nome_documento: str
    pagina: int = 1
    trecho_evidencia: str = ""
    severidade: Severidade
    mensagem: str
    status: StatusDivergencia = StatusDivergencia.PENDENTE_REVISAO
