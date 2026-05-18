import re
from src.models.document import Documento, TipoDocumento
from src.models.extraction import DadosExtraidos
from src.utils.money_utils import extrair_valores_monetarios
from src.utils.cpf_utils import extrair_cpfs
from src.utils.text_utils import normalizar_texto, extrair_trecho
from .base_extractor import BaseExtractor

_PALAVRAS_VINCULO_ATIVO = [
    "vínculo ativo", "vinculo ativo", "data de saída: -", "sem data de saída",
    "empregado ativo", "ativo", "em aberto",
]
_PALAVRAS_REMUNERACAO = ["remuneração", "remuneracao", "salário de contribuição", "salario de contribuicao"]


class CnisExtractor(BaseExtractor):
    def extrair(self, doc: Documento) -> DadosExtraidos:
        texto = doc.texto_extraido
        texto_norm = normalizar_texto(texto)

        resultado = DadosExtraidos(
            tipo_documento=TipoDocumento.CNIS,
            nome_arquivo=doc.nome_arquivo,
        )

        resultado.cpfs_encontrados = extrair_cpfs(texto)

        vinculo_ativo = any(p in texto_norm for p in _PALAVRAS_VINCULO_ATIVO)
        resultado.possui_vinculo_ativo = vinculo_ativo

        if vinculo_ativo:
            resultado.trechos_evidencia["vinculo_ativo"] = extrair_trecho(
                texto, "ativo", 150
            )[:300]

        valores = extrair_valores_monetarios(texto)
        valores_filtrados = [(v, t) for v, t in valores if v > 100]

        if valores_filtrados:
            renda = max(v for v, _ in valores_filtrados)
            trecho = next(t for v, t in valores_filtrados if v == renda)
            resultado.renda_mensal = renda
            resultado.trechos_evidencia["renda_mensal"] = trecho[:300]

        nomes = re.findall(r'(?:nome|titular)[:\s]+([A-ZÀ-Ú][a-zA-ZÀ-ú\s]{5,50})', texto, re.IGNORECASE)
        resultado.nomes_encontrados = [n.strip() for n in nomes[:3]]

        return resultado
