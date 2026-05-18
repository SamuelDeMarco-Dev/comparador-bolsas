# Comparador de Documentos — Bolsas

Sistema local de apoio à análise e correção de cadastros socioeconômicos de alunos. Identifica possíveis divergências entre os dados declarados no questionário socioeconômico e os documentos anexados (holerites, CNIS, IRPF, declarações de bens).

> **Atenção:** Este sistema é uma ferramenta de apoio à revisão humana. Não toma decisões automáticas sobre concessão de bolsas. Todas as divergências devem ser analisadas por um servidor responsável. Todo processamento ocorre localmente — nenhum documento é enviado para servidores externos.

---

## Requisitos

- Python 3.11 ou superior
- pip

### Dependência externa (opcional — para OCR futuro)

- Tesseract OCR: https://github.com/UB-Mannheim/tesseract/wiki  
  Necessário apenas se desejar habilitar OCR para PDFs escaneados.

---

## Instalação

```bash
# Clone ou extraia o projeto
cd comparador-bolsas

# (Recomendado) Crie um ambiente virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

# Instale as dependências
pip install -r requirements.txt
```

---

## Execução

```bash
streamlit run app.py
```

O navegador abrirá automaticamente em `http://localhost:8501`.

---

## Execução dos Testes

```bash
python -m pytest tests/ -v
```

---

## Como usar

1. **Carregue o questionário socioeconômico** em formato JSON (use "Carregar exemplo" para testar com dados de amostra).
2. **Carregue os documentos PDF** do aluno/família (holerites, CNIS, IRPF, declarações).
3. Clique em **"Processar Análise"**.
4. Visualize:
   - Dados do aluno e grupo familiar
   - Documentos identificados e tipo classificado
   - Dados extraídos de cada documento
   - Divergências encontradas com evidência textual
5. **Baixe o relatório JSON** para registro ou encaminhamento.

---

## Formato do Questionário JSON

```json
{
  "aluno": {
    "nome": "Pedro Silva",
    "cpf": "000.000.000-00"
  },
  "grupo_familiar": [
    {
      "nome": "João Silva",
      "cpf": "111.111.111-11",
      "parentesco": "Pai",
      "renda_mensal_declarada": 2500.00,
      "possui_vinculo_emprego": true
    }
  ],
  "patrimonio_declarado": {
    "possui_imovel": false,
    "possui_veiculo": true,
    "valor_total_declarado": 30000.00
  }
}
```

Exemplos prontos estão em `data/examples/`.

---

## Tipos de Documentos Suportados

| Tipo               | Descrição                                    |
|--------------------|----------------------------------------------|
| `HOLERITE`         | Contracheque / Folha de pagamento            |
| `CNIS`             | Cadastro Nacional de Informações Sociais     |
| `IRPF`             | Declaração de Imposto de Renda               |
| `DECLARACAO_BENS`  | Declaração de bens e patrimônio              |
| `DESCONHECIDO`     | Não classificado — requer revisão manual     |

---

## Regras de Comparação

| Regra              | Condição                                                      | Severidade |
|--------------------|---------------------------------------------------------------|------------|
| Renda              | Renda no documento > renda declarada em mais de 10%          | ALTA/MÉDIA |
| Vínculo            | Documento indica vínculo ativo, questionário diz que não tem  | ALTA       |
| Imóvel             | Documento indica imóvel, questionário diz que não possui      | ALTA       |
| Veículo            | Documento indica veículo, questionário diz que não possui     | MÉDIA      |
| CPF externo        | CPF no documento não pertence ao grupo familiar               | CRÍTICA    |
| Doc. desconhecido  | Documento não pôde ser classificado                           | BAIXA      |

---

## Estrutura do Projeto

```
comparador-bolsas/
├── app.py                        # Interface Streamlit
├── requirements.txt
├── data/
│   ├── examples/                 # Questionários de exemplo
│   ├── uploads/                  # PDFs temporários (não versionado)
│   ├── processed/                # Saídas processadas (não versionado)
│   └── database/                 # SQLite local (não versionado)
├── src/
│   ├── config.py                 # Caminhos e constantes
│   ├── models/                   # Pydantic: Questionario, Documento, Divergencia
│   ├── services/                 # Extração de PDF, classificação, comparação, relatório
│   ├── extractors/               # Extratores específicos por tipo de documento
│   ├── rules/                    # Regras de comparação (renda, vínculo, patrimônio, CPF)
│   ├── database/                 # Conexão e persistência SQLite
│   └── utils/                    # Utilitários: moeda, CPF, texto
└── tests/
    ├── test_money_utils.py
    ├── test_document_classifier.py
    └── test_comparison_service.py
```

---

## Privacidade e LGPD

- Nenhum dado é transmitido para servidores externos.
- Os PDFs são processados em memória e descartados após a análise.
- O banco SQLite local armazena apenas metadados e resultados da análise — não os arquivos originais.
- O sistema não toma decisões automáticas sobre concessão ou cancelamento de bolsas.

---

## Próximos Passos (Roadmap)

- [ ] OCR para PDFs escaneados (pytesseract/PaddleOCR)
- [ ] Exportação de relatório em PDF (reportlab)
- [ ] Tela de histórico de análises
- [ ] Marcação manual de divergências (confirmar/ignorar/falso positivo)
- [ ] Extratores com regex mais refinados por modelo de documento
- [ ] Suporte a múltiplos alunos em lote
