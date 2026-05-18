import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from src.models.document import Documento, TipoDocumento
from src.services.document_classifier import classificar_documento


def _doc(texto: str, nome: str = "test.pdf") -> Documento:
    return Documento(nome_arquivo=nome, caminho="/tmp/test.pdf", texto_extraido=texto)


class TestClassificadorDocumentos:
    def test_classifica_holerite(self):
        texto = (
            "HOLERITE - Folha de Pagamento\n"
            "Empresa: ABC Ltda\nCompetência: 04/2026\n"
            "Salário base R$ 3.200,00\nDesconto INSS R$ 320,00\n"
            "FGTS R$ 256,00\nAdmissão: 01/03/2020\nCargo: Analista"
        )
        doc = classificar_documento(_doc(texto))
        assert doc.tipo == TipoDocumento.HOLERITE

    def test_classifica_cnis(self):
        texto = (
            "CNIS - Cadastro Nacional de Informações Sociais\n"
            "Previdência Social - INSS\nNIT: 123456789\nPIS: 987654321\n"
            "Vínculos empregatícios\nEmpregador: XYZ Corp\n"
            "Data de admissão: 01/06/2022\nRemuneração: R$ 2.800,00\n"
            "Vínculo ativo"
        )
        doc = classificar_documento(_doc(texto))
        assert doc.tipo == TipoDocumento.CNIS

    def test_classifica_irpf(self):
        texto = (
            "Declaração de Ajuste Anual - Imposto de Renda\n"
            "Receita Federal do Brasil\nAno-calendário: 2025\n"
            "Rendimentos tributáveis: R$ 42.000,00\n"
            "Bens e direitos\nDívidas e ônus\nDependentes\nDeduções"
        )
        doc = classificar_documento(_doc(texto))
        assert doc.tipo == TipoDocumento.IRPF

    def test_classifica_declaracao_bens(self):
        texto = (
            "Declaração de Bens e Valores\n"
            "Patrimônio declarado\nBem imóvel: Apartamento\n"
            "Matrícula: 12345\nValor venal: R$ 250.000,00\n"
            "Veículo: Automóvel\nRENAVAM: 98765\nPlaca: ABC1234"
        )
        doc = classificar_documento(_doc(texto))
        assert doc.tipo == TipoDocumento.DECLARACAO_BENS

    def test_desconhecido_para_texto_generico(self):
        texto = "Lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor."
        doc = classificar_documento(_doc(texto))
        assert doc.tipo == TipoDocumento.DESCONHECIDO

    def test_confianca_positiva_para_holerite(self):
        texto = "HOLERITE folha de pagamento salário base FGTS INSS vencimento admissão empresa cargo"
        doc = classificar_documento(_doc(texto))
        assert doc.confianca_classificacao > 0
