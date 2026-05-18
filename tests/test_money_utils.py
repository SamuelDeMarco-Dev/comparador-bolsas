import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pytest
from src.utils.money_utils import normalizar_valor, formatar_brl, percentual_diferenca, extrair_valores_monetarios


class TestNormalizarValor:
    def test_formato_brl_com_ponto_e_virgula(self):
        assert normalizar_valor("3.200,00") == 3200.0

    def test_formato_simples_virgula(self):
        assert normalizar_valor("1500,00") == 1500.0

    def test_com_prefixo_rs(self):
        assert normalizar_valor("R$ 2.500,00") == 2500.0

    def test_valor_inteiro(self):
        assert normalizar_valor("1000") == 1000.0

    def test_string_vazia(self):
        assert normalizar_valor("") is None

    def test_texto_sem_numero(self):
        assert normalizar_valor("abc") is None

    def test_valor_com_espacos(self):
        assert normalizar_valor("  3.000,00  ") == 3000.0

    def test_valor_pequeno(self):
        assert normalizar_valor("150,50") == 150.5


class TestFormatarBrl:
    def test_formata_inteiro(self):
        assert formatar_brl(2500) == "R$ 2.500,00"

    def test_formata_com_centavos(self):
        assert formatar_brl(1234.56) == "R$ 1.234,56"

    def test_formata_zero(self):
        assert formatar_brl(0) == "R$ 0,00"


class TestPercentualDiferenca:
    def test_sem_diferenca(self):
        assert percentual_diferenca(2500, 2500) == 0.0

    def test_aumento_28_porcento(self):
        resultado = percentual_diferenca(2500, 3200)
        assert abs(resultado - 28.0) < 0.1

    def test_reducao(self):
        resultado = percentual_diferenca(3000, 2500)
        assert resultado < 0

    def test_declarado_zero(self):
        assert percentual_diferenca(0, 1000) == 100.0

    def test_ambos_zero(self):
        assert percentual_diferenca(0, 0) == 0.0


class TestExtrairValores:
    def test_extrai_valor_simples(self):
        texto = "Salário base R$ 3.200,00 referente ao mês"
        resultados = extrair_valores_monetarios(texto)
        valores = [v for v, _ in resultados]
        assert 3200.0 in valores

    def test_texto_sem_valor(self):
        assert extrair_valores_monetarios("sem nenhum valor aqui") == []

    def test_extrai_multiplos_valores(self):
        texto = "Salário R$ 2.500,00 e vale refeição R$ 400,00"
        resultados = extrair_valores_monetarios(texto)
        assert len(resultados) >= 1
