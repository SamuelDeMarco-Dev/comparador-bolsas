from pathlib import Path
import pdfplumber
from src.models.document import Documento, TipoDocumento
from src.utils.text_utils import limpar_espacos


def extrair_texto_pdf(caminho: str) -> tuple[str, int, str | None]:
    """
    Extrai texto de um PDF usando pdfplumber.
    Retorna (texto, num_paginas, erro_ou_None).
    """
    try:
        with pdfplumber.open(caminho) as pdf:
            paginas = []
            for i, page in enumerate(pdf.pages):
                texto = page.extract_text() or ""
                paginas.append(f"[PÁGINA {i + 1}]\n{texto}")
            texto_completo = "\n\n".join(paginas)
            return limpar_espacos(texto_completo), len(pdf.pages), None
    except Exception as e:
        return "", 0, str(e)


def processar_documento(caminho: str, nome_arquivo: str) -> Documento:
    texto, paginas, erro = extrair_texto_pdf(caminho)
    return Documento(
        nome_arquivo=nome_arquivo,
        caminho=caminho,
        tipo=TipoDocumento.DESCONHECIDO,
        texto_extraido=texto,
        paginas=paginas,
        erro_extracao=erro,
    )
