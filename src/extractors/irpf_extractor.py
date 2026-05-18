import re
from src.models.document import Documento, TipoDocumento
from src.models.extraction import DadosExtraidos
from src.utils.money_utils import extrair_valores_monetarios
from src.utils.cpf_utils import extrair_cpfs
from src.utils.text_utils import normalizar_texto, extrair_trecho
from .base_extractor import BaseExtractor

_PALAVRAS_IMOVEL = ["imóvel", "imovel", "apartamento", "casa", "terreno", "edificação", "edificacao", "bem imóvel"]
_PALAVRAS_VEICULO = ["veículo", "veiculo", "automóvel", "automovel", "carro", "motocicleta", "caminhão", "caminhao"]
_PALAVRAS_RENDA = ["rendimentos tributáveis", "rendimentos tributaveis", "total de rendimentos", "renda tributável"]


class IrpfExtractor(BaseExtractor):
    def extrair(self, doc: Documento) -> DadosExtraidos:
        texto = doc.texto_extraido
        texto_norm = normalizar_texto(texto)

        resultado = DadosExtraidos(
            tipo_documento=TipoDocumento.IRPF,
            nome_arquivo=doc.nome_arquivo,
        )

        resultado.cpfs_encontrados = extrair_cpfs(texto)

        possui_imovel = any(p in texto_norm for p in _PALAVRAS_IMOVEL)
        possui_veiculo = any(p in texto_norm for p in _PALAVRAS_VEICULO)
        resultado.possui_imovel = possui_imovel
        resultado.possui_veiculo = possui_veiculo

        if possui_imovel:
            resultado.trechos_evidencia["imovel"] = extrair_trecho(texto, "imóvel", 150)[:300]
        if possui_veiculo:
            resultado.trechos_evidencia["veiculo"] = extrair_trecho(texto, "veículo", 150)[:300]

        for palavra in _PALAVRAS_RENDA:
            trecho = extrair_trecho(texto, palavra, 150)
            if trecho:
                vs = extrair_valores_monetarios(trecho)
                if vs:
                    resultado.renda_anual = vs[0][0]
                    resultado.renda_mensal = round(vs[0][0] / 12, 2)
                    resultado.trechos_evidencia["renda_anual"] = trecho[:300]
                    break

        ano = re.search(r'ano[- ]calendário[:\s]*(\d{4})', texto, re.IGNORECASE)
        if ano:
            resultado.competencia = ano.group(1)

        valores_bens = extrair_valores_monetarios(texto)
        if valores_bens:
            resultado.valor_patrimonio = max(v for v, _ in valores_bens if v > 1000) if any(v > 1000 for v, _ in valores_bens) else None

        return resultado
