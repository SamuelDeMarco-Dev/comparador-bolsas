from pydantic import BaseModel, Field
from typing import Optional


class MembroFamiliar(BaseModel):
    nome: str
    cpf: Optional[str] = None
    parentesco: str
    renda_mensal_declarada: float = 0.0
    possui_vinculo_emprego: bool = False


class PatrimonioDeclarado(BaseModel):
    possui_imovel: bool = False
    possui_veiculo: bool = False
    valor_total_declarado: float = 0.0


class DadosAluno(BaseModel):
    nome: str
    cpf: Optional[str] = None


class Questionario(BaseModel):
    aluno: DadosAluno
    grupo_familiar: list[MembroFamiliar] = Field(default_factory=list)
    patrimonio_declarado: PatrimonioDeclarado = Field(default_factory=PatrimonioDeclarado)

    def renda_total_declarada(self) -> float:
        return sum(m.renda_mensal_declarada for m in self.grupo_familiar)

    def cpfs_validos(self) -> set[str]:
        cpfs = set()
        if self.aluno.cpf:
            cpfs.add(self.aluno.cpf)
        for m in self.grupo_familiar:
            if m.cpf:
                cpfs.add(m.cpf)
        return cpfs

    def membro_por_cpf(self, cpf: str) -> Optional[MembroFamiliar]:
        for m in self.grupo_familiar:
            if m.cpf == cpf:
                return m
        return None
