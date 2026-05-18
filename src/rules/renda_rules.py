from src.models.questionnaire import Questionario, MembroFamiliar
from src.models.extraction import DadosExtraidos
from src.models.divergence import Divergencia, Severidade, StatusDivergencia
from src.utils.money_utils import formatar_brl, percentual_diferenca
from src.utils.cpf_utils import normalizar_cpf
from src.config import LIMIAR_RENDA_PERCENTUAL, LIMIAR_RENDA_ABSOLUTO


def verificar_renda(
    dados: DadosExtraidos,
    questionario: Questionario,
) -> list[Divergencia]:
    divergencias = []

    if dados.renda_mensal is None:
        return divergencias

    cpfs_no_doc = [normalizar_cpf(c) for c in dados.cpfs_encontrados]

    membros_alvo: list[MembroFamiliar] = []
    for membro in questionario.grupo_familiar:
        if not membro.cpf:
            continue
        if normalizar_cpf(membro.cpf) in cpfs_no_doc or not cpfs_no_doc:
            membros_alvo.append(membro)

    if not membros_alvo and questionario.grupo_familiar:
        membros_alvo = questionario.grupo_familiar

    for membro in membros_alvo:
        declarado = membro.renda_mensal_declarada
        encontrado = dados.renda_mensal
        pct = percentual_diferenca(declarado, encontrado)
        diff_abs = abs(encontrado - declarado)

        if pct > LIMIAR_RENDA_PERCENTUAL and diff_abs > LIMIAR_RENDA_ABSOLUTO:
            severidade = Severidade.ALTA if pct > 30 else Severidade.MEDIA
            divergencias.append(
                Divergencia(
                    campo="renda_mensal",
                    pessoa=membro.nome,
                    valor_declarado=formatar_brl(declarado),
                    valor_encontrado=formatar_brl(encontrado),
                    tipo_documento=dados.tipo_documento,
                    nome_documento=dados.nome_arquivo,
                    trecho_evidencia=dados.trechos_evidencia.get("renda_mensal", ""),
                    severidade=severidade,
                    mensagem=(
                        f"A renda encontrada no documento é {pct:.1f}% superior "
                        f"à renda declarada no questionário."
                    ),
                    status=StatusDivergencia.PENDENTE_REVISAO,
                )
            )
            break

    return divergencias
