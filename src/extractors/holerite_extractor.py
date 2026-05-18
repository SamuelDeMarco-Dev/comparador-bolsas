import re
from src.models.document import Documento, TipoDocumento
from src.models.extraction import DadosExtraidos
from src.utils.money_utils import extrair_valores_monetarios
from src.utils.cpf_utils import extrair_cpfs
from src.utils.text_utils import extrair_trecho, normalizar_texto
from .base_extractor import BaseExtractor

_PALAVRAS_BRUTO = ["salário bruto", "salario bruto", "vencimento bruto", "total bruto", "total de vencimentos"]
_PALAVRAS_LIQUIDO = ["salário líquido", "salario liquido", "líquido a receber", "liquido a receber", "valor líquido"]
_PALAVRAS_VINCULO = ["admissão", "admissao", "data de admissão", "contrato", "empregado", "registro"]


class HoleriteExtractor(BaseExtractor):
    def extrair(self, doc: Documento) -> DadosExtraidos:
        texto = doc.texto_extraido
        texto_norm = normalizar_texto(texto)

        resultado = DadosExtraidos(
            tipo_documento=TipoDocumento.HOLERITE,
            nome_arquivo=doc.nome_arquivo,
        )

        resultado.cpfs_encontrados = extrair_cpfs(texto)
        resultado.possui_vinculo_ativo = any(p in texto_norm for p in _PALAVRAS_VINCULO)

        valores = extrair_valores_monetarios(texto)
        valores_filtrados = [(v, t) for v, t in valores if v > 300]

        renda_bruta = None
        trecho_bruto = ""
        for palavra in _PALAVRAS_BRUTO:
            trecho = extrair_trecho(texto, palavra, 100)
            if trecho:
                vs = extrair_valores_monetarios(trecho)
                if vs:
                    renda_bruta = vs[0][0]
                    trecho_bruto = trecho
                    break

        if renda_bruta is None and valores_filtrados:
            renda_bruta = max(v for v, _ in valores_filtrados)
            trecho_bruto = next(t for v, t in valores_filtrados if v == renda_bruta)

        if renda_bruta:
            resultado.renda_mensal = renda_bruta
            resultado.trechos_evidencia["renda_mensal"] = trecho_bruto[:300]

        competencia = re.search(r'competência[:\s]*(\d{2}/\d{4})', texto, re.IGNORECASE)
        if competencia:
            resultado.competencia = competencia.group(1)

        return resultado
