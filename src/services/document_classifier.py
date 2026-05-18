from src.models.document import Documento, TipoDocumento
from src.utils.text_utils import score_palavras_chave

_PALAVRAS_HOLERITE = [
    "holerite", "contracheque", "contra-cheque", "folha de pagamento",
    "salário base", "salario base", "vencimento", "desconto inss",
    "fgts", "vale transporte", "vale alimentação", "competência",
    "empresa", "admissão", "cargo",
]

_PALAVRAS_CNIS = [
    "cnis", "cadastro nacional de informações sociais",
    "previdência social", "inss", "nit", "pis", "pasep",
    "vínculos empregatícios", "vínculos", "empregador",
    "data de admissão", "remuneração",
]

_PALAVRAS_IRPF = [
    "declaração de ajuste anual", "imposto de renda", "irpf",
    "receita federal", "rendimentos tributáveis", "bens e direitos",
    "dívidas e ônus", "dependentes", "deduções",
    "ano-calendário", "cpf do declarante",
]

_PALAVRAS_BENS = [
    "declaração de bens", "patrimônio", "imóvel", "veículo",
    "bem imóvel", "bem móvel", "matrícula", "renavam",
    "placa", "financiamento", "valor venal",
]

_LIMIARES = {
    TipoDocumento.HOLERITE: 0.15,
    TipoDocumento.CNIS: 0.15,
    TipoDocumento.IRPF: 0.15,
    TipoDocumento.DECLARACAO_BENS: 0.20,
}


def classificar_documento(doc: Documento) -> Documento:
    texto = doc.texto_extraido
    scores = {
        TipoDocumento.HOLERITE: score_palavras_chave(texto, _PALAVRAS_HOLERITE),
        TipoDocumento.CNIS: score_palavras_chave(texto, _PALAVRAS_CNIS),
        TipoDocumento.IRPF: score_palavras_chave(texto, _PALAVRAS_IRPF),
        TipoDocumento.DECLARACAO_BENS: score_palavras_chave(texto, _PALAVRAS_BENS),
    }

    melhor_tipo = max(scores, key=scores.get)
    melhor_score = scores[melhor_tipo]
    limiar = _LIMIARES.get(melhor_tipo, 0.15)

    if melhor_score >= limiar:
        doc.tipo = melhor_tipo
        doc.confianca_classificacao = round(melhor_score, 3)
    else:
        doc.tipo = TipoDocumento.DESCONHECIDO
        doc.confianca_classificacao = melhor_score

    return doc
