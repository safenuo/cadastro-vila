from pathlib import Path

import csv
import io
import re
import unicodedata
from datetime import datetime

from fastapi import FastAPI, Depends, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy import func, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from typing import List

from database import engine, get_db, Base
from models import Cadastro
from schemas import (
    CadastroCreate,
    CadastroResponse,
    CadastroUpdate,
    CsvImportConfirmRequest,
    CsvImportDetail,
    CsvImportResult,
    CsvImportRow,
    CsvPreviewResponse,
    LoginRequest,
    TokenResponse,
)
from credential import gerar_credencial, gerar_credencial_pdf
from auth import create_access_token, require_admin, verify_admin_credentials
from countries import normalize_country

def ensure_database_schema():
    """Aplica ajustes SQLite nao destrutivos para bancos antigos."""
    Base.metadata.create_all(bind=engine)
    if engine.url.get_backend_name() != "sqlite":
        return

    with engine.begin() as conn:
        columns = {row[1] for row in conn.execute(text("PRAGMA table_info(cadastros)"))}
        if "aceitou_lgpd" not in columns:
            conn.execute(text("ALTER TABLE cadastros ADD COLUMN aceitou_lgpd BOOLEAN NOT NULL DEFAULT 0"))
        if "lgpd_aceite_em" not in columns:
            conn.execute(text("ALTER TABLE cadastros ADD COLUMN lgpd_aceite_em DATETIME"))
        if "sigla" not in columns:
            conn.execute(text("ALTER TABLE cadastros ADD COLUMN sigla VARCHAR"))
        try:
            conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_cadastros_email_unique ON cadastros (email)"))
        except IntegrityError:
            print("[WARN] Nao foi possivel criar indice unico em cadastros.email; remova duplicados manualmente.")


ensure_database_schema()

