from pydantic import BaseModel
from typing import Optional
from .document import TipoDocumento


class DadosExtraidos(BaseModel):
    tipo_documento: TipoDocumento
    nome_arquivo: str
    cpfs_encontrados: list[str] = []
    nomes_encontrados: list[str] = []
    renda_mensal: Optional[float] = None
    renda_anual: Optional[float] = None
    possui_imovel: Optional[bool] = None
    possui_veiculo: Optional[bool] = None
    valor_patrimonio: Optional[float] = None
    possui_vinculo_ativo: Optional[bool] = None
    competencia: Optional[str] = None
    trechos_evidencia: dict[str, str] = {}
