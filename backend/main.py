from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from sqlalchemy.orm import Session
from typing import List

from database import engine, get_db, Base
from models import Cadastro
from schemas import CadastroCreate, CadastroResponse
from credential import gerar_credencial

# Cria as tabelas no banco
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Vila Café Internacional 2026", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ──────────────────────────────────────────────
# ROTAS PÚBLICAS (Frontend do Participante)
# ──────────────────────────────────────────────

@app.post("/api/cadastro", response_model=CadastroResponse)
def criar_cadastro(dados: CadastroCreate, db: Session = Depends(get_db)):
    """Recebe um novo cadastro do formulário e gera a credencial."""
    
    # Verifica duplicata por e-mail
    existente = db.query(Cadastro).filter(Cadastro.email == dados.email).first()
    if existente:
        raise HTTPException(status_code=409, detail="Este e-mail já está cadastrado.")
    
    # Cria o registro
    cadastro = Cadastro(
        nome=dados.nome,
        instituicao=dados.instituicao or "",
        email=dados.email,
        cpf=dados.cpf or "",
        genero=dados.genero or "",
        cidade=dados.cidade,
        estado=dados.estado or "",
        pais=dados.pais,
        toma_cafe_especial=dados.toma_cafe_especial or "",
        quantas_xicaras=dados.quantas_xicaras or "",
    )
    
    # Gera a credencial
    credencial_bytes = gerar_credencial(
        nome=cadastro.nome,
        instituicao=cadastro.instituicao,
        cidade=cadastro.cidade,
        pais=cadastro.pais
    )
    cadastro.credencial_png = credencial_bytes
    
    db.add(cadastro)
    db.commit()
    db.refresh(cadastro)
    
    print(f"[OK] Novo cadastro: {cadastro.nome} ({cadastro.email})")
    return cadastro

# ──────────────────────────────────────────────
# ROTAS DO ADMINISTRADOR (Painel Admin)
# ──────────────────────────────────────────────

@app.get("/api/admin/cadastros", response_model=List[CadastroResponse])
def listar_cadastros(db: Session = Depends(get_db)):
    """Lista todos os cadastros ordenados do mais recente."""
    return db.query(Cadastro).order_by(Cadastro.criado_em.desc()).all()

@app.get("/api/admin/cadastros/pendentes", response_model=List[CadastroResponse])
def listar_pendentes(db: Session = Depends(get_db)):
    """Lista somente cadastros com credencial NÃO impressa."""
    return db.query(Cadastro).filter(Cadastro.credencial_impressa == False).order_by(Cadastro.criado_em.desc()).all()

@app.get("/api/admin/credencial/{cadastro_id}")
def obter_credencial(cadastro_id: int, db: Session = Depends(get_db)):
    """Retorna a imagem PNG da credencial para visualização/impressão."""
    cadastro = db.query(Cadastro).filter(Cadastro.id == cadastro_id).first()
    if not cadastro:
        raise HTTPException(status_code=404, detail="Cadastro não encontrado.")
    if not cadastro.credencial_png:
        raise HTTPException(status_code=404, detail="Credencial ainda não gerada.")
    
    return Response(
        content=cadastro.credencial_png,
        media_type="image/png",
        headers={"Content-Disposition": f'inline; filename="Credencial_{cadastro.nome.replace(" ", "_")}.png"'}
    )

@app.post("/api/admin/credencial/{cadastro_id}/imprimir")
def marcar_impressa(cadastro_id: int, db: Session = Depends(get_db)):
    """Marca a credencial como impressa."""
    cadastro = db.query(Cadastro).filter(Cadastro.id == cadastro_id).first()
    if not cadastro:
        raise HTTPException(status_code=404, detail="Cadastro não encontrado.")
    
    cadastro.credencial_impressa = True
    db.commit()
    return {"status": "ok", "mensagem": f"Credencial de {cadastro.nome} marcada como impressa."}

@app.delete("/api/admin/cadastro/{cadastro_id}")
def deletar_cadastro(cadastro_id: int, db: Session = Depends(get_db)):
    """Remove um cadastro do banco."""
    cadastro = db.query(Cadastro).filter(Cadastro.id == cadastro_id).first()
    if not cadastro:
        raise HTTPException(status_code=404, detail="Cadastro não encontrado.")
    
    db.delete(cadastro)
    db.commit()
    return {"status": "ok", "mensagem": f"Cadastro de {cadastro.nome} removido."}

@app.get("/api/admin/stats")
def estatisticas(db: Session = Depends(get_db)):
    """Retorna estatísticas gerais."""
    total = db.query(Cadastro).count()
    impressas = db.query(Cadastro).filter(Cadastro.credencial_impressa == True).count()
    pendentes = total - impressas
    return {"total": total, "impressas": impressas, "pendentes": pendentes}

@app.get("/api/admin/dashboard")
def dashboard(db: Session = Depends(get_db)):
    """Retorna dados agregados para o dashboard/relatório."""
    from sqlalchemy import func
    from collections import Counter
    
    cadastros = db.query(Cadastro).all()
    total = len(cadastros)
    
    if total == 0:
        return {
            "total": 0, "impressas": 0, "pendentes": 0,
            "genero": [], "cidades": [], "paises": [],
            "cafe_especial": {"sim": 0, "nao": 0},
            "cadastros_por_dia": [], "instituicoes": [],
        }
    
    impressas = sum(1 for c in cadastros if c.credencial_impressa)
    pendentes = total - impressas
    
    # Distribuição por gênero
    generos = Counter(c.genero for c in cadastros if c.genero)
    genero_data = [{"label": k, "valor": v} for k, v in generos.most_common()]
    
    # Top cidades
    cidades = Counter(c.cidade for c in cadastros if c.cidade)
    cidades_data = [{"label": k, "valor": v} for k, v in cidades.most_common(10)]
    
    # Distribuição por país
    paises = Counter(c.pais for c in cadastros if c.pais)
    paises_data = [{"label": k, "valor": v} for k, v in paises.most_common(10)]
    
    # Café especial
    cafe_sim = sum(1 for c in cadastros if c.toma_cafe_especial and c.toma_cafe_especial.lower() == "sim")
    cafe_nao = total - cafe_sim
    
    # Cadastros por dia (timeline)
    datas = Counter(c.criado_em.strftime("%Y-%m-%d") for c in cadastros if c.criado_em)
    timeline = [{"data": k, "total": v} for k, v in sorted(datas.items())]
    
    # Top instituições
    instituicoes = Counter(c.instituicao for c in cadastros if c.instituicao)
    instituicoes_data = [{"label": k, "valor": v} for k, v in instituicoes.most_common(10)]
    
    return {
        "total": total,
        "impressas": impressas,
        "pendentes": pendentes,
        "genero": genero_data,
        "cidades": cidades_data,
        "paises": paises_data,
        "cafe_especial": {"sim": cafe_sim, "nao": cafe_nao},
        "cadastros_por_dia": timeline,
        "instituicoes": instituicoes_data,
    }
