import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import json
import tempfile
from pathlib import Path
import streamlit as st

from src.models.questionnaire import Questionario
from src.models.divergence import Severidade
from src.services.pdf_text_service import processar_documento
from src.services.comparison_service import processar_analise
from src.services.report_service import gerar_relatorio_json
from src.database.connection import salvar_analise, listar_analises

st.set_page_config(
    page_title="Comparador de Documentos - Bolsas",
    page_icon="📋",
    layout="wide",
)

_CORES_SEVERIDADE = {
    "CRITICA": "#d32f2f",
    "ALTA": "#f57c00",
    "MEDIA": "#fbc02d",
    "BAIXA": "#388e3c",
}

_ICONES_SEVERIDADE = {
    "CRITICA": "🔴",
    "ALTA": "🟠",
    "MEDIA": "🟡",
    "BAIXA": "🟢",
}


def _badge_severidade(sev: str) -> str:
    cor = _CORES_SEVERIDADE.get(sev, "#888")
    icone = _ICONES_SEVERIDADE.get(sev, "⚪")
    return f'<span style="background:{cor};color:white;padding:2px 8px;border-radius:4px;font-size:0.85em">{icone} {sev}</span>'


def render_cabecalho():
    st.title("📋 Comparador de Documentos — Bolsas")
    st.caption(
        "Sistema de apoio à análise de cadastros socioeconômicos. "
        "Processamento 100% local — nenhum documento é enviado para servidores externos."
    )
    st.divider()


def render_upload_section():
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("1. Questionário Socioeconômico")
        arquivo_json = st.file_uploader(
            "Carregar questionário (JSON)",
            type=["json"],
            help="Arquivo JSON no formato padrão do sistema.",
        )
        if st.button("Carregar exemplo", use_container_width=True):
            exemplo = Path("data/examples/questionario_exemplo.json")
            if exemplo.exists():
                st.session_state["json_content"] = exemplo.read_text(encoding="utf-8")
                st.success("Questionário de exemplo carregado.")
            else:
                st.warning("Arquivo de exemplo não encontrado em data/examples/")

    with col2:
        st.subheader("2. Documentos PDF")
        arquivos_pdf = st.file_uploader(
            "Carregar documentos (PDF)",
            type=["pdf"],
            accept_multiple_files=True,
            help="Holerites, CNIS, IRPF, declarações de bens, etc.",
        )

    return arquivo_json, arquivos_pdf


def parse_questionario(arquivo_json, json_content: str | None) -> Questionario | None:
    try:
        if arquivo_json:
            dados = json.loads(arquivo_json.read().decode("utf-8"))
        elif json_content:
            dados = json.loads(json_content)
        else:
            return None
        return Questionario.model_validate(dados)
    except Exception as e:
        st.error(f"Erro ao carregar questionário: {e}")
        return None


def salvar_pdfs_temp(arquivos_pdf) -> list[tuple[str, str]]:
    salvos = []
    for arq in arquivos_pdf:
        sufixo = Path(arq.name).suffix
        with tempfile.NamedTemporaryFile(delete=False, suffix=sufixo) as tmp:
            tmp.write(arq.read())
            salvos.append((tmp.name, arq.name))
    return salvos


