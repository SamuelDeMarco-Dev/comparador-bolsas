from src.models.questionnaire import Questionario
from src.models.document import Documento, TipoDocumento
from src.models.extraction import DadosExtraidos
from src.models.divergence import Divergencia
from src.rules import (
    verificar_renda,
    verificar_vinculo,
    verificar_patrimonio,
    verificar_cpfs,
    verificar_documento_desconhecido,
)
from src.extractors import extrair_dados
from src.services.document_classifier import classificar_documento
from src.services.pdf_text_service import processar_documento


def processar_analise(
    questionario: Questionario,
    documentos: list[Documento],
) -> tuple[list[Documento], list[DadosExtraidos], list[Divergencia]]:
    """
    Orquestra o pipeline completo: classifica, extrai e compara.
    Retorna (documentos_classificados, dados_extraidos, divergencias).
    """
    docs_classificados = [classificar_documento(doc) for doc in documentos]

    dados_list: list[DadosExtraidos] = []
    divergencias: list[Divergencia] = []

    for doc in docs_classificados:
        if doc.tipo == TipoDocumento.DESCONHECIDO:
            divs = verificar_documento_desconhecido(doc.tipo, doc.nome_arquivo, questionario)
            divergencias.extend(divs)
            continue

        dados = extrair_dados(doc)
        if dados is None:
            continue

        dados_list.append(dados)
        divergencias.extend(verificar_renda(dados, questionario))
        divergencias.extend(verificar_vinculo(dados, questionario))
        divergencias.extend(verificar_patrimonio(dados, questionario))
        divergencias.extend(verificar_cpfs(dados, questionario))

    return docs_classificados, dados_list, divergencias
