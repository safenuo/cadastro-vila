from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CadastroCreate(BaseModel):
    nome: str
    instituicao: Optional[str] = ""
    email: str
    cpf: Optional[str] = ""
    genero: Optional[str] = ""
    cidade: str
    estado: Optional[str] = ""
    pais: str
    toma_cafe_especial: Optional[str] = ""
    quantas_xicaras: Optional[str] = ""

class CadastroResponse(BaseModel):
    id: int
    nome: str
    instituicao: str
    email: str
    cpf: str
    genero: str
    cidade: str
    estado: str
    pais: str
    toma_cafe_especial: str
    quantas_xicaras: str
    credencial_impressa: bool
    criado_em: datetime

    class Config:
        from_attributes = True
