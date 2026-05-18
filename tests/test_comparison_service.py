import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from src.models.questionnaire import Questionario, MembroFamiliar, PatrimonioDeclarado, DadosAluno
from src.models.extraction import DadosExtraidos
from src.models.document import TipoDocumento
from src.models.divergence import Severidade
from src.rules.renda_rules import verificar_renda
from src.rules.vinculo_rules import verificar_vinculo
from src.rules.patrimonio_rules import verificar_patrimonio
from src.rules.documentos_rules import verificar_cpfs, verificar_documento_desconhecido


def _questionario_basico() -> Questionario:
    return Questionario(
        aluno=DadosAluno(nome="Pedro Silva", cpf="00000000000"),
        grupo_familiar=[
            MembroFamiliar(
                nome="João Silva",
                cpf="11111111111",
                parentesco="Pai",
                renda_mensal_declarada=2500.0,
                possui_vinculo_emprego=True,
            ),
            MembroFamiliar(
                nome="Maria Silva",
                cpf="22222222222",
                parentesco="Mãe",
                renda_mensal_declarada=1800.0,
                possui_vinculo_emprego=False,
            ),
        ],
        patrimonio_declarado=PatrimonioDeclarado(
            possui_imovel=False,
            possui_veiculo=True,
            valor_total_declarado=30000.0,
        ),
    )


class TestVerificarRenda:
    def test_divergencia_renda_acima_limiar(self):
        q = _questionario_basico()
        dados = DadosExtraidos(
            tipo_documento=TipoDocumento.HOLERITE,
            nome_arquivo="holerite.pdf",
            renda_mensal=3200.0,
            trechos_evidencia={"renda_mensal": "Salário base R$ 3.200,00"},
        )
        divs = verificar_renda(dados, q)
        assert len(divs) >= 1
        assert divs[0].campo == "renda_mensal"
        assert divs[0].severidade in (Severidade.MEDIA, Severidade.ALTA)

    def test_sem_divergencia_dentro_limiar(self):
        q = _questionario_basico()
        dados = DadosExtraidos(
            tipo_documento=TipoDocumento.HOLERITE,
            nome_arquivo="holerite.pdf",
            renda_mensal=2600.0,
        )
        divs = verificar_renda(dados, q)
        assert len(divs) == 0

    def test_sem_renda_extraida(self):
        q = _questionario_basico()
        dados = DadosExtraidos(
            tipo_documento=TipoDocumento.HOLERITE,
            nome_arquivo="holerite.pdf",
        )
        divs = verificar_renda(dados, q)
        assert len(divs) == 0

    def test_divergencia_critica_acima_30pct(self):
        q = _questionario_basico()
        dados = DadosExtraidos(
            tipo_documento=TipoDocumento.HOLERITE,
            nome_arquivo="holerite.pdf",
            renda_mensal=4000.0,
        )
        divs = verificar_renda(dados, q)
        assert len(divs) >= 1
        assert divs[0].severidade == Severidade.ALTA


class TestVerificarVinculo:
    def test_divergencia_vinculo_nao_declarado(self):
        q = _questionario_basico()
        dados = DadosExtraidos(
            tipo_documento=TipoDocumento.CNIS,
            nome_arquivo="cnis.pdf",
            possui_vinculo_ativo=True,
            cpfs_encontrados=["22222222222"],
            trechos_evidencia={"vinculo_ativo": "vínculo ativo identificado"},
        )
        divs = verificar_vinculo(dados, q)
        assert len(divs) >= 1
        assert divs[0].severidade == Severidade.ALTA

    def test_sem_divergencia_quando_declarou_vinculo(self):
        q = _questionario_basico()
        dados = DadosExtraidos(
            tipo_documento=TipoDocumento.CNIS,
            nome_arquivo="cnis.pdf",
            possui_vinculo_ativo=True,
            cpfs_encontrados=["11111111111"],
        )
        divs = verificar_vinculo(dados, q)
        assert len(divs) == 0

    def test_sem_divergencia_sem_vinculo_ativo(self):
        q = _questionario_basico()
        dados = DadosExtraidos(
            tipo_documento=TipoDocumento.CNIS,
            nome_arquivo="cnis.pdf",
            possui_vinculo_ativo=False,
        )
        divs = verificar_vinculo(dados, q)
        assert len(divs) == 0


