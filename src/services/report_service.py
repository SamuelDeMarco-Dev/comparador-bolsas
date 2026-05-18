import json
from datetime import datetime
from src.models.questionnaire import Questionario
from src.models.document import Documento
from src.models.extraction import DadosExtraidos
from src.models.divergence import Divergencia


def gerar_relatorio_json(
    questionario: Questionario,
    documentos: list[Documento],
    dados_extraidos: list[DadosExtraidos],
    divergencias: list[Divergencia],
) -> str:
    relatorio = {
        "gerado_em": datetime.now().isoformat(),
        "aluno": questionario.aluno.model_dump(),
        "grupo_familiar": [m.model_dump() for m in questionario.grupo_familiar],
        "patrimonio_declarado": questionario.patrimonio_declarado.model_dump(),
        "documentos_analisados": [
            {
                "nome": d.nome_arquivo,
                "tipo": d.tipo,
                "paginas": d.paginas,
                "confianca_classificacao": d.confianca_classificacao,
                "erro": d.erro_extracao,
            }
            for d in documentos
        ],
        "dados_extraidos": [d.model_dump() for d in dados_extraidos],
        "divergencias": [div.model_dump() for div in divergencias],
        "resumo": {
            "total_documentos": len(documentos),
            "total_divergencias": len(divergencias),
            "divergencias_criticas": sum(1 for d in divergencias if d.severidade == "CRITICA"),
            "divergencias_altas": sum(1 for d in divergencias if d.severidade == "ALTA"),
            "divergencias_medias": sum(1 for d in divergencias if d.severidade == "MEDIA"),
            "divergencias_baixas": sum(1 for d in divergencias if d.severidade == "BAIXA"),
        },
    }
    return json.dumps(relatorio, ensure_ascii=False, indent=2, default=str)
