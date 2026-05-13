from sqlalchemy import Column, Integer, String, DateTime, LargeBinary, Boolean
from datetime import datetime
from database import Base

class Cadastro(Base):
    __tablename__ = "cadastros"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nome = Column(String, nullable=False)
    instituicao = Column(String, nullable=False, default="")
    sigla = Column(String, nullable=True)
    email = Column(String, nullable=False, unique=True, index=True)
    cpf = Column(String, nullable=False, default="")
    genero = Column(String, nullable=False, default="")
    cidade = Column(String, nullable=False)
    estado = Column(String, nullable=False, default="")
    pais = Column(String, nullable=False)
    toma_cafe_especial = Column(String, nullable=False, default="")
    quantas_xicaras = Column(String, default="")
    
    # Credencial
    credencial_png = Column(LargeBinary, nullable=True)
    credencial_impressa = Column(Boolean, default=False)

    # LGPD
    aceitou_lgpd = Column(Boolean, nullable=False, default=False)
    lgpd_aceite_em = Column(DateTime, nullable=True)
    
    # Timestamps
    criado_em = Column(DateTime, default=datetime.utcnow)