class TestVerificarPatrimonio:
    def test_divergencia_imovel_nao_declarado(self):
        q = _questionario_basico()
        dados = DadosExtraidos(
            tipo_documento=TipoDocumento.IRPF,
            nome_arquivo="irpf.pdf",
            possui_imovel=True,
            trechos_evidencia={"imovel": "Apartamento rua das flores"},
        )
        divs = verificar_patrimonio(dados, q)
        imovel_divs = [d for d in divs if d.campo == "possui_imovel"]
        assert len(imovel_divs) >= 1
        assert imovel_divs[0].severidade == Severidade.ALTA

    def test_sem_divergencia_imovel_declarado(self):
        q = Questionario(
            aluno=DadosAluno(nome="Ana", cpf="33333333333"),
            grupo_familiar=[],
            patrimonio_declarado=PatrimonioDeclarado(possui_imovel=True),
        )
        dados = DadosExtraidos(
            tipo_documento=TipoDocumento.IRPF,
            nome_arquivo="irpf.pdf",
            possui_imovel=True,
        )
        divs = verificar_patrimonio(dados, q)
        assert len([d for d in divs if d.campo == "possui_imovel"]) == 0

    def test_divergencia_veiculo_nao_declarado(self):
        q = Questionario(
            aluno=DadosAluno(nome="Carlos", cpf="44444444444"),
            grupo_familiar=[],
            patrimonio_declarado=PatrimonioDeclarado(possui_veiculo=False),
        )
        dados = DadosExtraidos(
            tipo_documento=TipoDocumento.DECLARACAO_BENS,
            nome_arquivo="bens.pdf",
            possui_veiculo=True,
        )
        divs = verificar_patrimonio(dados, q)
        veiculo_divs = [d for d in divs if d.campo == "possui_veiculo"]
        assert len(veiculo_divs) >= 1
        assert veiculo_divs[0].severidade == Severidade.MEDIA


class TestVerificarCpfs:
    def test_cpf_fora_do_grupo_gera_critica(self):
        q = _questionario_basico()
        dados = DadosExtraidos(
            tipo_documento=TipoDocumento.HOLERITE,
            nome_arquivo="holerite.pdf",
            cpfs_encontrados=["99999999999"],
        )
        divs = verificar_cpfs(dados, q)
        assert len(divs) >= 1
        assert divs[0].severidade == Severidade.CRITICA

    def test_cpf_do_grupo_nao_gera_divergencia(self):
        q = _questionario_basico()
        dados = DadosExtraidos(
            tipo_documento=TipoDocumento.HOLERITE,
            nome_arquivo="holerite.pdf",
            cpfs_encontrados=["11111111111"],
        )
        divs = verificar_cpfs(dados, q)
        assert len(divs) == 0

    def test_sem_cpfs_extraidos(self):
        q = _questionario_basico()
        dados = DadosExtraidos(
            tipo_documento=TipoDocumento.HOLERITE,
            nome_arquivo="holerite.pdf",
            cpfs_encontrados=[],
        )
        divs = verificar_cpfs(dados, q)
        assert len(divs) == 0


class TestDocumentoDesconhecido:
    def test_desconhecido_gera_alerta_baixa(self):
        q = _questionario_basico()
        divs = verificar_documento_desconhecido(TipoDocumento.DESCONHECIDO, "arquivo.pdf", q)
        assert len(divs) == 1
        assert divs[0].severidade == Severidade.BAIXA

    def test_tipo_conhecido_nao_gera_alerta(self):
        q = _questionario_basico()
        divs = verificar_documento_desconhecido(TipoDocumento.HOLERITE, "arquivo.pdf", q)
        assert len(divs) == 0
