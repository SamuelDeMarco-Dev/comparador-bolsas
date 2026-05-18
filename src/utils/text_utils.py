import re
import unicodedata


def normalizar_texto(texto: str) -> str:
    """Normaliza texto removendo acentos e convertendo para minúsculas."""
    nfkd = unicodedata.normalize('NFKD', texto)
    sem_acento = ''.join(c for c in nfkd if not unicodedata.combining(c))
    return sem_acento.lower().strip()


def contem_palavras(texto: str, palavras: list[str]) -> tuple[int, list[str]]:
    """Retorna (contagem, palavras_encontradas) no texto normalizado."""
    texto_norm = normalizar_texto(texto)
    encontradas = [p for p in palavras if normalizar_texto(p) in texto_norm]
    return len(encontradas), encontradas


def extrair_trecho(texto: str, palavra_ancora: str, janela: int = 150) -> str:
    """Extrai um trecho ao redor de uma palavra-âncora."""
    texto_norm = normalizar_texto(texto)
    ancora_norm = normalizar_texto(palavra_ancora)
    idx = texto_norm.find(ancora_norm)
    if idx == -1:
        return ""
    inicio = max(0, idx - janela)
    fim = min(len(texto), idx + len(palavra_ancora) + janela)
    return texto[inicio:fim].strip().replace('\n', ' ')


def limpar_espacos(texto: str) -> str:
    return re.sub(r'\s+', ' ', texto).strip()


def score_palavras_chave(texto: str, palavras: list[str]) -> float:
    """Score de 0 a 1 baseado na proporção de palavras encontradas."""
    if not palavras:
        return 0.0
    count, _ = contem_palavras(texto, palavras)
    return count / len(palavras)
