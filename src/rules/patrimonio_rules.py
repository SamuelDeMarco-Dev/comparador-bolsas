from src.models.questionnaire import Questionario
from src.models.extraction import DadosExtraidos
from src.models.divergence import Divergencia, Severidade, StatusDivergencia


def verificar_patrimonio(
    dados: DadosExtraidos,
    questionario: Questionario,
) -> list[Divergencia]:
    divergencias = []
    patrimonio = questionario.patrimonio_declarado

    if dados.possui_imovel is True and not patrimonio.possui_imovel:
        divergencias.append(
            Divergencia(
                campo="possui_imovel",
                pessoa=questionario.aluno.nome,
                valor_declarado="Não possui imóvel",
                valor_encontrado="Imóvel identificado no documento",
                tipo_documento=dados.tipo_documento,
                nome_documento=dados.nome_arquivo,
                trecho_evidencia=dados.trechos_evidencia.get("imovel", ""),
                severidade=Severidade.ALTA,
                mensagem=(
                    "O questionário informa que não há imóvel declarado, "
                    "mas o documento indica a existência de bem imóvel."
                ),
                status=StatusDivergencia.PENDENTE_REVISAO,
            )
        )

    if dados.possui_veiculo is True and not patrimonio.possui_veiculo:
        divergencias.append(
            Divergencia(
                campo="possui_veiculo",
                pessoa=questionario.aluno.nome,
                valor_declarado="Não possui veículo",
                valor_encontrado="Veículo identificado no documento",
                tipo_documento=dados.tipo_documento,
                nome_documento=dados.nome_arquivo,
                trecho_evidencia=dados.trechos_evidencia.get("veiculo", ""),
                severidade=Severidade.MEDIA,
                mensagem=(
                    "O questionário informa que não há veículo declarado, "
                    "mas o documento indica a existência de veículo."
                ),
                status=StatusDivergencia.PENDENTE_REVISAO,
            )
        )

    return divergencias