def render_dados_aluno(questionario: Questionario):
    with st.expander("👤 Dados do Aluno e Grupo Familiar", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Aluno:** {questionario.aluno.nome}")
            st.markdown(f"**CPF:** {questionario.aluno.cpf or '—'}")
        with col2:
            p = questionario.patrimonio_declarado
            st.markdown(f"**Possui imóvel:** {'Sim' if p.possui_imovel else 'Não'}")
            st.markdown(f"**Possui veículo:** {'Sim' if p.possui_veiculo else 'Não'}")
            st.markdown(f"**Patrimônio declarado:** R$ {p.valor_total_declarado:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'))

        if questionario.grupo_familiar:
            st.markdown("**Grupo Familiar:**")
            import pandas as pd
            df = pd.DataFrame([
                {
                    "Nome": m.nome,
                    "Parentesco": m.parentesco,
                    "CPF": m.cpf or "—",
                    "Renda Declarada": f"R$ {m.renda_mensal_declarada:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                    "Vínculo Empregatício": "Sim" if m.possui_vinculo_emprego else "Não",
                }
                for m in questionario.grupo_familiar
            ])
            st.dataframe(df, use_container_width=True, hide_index=True)


def render_documentos(documentos):
    with st.expander("📁 Documentos Identificados", expanded=True):
        for doc in documentos:
            icone = {
                "HOLERITE": "💰",
                "CNIS": "🏛️",
                "IRPF": "📊",
                "DECLARACAO_BENS": "🏠",
                "DESCONHECIDO": "❓",
            }.get(doc.tipo, "📄")
            conf = f"{doc.confianca_classificacao * 100:.0f}%" if doc.confianca_classificacao else "—"
            st.markdown(
                f"{icone} **{doc.nome_arquivo}** — Tipo: `{doc.tipo}` | "
                f"Confiança: `{conf}` | Páginas: `{doc.paginas}`"
            )
            if doc.erro_extracao:
                st.warning(f"Erro na extração: {doc.erro_extracao}")


def render_dados_extraidos(dados_list):
    if not dados_list:
        return
    with st.expander("🔍 Dados Extraídos dos Documentos"):
        for dados in dados_list:
            st.markdown(f"**{dados.nome_arquivo}** (`{dados.tipo_documento}`)")
            cols = st.columns(4)
            with cols[0]:
                st.metric("Renda Mensal", f"R$ {dados.renda_mensal:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.') if dados.renda_mensal else "—")
            with cols[1]:
                st.metric("Vínculo Ativo", "Sim" if dados.possui_vinculo_ativo else "Não" if dados.possui_vinculo_ativo is False else "—")
            with cols[2]:
                st.metric("Imóvel", "Sim" if dados.possui_imovel else "Não" if dados.possui_imovel is False else "—")
            with cols[3]:
                st.metric("Veículo", "Sim" if dados.possui_veiculo else "Não" if dados.possui_veiculo is False else "—")
            if dados.cpfs_encontrados:
                st.markdown(f"CPFs encontrados: `{'`, `'.join(dados.cpfs_encontrados)}`")
            st.divider()


def render_divergencias(divergencias):
    st.subheader("⚠️ Divergências Encontradas")

    if not divergencias:
        st.success("Nenhuma divergência identificada nos documentos analisados.")
        return

    criticas = [d for d in divergencias if d.severidade == Severidade.CRITICA]
    altas = [d for d in divergencias if d.severidade == Severidade.ALTA]
    medias = [d for d in divergencias if d.severidade == Severidade.MEDIA]
    baixas = [d for d in divergencias if d.severidade == Severidade.BAIXA]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🔴 Críticas", len(criticas))
    c2.metric("🟠 Altas", len(altas))
    c3.metric("🟡 Médias", len(medias))
    c4.metric("🟢 Baixas", len(baixas))

    st.divider()

    for i, div in enumerate(divergencias, 1):
        sev = div.severidade.value if hasattr(div.severidade, 'value') else div.severidade
        icone = _ICONES_SEVERIDADE.get(sev, "⚪")
        cor = _CORES_SEVERIDADE.get(sev, "#888")

        with st.container():
            st.markdown(
                f"<div style='border-left:4px solid {cor};padding-left:12px;margin-bottom:8px'>"
                f"<strong>{i}. {div.campo.upper().replace('_', ' ')}</strong> — "
                f"{_badge_severidade(sev)}</div>",
                unsafe_allow_html=True,
            )

            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"**Pessoa:** {div.pessoa}")
                st.markdown(f"**Declarado:** `{div.valor_declarado}`")
                st.markdown(f"**Encontrado:** `{div.valor_encontrado}`")
            with col_b:
                st.markdown(f"**Documento:** `{div.nome_documento}`")
                st.markdown(f"**Status:** `{div.status}`")
                st.markdown(f"**Mensagem:** {div.mensagem}")

            if div.trecho_evidencia:
                st.markdown("**Evidência textual:**")
                st.code(div.trecho_evidencia, language=None)

            st.divider()


def main():
    render_cabecalho()

    if "json_content" not in st.session_state:
        st.session_state["json_content"] = None

    arquivo_json, arquivos_pdf = render_upload_section()

    st.divider()

    if st.button("🔍 Processar Análise", type="primary", use_container_width=True):
        questionario = parse_questionario(arquivo_json, st.session_state.get("json_content"))

        if questionario is None:
            st.warning("Por favor, carregue um questionário socioeconômico (JSON).")
            st.stop()

        if not arquivos_pdf:
            st.warning("Por favor, carregue ao menos um documento PDF.")
            st.stop()

        with st.spinner("Extraindo texto dos PDFs..."):
            pares_temp = salvar_pdfs_temp(arquivos_pdf)
            documentos = [
                processar_documento(caminho_tmp, nome_original)
                for caminho_tmp, nome_original in pares_temp
            ]

        with st.spinner("Classificando documentos e comparando dados..."):
            docs_class, dados_list, divergencias = processar_analise(questionario, documentos)

        for caminho_tmp, _ in pares_temp:
            try:
                Path(caminho_tmp).unlink(missing_ok=True)
            except Exception:
                pass

        st.session_state["resultado"] = {
            "questionario": questionario,
            "documentos": docs_class,
            "dados_list": dados_list,
            "divergencias": divergencias,
        }

        try:
            salvar_analise(
                nome_aluno=questionario.aluno.nome,
                cpf_aluno=questionario.aluno.cpf,
                questionario_json=questionario.model_dump(),
                documentos_json=[d.model_dump() for d in docs_class],
                divergencias_json=[div.model_dump() for div in divergencias],
            )
        except Exception:
            pass

        st.success("Análise concluída!")

    if "resultado" in st.session_state:
        res = st.session_state["resultado"]
        render_dados_aluno(res["questionario"])
        render_documentos(res["documentos"])
        render_dados_extraidos(res["dados_list"])
        render_divergencias(res["divergencias"])

        st.divider()
        relatorio = gerar_relatorio_json(
            res["questionario"],
            res["documentos"],
            res["dados_list"],
            res["divergencias"],
        )
        st.download_button(
            label="📥 Baixar Relatório (JSON)",
            data=relatorio.encode("utf-8"),
            file_name=f"relatorio_{res['questionario'].aluno.nome.replace(' ', '_')}.json",
            mime="application/json",
            use_container_width=True,
        )

    st.markdown("---")
    st.caption(
        "⚠️ Este sistema é uma ferramenta de apoio à revisão humana. "
        "Não toma decisões automáticas. Todas as divergências devem ser analisadas por um servidor responsável."
    )


if __name__ == "__main__":
    main()
