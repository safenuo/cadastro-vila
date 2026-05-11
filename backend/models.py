from sqlalchemy import Column, Integer, String, DateTime, LargeBinary, Boolean
from datetime import datetime
from database import Base

class Cadastro(Base):
    __tablename__ = "cadastros"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nome = Column(String, nullable=False)
    instituicao = Column(String, default="")
    email = Column(String, nullable=False)
    cpf = Column(String, default="")
    genero = Column(String, default="")
    cidade = Column(String, nullable=False)
    estado = Column(String, default="")
    pais = Column(String, nullable=False)
    toma_cafe_especial = Column(String, default="")
    quantas_xicaras = Column(String, default="")
    
    # Credencial
    credencial_png = Column(LargeBinary, nullable=True)
    credencial_impressa = Column(Boolean, default=False)
    
    # Timestamps
    criado_em = Column(DateTime, default=datetime.utcnow)
