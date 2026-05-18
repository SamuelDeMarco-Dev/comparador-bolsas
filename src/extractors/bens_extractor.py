import re
from src.models.document import Documento, TipoDocumento
from src.models.extraction import DadosExtraidos
from src.utils.money_utils import extrair_valores_monetarios
from src.utils.cpf_utils import extrair_cpfs
from src.utils.text_utils import normalizar_texto, extrair_trecho
from .base_extractor import BaseExtractor

_PALAVRAS_IMOVEL = ["imóvel", "imovel", "casa", "apartamento", "terreno", "propriedade", "matrícula"]
_PALAVRAS_VEICULO = ["veículo", "veiculo", "automóvel", "automovel", "renavam", "placa", "carro", "moto"]


class BensExtractor(BaseExtractor):
    def extrair(self, doc: Documento) -> DadosExtraidos:
        texto = doc.texto_extraido
        texto_norm = normalizar_texto(texto)

        resultado = DadosExtraidos(
            tipo_documento=TipoDocumento.DECLARACAO_BENS,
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

        valores = extrair_valores_monetarios(texto)
        valores_relevantes = [v for v, _ in valores if v > 1000]
        if valores_relevantes:
            resultado.valor_patrimonio = sum(valores_relevantes)
            resultado.trechos_evidencia["patrimonio"] = f"Total estimado: {resultado.valor_patrimonio}"

        nomes = re.findall(r'(?:declarante|titular|proprietário)[:\s]+([A-ZÀ-Ú][a-zA-ZÀ-ú\s]{5,50})', texto, re.IGNORECASE)
        resultado.nomes_encontrados = [n.strip() for n in nomes[:3]]

        return resultado
