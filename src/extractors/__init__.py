from .holerite_extractor import HoleriteExtractor
from .cnis_extractor import CnisExtractor
from .irpf_extractor import IrpfExtractor
from .bens_extractor import BensExtractor
from src.models.document import TipoDocumento
from src.models.document import Documento
from src.models.extraction import DadosExtraidos


_EXTRATORES = {
    TipoDocumento.HOLERITE: HoleriteExtractor(),
    TipoDocumento.CNIS: CnisExtractor(),
    TipoDocumento.IRPF: IrpfExtractor(),
    TipoDocumento.DECLARACAO_BENS: BensExtractor(),
}


def extrair_dados(doc: Documento) -> DadosExtraidos | None:
    extrator = _EXTRATORES.get(doc.tipo)
    if extrator is None:
        return None
    return extrator.extrair(doc)
