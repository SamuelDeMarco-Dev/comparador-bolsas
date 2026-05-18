import re


_MONEY_PATTERNS = [
    r'R\$\s*([\d.,]+)',
    r'(?:salário|vencimento|rendimento|renda|bruto|líquido|total)[^\d]{0,20}([\d.,]+)',
    r'([\d]{1,3}(?:\.\d{3})*,\d{2})',
]


def normalizar_valor(texto: str) -> float | None:
    """Converte string monetária brasileira para float."""
    if not texto:
        return None
    limpo = re.sub(r'[^\d,.]', '', texto.strip())
    if not limpo:
        return None
    if ',' in limpo and '.' in limpo:
        limpo = limpo.replace('.', '').replace(',', '.')
    elif ',' in limpo:
        partes = limpo.split(',')
        if len(partes) == 2 and len(partes[1]) == 2:
            limpo = limpo.replace(',', '.')
        else:
            limpo = limpo.replace(',', '')
    try:
        return float(limpo)
    except ValueError:
        return None


def formatar_brl(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')


def extrair_valores_monetarios(texto: str) -> list[tuple[float, str]]:
    """Retorna lista de (valor, trecho) encontrados no texto."""
    resultados = []
    for pattern in _MONEY_PATTERNS:
        for match in re.finditer(pattern, texto, re.IGNORECASE):
            valor_str = match.group(1)
            valor = normalizar_valor(valor_str)
            if valor is not None and valor > 0:
                inicio = max(0, match.start() - 40)
                fim = min(len(texto), match.end() + 40)
                trecho = texto[inicio:fim].strip().replace('\n', ' ')
                resultados.append((valor, trecho))
    return resultados


def percentual_diferenca(declarado: float, encontrado: float) -> float:
    if declarado == 0:
        return 100.0 if encontrado > 0 else 0.0
    return ((encontrado - declarado) / declarado) * 100
