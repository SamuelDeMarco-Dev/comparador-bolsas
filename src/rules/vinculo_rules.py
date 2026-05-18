from src.models.questionnaire import Questionario
from src.models.extraction import DadosExtraidos
from src.models.divergence import Divergencia, Severidade, StatusDivergencia
from src.utils.cpf_utils import normalizar_cpf


def verificar_vinculo(
    dados: DadosExtraidos,
    questionario: Questionario,
) -> list[Divergencia]:
    divergencias = []

    if dados.possui_vinculo_ativo is None:
        return divergencias

    cpfs_no_doc = {normalizar_cpf(c) for c in dados.cpfs_encontrados}

    membros_sem_vinculo = [
        m for m in questionario.grupo_familiar
        if not m.possui_vinculo_emprego
        and m.cpf
        and (normalizar_cpf(m.cpf) in cpfs_no_doc or not cpfs_no_doc)
    ]

    if dados.possui_vinculo_ativo and membros_sem_vinculo:
        for membro in membros_sem_vinculo:
            divergencias.append(
                Divergencia(
                    campo="vinculo_empregaticio",
                    pessoa=membro.nome,
                    valor_declarado="Não possui vínculo empregatício",
                    valor_encontrado="Vínculo ativo identificado no documento",
                    tipo_documento=dados.tipo_documento,
                    nome_documento=dados.nome_arquivo,
                    trecho_evidencia=dados.trechos_evidencia.get("vinculo_ativo", ""),
                    severidade=Severidade.ALTA,
                    mensagem=(
                        "O questionário informa que a pessoa não possui vínculo empregatício, "
                        "mas o documento indica vínculo ativo."
                    ),
                    status=StatusDivergencia.PENDENTE_REVISAO,
                )
            )

    return divergencias
