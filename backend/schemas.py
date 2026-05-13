from pydantic import BaseModel, EmailStr, field_validator, model_validator
from typing import List, Optional
from datetime import datetime

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"

class CadastroCreate(BaseModel):
    nome: str
    instituicao: str
    sigla: Optional[str] = ""
    email: EmailStr
    cpf: Optional[str] = ""
    genero: str
    cidade: str
    estado: Optional[str] = ""
    pais: str
    toma_cafe_especial: str
    quantas_xicaras: Optional[str] = ""
    lgpd: bool

    @field_validator(
        "nome",
        "instituicao",
        "genero",
        "cidade",
        "pais",
        "toma_cafe_especial",
        mode="before",
    )
    @classmethod
    def validate_required_text(cls, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Campo obrigatorio.")
        return value.strip()

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        return value.strip().lower() if isinstance(value, str) else value

    @model_validator(mode="after")
    def validate_estado_for_brasil(self):
        if self.pais.strip().lower() == "brasil" and not (self.estado or "").strip():
            raise ValueError("Estado/UF obrigatorio para Brasil.")
        return self

class CadastroUpdate(BaseModel):
    nome: Optional[str] = None
    instituicao: Optional[str] = None
    sigla: Optional[str] = None
    email: Optional[EmailStr] = None
    cpf: Optional[str] = None
    genero: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None
    pais: Optional[str] = None
    toma_cafe_especial: Optional[str] = None
    quantas_xicaras: Optional[str] = None

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value):
        return value.strip().lower() if isinstance(value, str) else value

    @field_validator(
        "nome",
        "instituicao",
        "genero",
        "cidade",
        "pais",
        "toma_cafe_especial",
        mode="before",
    )
    @classmethod
    def strip_text(cls, value):
        return value.strip() if isinstance(value, str) else value

class CadastroResponse(BaseModel):
    id: int
    nome: str
    instituicao: str
    sigla: Optional[str] = ""
    email: str
    cpf: str
    genero: str
    cidade: str
    estado: str
    pais: str
    toma_cafe_especial: str
    quantas_xicaras: str
    credencial_impressa: bool
    aceitou_lgpd: bool
    lgpd_aceite_em: Optional[datetime] = None
    criado_em: datetime

    class Config:
        from_attributes = True

class CsvImportRow(BaseModel):
    row_number: int
    nome: str = ""
    instituicao: str = ""
    sigla: str = ""
    email: str = ""
    cpf: str = ""
    genero: str = ""
    cidade: str = ""
    estado: str = ""
    pais: str = ""
    toma_cafe_especial: str = ""
    quantas_xicaras: str = ""
    aceitou_lgpd: bool = False
    status: str
    errors: List[str] = []
    warnings: List[str] = []

class CsvPreviewResponse(BaseModel):
    total_linhas: int
    validos: int
    ignorados: int
    com_erros: int
    duplicados: int
    rows: List[CsvImportRow]

class CsvImportConfirmRequest(BaseModel):
    rows: List[CsvImportRow]

class CsvImportDetail(BaseModel):
    row_number: int
    email: str = ""
    status: str
    mensagem: str

class CsvImportResult(BaseModel):
    criados: int
    ignorados: int
    erros: int
    detalhes: List[CsvImportDetail]
