import re


def normalizar_cpf(cpf: str) -> str:
    """Remove formatação e retorna apenas dígitos."""
    return re.sub(r'\D', '', cpf or '')


def formatar_cpf(cpf: str) -> str:
    digitos = normalizar_cpf(cpf)
    if len(digitos) != 11:
        return cpf
    return f"{digitos[:3]}.{digitos[3:6]}.{digitos[6:9]}-{digitos[9:]}"


def validar_cpf(cpf: str) -> bool:
    digitos = normalizar_cpf(cpf)
    if len(digitos) != 11 or len(set(digitos)) == 1:
        return False
    for i in range(2):
        soma = sum(int(digitos[j]) * (10 + i - j) for j in range(9 + i))
        esperado = (soma * 10 % 11) % 10
        if int(digitos[9 + i]) != esperado:
            return False
    return True


def extrair_cpfs(texto: str) -> list[str]:
    """Extrai todos os CPFs encontrados em um texto."""
    padrao = r'\d{3}[.\s]?\d{3}[.\s]?\d{3}[-\s]?\d{2}'
    encontrados = re.findall(padrao, texto)
    normalizados = []
    vistos = set()
    for cpf in encontrados:
        norm = normalizar_cpf(cpf)
        if norm not in vistos and len(norm) == 11:
            vistos.add(norm)
            normalizados.append(norm)
    return normalizados


def cpf_pertence_ao_grupo(cpf: str, cpfs_validos: set[str]) -> bool:
    norm = normalizar_cpf(cpf)
    return norm in {normalizar_cpf(c) for c in cpfs_validos}
