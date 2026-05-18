from src.models.questionnaire import Questionario
from src.models.extraction import DadosExtraidos
from src.models.document import TipoDocumento
from src.models.divergence import Divergencia, Severidade, StatusDivergencia
from src.utils.cpf_utils import normalizar_cpf, cpf_pertence_ao_grupo


def verificar_cpfs(
    dados: DadosExtraidos,
    questionario: Questionario,
) -> list[Divergencia]:
    divergencias = []
    cpfs_validos = questionario.cpfs_validos()

    for cpf in dados.cpfs_encontrados:
        if not cpf_pertence_ao_grupo(cpf, cpfs_validos):
            divergencias.append(
                Divergencia(
                    campo="cpf_documento",
                    pessoa=questionario.aluno.nome,
                    valor_declarado=f"CPFs do grupo: {', '.join(cpfs_validos) or 'nenhum'}",
                    valor_encontrado=f"CPF encontrado: {cpf}",
                    tipo_documento=dados.tipo_documento,
                    nome_documento=dados.nome_arquivo,
                    trecho_evidencia=f"CPF {cpf} encontrado no documento não pertence ao aluno nem ao grupo familiar.",
                    severidade=Severidade.CRITICA,
                    mensagem=(
                        f"O CPF {cpf} encontrado no documento não corresponde "
                        "ao aluno nem a nenhum membro do grupo familiar declarado."
                    ),
                    status=StatusDivergencia.PENDENTE_REVISAO,
                )
            )

    return divergencias


def verificar_documento_desconhecido(
    dados_tipo: TipoDocumento,
    nome_arquivo: str,
    questionario: Questionario,
) -> list[Divergencia]:
    if dados_tipo != TipoDocumento.DESCONHECIDO:
        return []
    return [
        Divergencia(
            campo="tipo_documento",
            pessoa=questionario.aluno.nome,
            valor_declarado="Tipo identificável",
            valor_encontrado="DESCONHECIDO",
            tipo_documento=TipoDocumento.DESCONHECIDO,
            nome_documento=nome_arquivo,
            trecho_evidencia="",
            severidade=Severidade.BAIXA,
            mensagem=(
                "O documento não pôde ser classificado automaticamente. "
                "Revisar manualmente para identificar o tipo e conteúdo."
            ),
            status=StatusDivergencia.PENDENTE_REVISAO,
        )
    ]