app = FastAPI(title="Vila Café Internacional 2026", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"
EMAIL_ADAPTER = TypeAdapter(EmailStr)
CSV_FIELD_ALIASES = {
    "nome": "nome",
    "nome completo": "nome",
    "participante": "nome",
    "instituicao": "instituicao",
    "instituicao ou empresa": "instituicao",
    "instituicao empresa": "instituicao",
    "universidade": "instituicao",
    "empresa": "instituicao",
    "sigla": "sigla",
    "sigla instituicao": "sigla",
    "sigla da instituicao": "sigla",
    "email": "email",
    "e mail": "email",
    "mail": "email",
    "cpf": "cpf",
    "genero": "genero",
    "cidade": "cidade",
    "estado": "estado",
    "uf": "estado",
    "pais": "pais",
    "toma cafe especial": "toma_cafe_especial",
    "cafe especial": "toma_cafe_especial",
    "quantas xicaras": "quantas_xicaras",
    "xicaras": "quantas_xicaras",
    "lgpd": "aceitou_lgpd",
    "aceitou lgpd": "aceitou_lgpd",
    "aceite lgpd": "aceitou_lgpd",
    "autorizou lgpd": "aceitou_lgpd",
}
CSV_FIELDS = [
    "nome",
    "instituicao",
    "sigla",
    "email",
    "cpf",
    "genero",
    "cidade",
    "estado",
    "pais",
    "toma_cafe_especial",
    "quantas_xicaras",
    "aceitou_lgpd",
]
REQUIRED_CADASTRO_FIELDS = [
    "nome",
    "instituicao",
    "email",
    "genero",
    "cidade",
    "pais",
    "toma_cafe_especial",
]
BRAZILIAN_STATES = {
    "AC": "Acre",
    "AL": "Alagoas",
    "AP": "Amapá",
    "AM": "Amazonas",
    "BA": "Bahia",
    "CE": "Ceará",
    "DF": "Distrito Federal",
    "ES": "Espírito Santo",
    "GO": "Goiás",
    "MA": "Maranhão",
    "MT": "Mato Grosso",
    "MS": "Mato Grosso do Sul",
    "MG": "Minas Gerais",
    "PA": "Pará",
    "PB": "Paraíba",
    "PR": "Paraná",
    "PE": "Pernambuco",
    "PI": "Piauí",
    "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte",
    "RS": "Rio Grande do Sul",
    "RO": "Rondônia",
    "RR": "Roraima",
    "SC": "Santa Catarina",
    "SP": "São Paulo",
    "SE": "Sergipe",
    "TO": "Tocantins",
}


def normalizar_header(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value or "")
    ascii_value = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", ascii_value.lower()).strip()


def pais_e_brasil(value: str) -> bool:
    return normalize_country(value) == "Brasil"


def validar_pais(value: str) -> str:
    pais = normalize_country(value)
    if not pais:
        raise HTTPException(status_code=400, detail="Selecione um país válido.")
    return pais


def normalizar_estado_brasileiro(value: str) -> str | None:
    raw = (value or "").strip()
    if not raw:
        return None
    upper = raw.upper()
    if upper in BRAZILIAN_STATES:
        return BRAZILIAN_STATES[upper]
    normalized = normalizar_header(raw)
    for state_name in BRAZILIAN_STATES.values():
        if normalizar_header(state_name) == normalized:
            return state_name
    return None


def validar_estado_por_pais(pais: str, estado: str) -> str:
    if not pais_e_brasil(pais):
        return (estado or "").strip()
    estado_normalizado = normalizar_estado_brasileiro(estado)
    if not estado_normalizado:
        raise HTTPException(status_code=400, detail="Estado/UF obrigatorio e deve ser um estado brasileiro valido.")
    return estado_normalizado


def normalizar_email(value: str) -> str:
    return (value or "").strip().lower()


def texto_obrigatorio(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def email_valido(value: str) -> bool:
    try:
        EMAIL_ADAPTER.validate_python(normalizar_email(value))
        return True
    except ValidationError:
        return False


def valor_booleano(value) -> bool:
    if isinstance(value, bool):
        return value
    normalized = normalizar_header(str(value or ""))
    return normalized in {"sim", "s", "true", "1", "yes", "y", "aceito", "autorizo"}


def normalizar_sigla(value: str) -> str:
    return (value or "").strip()


def mapear_linha_csv(raw_row: dict, field_map: dict) -> dict:
    mapped = {field: "" for field in CSV_FIELDS}
    for header, value in raw_row.items():
        field = field_map.get(header)
        if field:
            mapped[field] = (value or "").strip()
    mapped["email"] = normalizar_email(mapped["email"])
    return mapped


def validar_dados_importacao(row: dict) -> list:
    errors = []
    labels = {
        "nome": "Nome",
        "instituicao": "Instituicao",
        "genero": "Genero",
        "cidade": "Cidade",
        "pais": "Pais",
        "toma_cafe_especial": "Toma cafe especial",
    }
    for field, label in labels.items():
        if not texto_obrigatorio(row.get(field)):
            errors.append(f"{label} obrigatorio.")
    if not row.get("email"):
        errors.append("E-mail obrigatorio.")
    elif not email_valido(row["email"]):
        errors.append("E-mail invalido.")
    if texto_obrigatorio(row.get("pais")):
        pais_normalizado = normalize_country(row.get("pais", ""))
        if pais_normalizado:
            row["pais"] = pais_normalizado
        else:
            errors.append("País não reconhecido. Verifique a grafia ou selecione um país válido.")
    if pais_e_brasil(row.get("pais", "")):
        estado_normalizado = normalizar_estado_brasileiro(row.get("estado", ""))
        if not estado_normalizado:
            errors.append("Estado/UF obrigatorio e deve ser um estado brasileiro valido.")
        else:
            row["estado"] = estado_normalizado
    return errors


def criar_cadastro_model(row: dict) -> Cadastro:
    cadastro = Cadastro(
        nome=row.get("nome", ""),
        instituicao=row.get("instituicao", ""),
        sigla=normalizar_sigla(row.get("sigla", "")),
        email=normalizar_email(row.get("email", "")),
        cpf=row.get("cpf", ""),
        genero=row.get("genero", ""),
        cidade=row.get("cidade", ""),
        estado=row.get("estado", ""),
        pais=row.get("pais", ""),
        toma_cafe_especial=row.get("toma_cafe_especial", ""),
        quantas_xicaras=row.get("quantas_xicaras", ""),
        aceitou_lgpd=valor_booleano(row.get("aceitou_lgpd")),
        lgpd_aceite_em=datetime.utcnow() if valor_booleano(row.get("aceitou_lgpd")) else None,
    )
    cadastro.credencial_png = gerar_credencial(
        nome=cadastro.nome,
        instituicao=cadastro.instituicao,
        sigla=cadastro.sigla or "",
        cidade=cadastro.cidade,
        estado=cadastro.estado,
        pais=cadastro.pais,
    )
    return cadastro

# ──────────────────────────────────────────────
# ROTAS PÚBLICAS (Frontend do Participante)
# ──────────────────────────────────────────────

@app.post("/api/cadastro", response_model=CadastroResponse)
def criar_cadastro(dados: CadastroCreate, db: Session = Depends(get_db)):
    """Recebe um novo cadastro do formulário e gera a credencial."""
    
    if not dados.lgpd:
        raise HTTPException(status_code=400, detail="Voce precisa autorizar o uso dos dados para continuar.")

    email = normalizar_email(str(dados.email))
    pais = validar_pais(dados.pais)
    estado = validar_estado_por_pais(pais, dados.estado or "")

    # Verifica duplicata por e-mail
    existente = db.query(Cadastro).filter(func.lower(Cadastro.email) == email).first()
    if existente:
        raise HTTPException(status_code=409, detail="Este e-mail já está cadastrado.")
    
    # Cria o registro
    cadastro = Cadastro(
        nome=dados.nome,
        instituicao=dados.instituicao,
        sigla=normalizar_sigla(dados.sigla or ""),
        email=email,
        cpf=dados.cpf,
        genero=dados.genero,
        cidade=dados.cidade,
        estado=estado,
        pais=pais,
        toma_cafe_especial=dados.toma_cafe_especial,
        quantas_xicaras=dados.quantas_xicaras or "",
        aceitou_lgpd=True,
        lgpd_aceite_em=datetime.utcnow(),
    )
    
    # Gera a credencial
    credencial_bytes = gerar_credencial(
        nome=cadastro.nome,
        instituicao=cadastro.instituicao,
        sigla=cadastro.sigla or "",
        cidade=cadastro.cidade,
        estado=cadastro.estado,
        pais=cadastro.pais
    )
    cadastro.credencial_png = credencial_bytes
    
    try:
        db.add(cadastro)
        db.commit()
        db.refresh(cadastro)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Este e-mail ja esta cadastrado.")
    
    print(f"[OK] Novo cadastro: {cadastro.nome} ({cadastro.email})")
    return cadastro

@app.get("/api/health")
def health_check():
    return {"status": "ok"}

# ──────────────────────────────────────────────
# ROTAS DO ADMINISTRADOR (Painel Admin)
# ──────────────────────────────────────────────

@app.post("/api/auth/login", response_model=TokenResponse)
def login_admin(dados: LoginRequest):
    """Autentica o administrador e retorna um token de acesso."""
    if not verify_admin_credentials(dados.username, dados.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario ou senha invalidos.",
        )

    return TokenResponse(access_token=create_access_token(dados.username))

@app.get("/api/admin/cadastros", response_model=List[CadastroResponse])
def listar_cadastros(db: Session = Depends(get_db), admin: str = Depends(require_admin)):
    """Lista todos os cadastros ordenados do mais recente."""
    return db.query(Cadastro).order_by(Cadastro.criado_em.desc()).all()

@app.get("/api/admin/cadastros/pendentes", response_model=List[CadastroResponse])
def listar_pendentes(db: Session = Depends(get_db), admin: str = Depends(require_admin)):
    """Lista somente cadastros com credencial NÃO impressa."""
    return db.query(Cadastro).filter(Cadastro.credencial_impressa == False).order_by(Cadastro.criado_em.desc()).all()

@app.post("/api/admin/importar-csv/preview", response_model=CsvPreviewResponse)
async def preview_importar_csv(
    arquivo: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
):
    """Valida um CSV de cadastros sem inserir dados no banco."""
    if not arquivo.filename or not arquivo.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Envie um arquivo CSV.")

    conteudo = await arquivo.read()
    if not conteudo:
        raise HTTPException(status_code=400, detail="Arquivo CSV vazio.")

    try:
        texto = conteudo.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            texto = conteudo.decode("latin-1")
        except UnicodeDecodeError:
            raise HTTPException(status_code=400, detail="Nao foi possivel ler o CSV.")

    try:
        dialect = csv.Sniffer().sniff(texto[:2048], delimiters=",;")
    except csv.Error:
        dialect = csv.excel

    reader = csv.DictReader(io.StringIO(texto), dialect=dialect)
    if not reader.fieldnames:
        raise HTTPException(status_code=400, detail="CSV sem cabecalho.")

    field_map = {}
    for fieldname in reader.fieldnames:
        mapped = CSV_FIELD_ALIASES.get(normalizar_header(fieldname))
        if mapped:
            field_map[fieldname] = mapped

    required = set(REQUIRED_CADASTRO_FIELDS)
    if not required.issubset(set(field_map.values())):
        raise HTTPException(
            status_code=400,
            detail="CSV precisa conter nome, instituicao, email, genero, cidade, pais e toma_cafe_especial.",
        )

    existing_emails = {normalizar_email(email) for (email,) in db.query(Cadastro.email).all() if email}
    seen_emails = set()
    rows = []

    for row_index, raw_row in enumerate(reader, start=2):
        mapped = mapear_linha_csv(raw_row, field_map)
        mapped["aceitou_lgpd"] = valor_booleano(mapped.get("aceitou_lgpd"))
        errors = validar_dados_importacao(mapped)
        warnings = []
        row_status = "valid"
        email = mapped["email"]

        if email and email in existing_emails:
            row_status = "duplicate_database"
            errors.append("E-mail ja cadastrado no banco.")
        elif email and email in seen_emails:
            row_status = "duplicate_file"
            errors.append("E-mail duplicado no arquivo.")
        elif errors:
            row_status = "error"

        if not mapped["aceitou_lgpd"]:
            warnings.append("Aceite LGPD nao informado; cadastro importado ficara sem aceite registrado.")

        if email:
            seen_emails.add(email)

        rows.append(CsvImportRow(row_number=row_index, status=row_status, errors=errors, warnings=warnings, **mapped))

    validos = sum(1 for row in rows if row.status == "valid")
    duplicados = sum(1 for row in rows if row.status in ("duplicate_database", "duplicate_file"))
    com_erros = sum(1 for row in rows if row.status == "error")
    return CsvPreviewResponse(
        total_linhas=len(rows),
        validos=validos,
        ignorados=duplicados,
        com_erros=com_erros,
        duplicados=duplicados,
        rows=rows,
    )

@app.post("/api/admin/importar-csv/confirm", response_model=CsvImportResult)
def confirmar_importar_csv(
    dados: CsvImportConfirmRequest,
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
):
    """Insere no banco as linhas selecionadas e revalidadas."""
    detalhes = []
    criados = 0
    ignorados = 0
    erros = 0
    emails_no_lote = set()

    for row in dados.rows:
        row_data = {field: getattr(row, field, "") for field in CSV_FIELDS}
        row_data["email"] = normalizar_email(row_data["email"])
        row_errors = validar_dados_importacao(row_data)

        if row_data["email"] in emails_no_lote:
            ignorados += 1
            detalhes.append(CsvImportDetail(row_number=row.row_number, email=row_data["email"], status="ignored", mensagem="E-mail duplicado na selecao."))
            continue

        if db.query(Cadastro).filter(func.lower(Cadastro.email) == row_data["email"]).first():
            ignorados += 1
            detalhes.append(CsvImportDetail(row_number=row.row_number, email=row_data["email"], status="ignored", mensagem="E-mail ja cadastrado no banco."))
            continue

        if row_errors:
            erros += 1
            detalhes.append(CsvImportDetail(row_number=row.row_number, email=row_data["email"], status="error", mensagem="; ".join(row_errors)))
            continue

        try:
            cadastro = criar_cadastro_model(row_data)
            db.add(cadastro)
            db.commit()
            db.refresh(cadastro)
            emails_no_lote.add(cadastro.email)
            criados += 1
            detalhes.append(CsvImportDetail(row_number=row.row_number, email=cadastro.email, status="created", mensagem=f"Cadastro {cadastro.id} criado."))
        except Exception:
            db.rollback()
            erros += 1
            detalhes.append(CsvImportDetail(row_number=row.row_number, email=row_data["email"], status="error", mensagem="Erro ao criar cadastro."))

    return CsvImportResult(criados=criados, ignorados=ignorados, erros=erros, detalhes=detalhes)

@app.get("/api/admin/credencial/{cadastro_id}")
def obter_credencial(cadastro_id: int, db: Session = Depends(get_db), admin: str = Depends(require_admin)):
    """Garante a etiqueta no formato atual e retorna a imagem PNG."""
    cadastro = db.query(Cadastro).filter(Cadastro.id == cadastro_id).first()
    if not cadastro:
        raise HTTPException(status_code=404, detail="Cadastro nao encontrado.")

    cadastro.credencial_png = gerar_credencial(
        nome=cadastro.nome,
        instituicao=cadastro.instituicao,
        sigla=cadastro.sigla or "",
        cidade=cadastro.cidade,
        estado=cadastro.estado,
        pais=cadastro.pais,
    )
    db.commit()
    db.refresh(cadastro)

    return Response(
        content=cadastro.credencial_png,
        media_type="image/png",
        headers={"Content-Disposition": f'inline; filename="Etiqueta_{cadastro.nome.replace(" ", "_")}.png"'}
    )

@app.get("/api/admin/credencial/{cadastro_id}/pdf")
def obter_credencial_pdf(cadastro_id: int, db: Session = Depends(get_db), admin: str = Depends(require_admin)):
    """Gera e retorna um PDF da etiqueta no tamanho fisico 62 mm x 29 mm."""
    cadastro = db.query(Cadastro).filter(Cadastro.id == cadastro_id).first()
    if not cadastro:
        raise HTTPException(status_code=404, detail="Cadastro nao encontrado.")

    cadastro.credencial_png = gerar_credencial(
        nome=cadastro.nome,
        instituicao=cadastro.instituicao,
        sigla=cadastro.sigla or "",
        cidade=cadastro.cidade,
        estado=cadastro.estado,
        pais=cadastro.pais,
    )
    db.commit()
    db.refresh(cadastro)

    pdf_bytes = gerar_credencial_pdf(cadastro.credencial_png)
    safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", cadastro.nome).strip("_") or f"cadastro_{cadastro.id}"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="etiqueta-{safe_name}.pdf"'},
    )

@app.post("/api/admin/credencial/{cadastro_id}/imprimir")
def marcar_impressa(cadastro_id: int, db: Session = Depends(get_db), admin: str = Depends(require_admin)):
    """Marca a credencial como impressa."""
    cadastro = db.query(Cadastro).filter(Cadastro.id == cadastro_id).first()
    if not cadastro:
        raise HTTPException(status_code=404, detail="Cadastro não encontrado.")
    
    cadastro.credencial_impressa = True
    db.commit()
    return {"status": "ok", "mensagem": f"Credencial de {cadastro.nome} marcada como impressa."}

@app.post("/api/admin/credencial/{cadastro_id}/desmarcar", response_model=CadastroResponse)
def desmarcar_impressa(cadastro_id: int, db: Session = Depends(get_db), admin: str = Depends(require_admin)):
    """Marca a credencial como nao impressa."""
    cadastro = db.query(Cadastro).filter(Cadastro.id == cadastro_id).first()
    if not cadastro:
        raise HTTPException(status_code=404, detail="Cadastro nao encontrado.")

    cadastro.credencial_impressa = False
    db.commit()
    db.refresh(cadastro)
    return cadastro

@app.patch("/api/admin/cadastro/{cadastro_id}", response_model=CadastroResponse)
def editar_cadastro(
    cadastro_id: int,
    dados: CadastroUpdate,
    db: Session = Depends(get_db),
    admin: str = Depends(require_admin),
):
    """Edita os campos principais do cadastro e regenera a credencial."""
    cadastro = db.query(Cadastro).filter(Cadastro.id == cadastro_id).first()
    if not cadastro:
        raise HTTPException(status_code=404, detail="Cadastro nao encontrado.")

    update_data = dados.model_dump(exclude_unset=True)
    if "email" in update_data:
        update_data["email"] = normalizar_email(str(update_data["email"]))
        if not update_data["email"] or not email_valido(update_data["email"]):
            raise HTTPException(status_code=400, detail="E-mail invalido.")
        existente = db.query(Cadastro).filter(func.lower(Cadastro.email) == update_data["email"], Cadastro.id != cadastro_id).first()
        if existente:
            raise HTTPException(status_code=409, detail="Este e-mail ja esta cadastrado.")

    for field in REQUIRED_CADASTRO_FIELDS:
        if field in update_data and not (update_data[field] or "").strip():
            raise HTTPException(status_code=400, detail=f"{field} obrigatorio.")

    for field in CSV_FIELDS:
        if field in update_data:
            value = normalizar_sigla(update_data[field]) if field == "sigla" else (update_data[field] or "")
            setattr(cadastro, field, value)
    if "cpf" in dados.model_fields_set:
        cadastro.cpf = dados.cpf or ""

    for field in REQUIRED_CADASTRO_FIELDS:
        if not texto_obrigatorio(getattr(cadastro, field, "")):
            raise HTTPException(status_code=400, detail=f"{field} obrigatorio.")
    cadastro.pais = validar_pais(cadastro.pais)
    cadastro.estado = validar_estado_por_pais(cadastro.pais, cadastro.estado)

    cadastro.credencial_png = gerar_credencial(
        nome=cadastro.nome,
        instituicao=cadastro.instituicao,
        sigla=cadastro.sigla or "",
        cidade=cadastro.cidade,
        estado=cadastro.estado,
        pais=cadastro.pais,
    )
    try:
        db.commit()
        db.refresh(cadastro)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Este e-mail ja esta cadastrado.")
    return cadastro

@app.delete("/api/admin/cadastro/{cadastro_id}")
def deletar_cadastro(cadastro_id: int, db: Session = Depends(get_db), admin: str = Depends(require_admin)):
    """Remove um cadastro do banco."""
    cadastro = db.query(Cadastro).filter(Cadastro.id == cadastro_id).first()
    if not cadastro:
        raise HTTPException(status_code=404, detail="Cadastro não encontrado.")
    
    db.delete(cadastro)
    db.commit()
    return {"status": "ok", "mensagem": f"Cadastro de {cadastro.nome} removido."}

@app.get("/api/admin/stats")
def estatisticas(db: Session = Depends(get_db), admin: str = Depends(require_admin)):
    """Retorna estatísticas gerais."""
    total = db.query(Cadastro).count()
    impressas = db.query(Cadastro).filter(Cadastro.credencial_impressa == True).count()
    pendentes = total - impressas
    return {"total": total, "impressas": impressas, "pendentes": pendentes}

@app.get("/api/admin/dashboard")
def dashboard(db: Session = Depends(get_db), admin: str = Depends(require_admin)):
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

@app.get("/{full_path:path}", include_in_schema=False)
def servir_frontend(full_path: str):
    """Serve o build do frontend, quando gerado em frontend/dist."""
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="Not Found")

    index_file = FRONTEND_DIST / "index.html"
    requested_file = FRONTEND_DIST / full_path

    if requested_file.is_file():
        return FileResponse(requested_file)

    if index_file.is_file():
        return FileResponse(index_file)

    raise HTTPException(
        status_code=404,
        detail="Frontend build nao encontrado. Rode npm run build em frontend.",
    )
