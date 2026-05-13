# Testes

Este projeto agora tem uma suite de testes automatizados para o backend com `pytest` e `TestClient` do FastAPI.

## Dependencias

No backend, instale as dependencias de desenvolvimento:

```powershell
cd E:\cadastro-vila\backend
pip install -r requirements-dev.txt
```

Se preferir instalar manualmente:

```powershell
cd E:\cadastro-vila\backend
pip install -r requirements.txt
pip install pytest httpx
```

## Ambiente de Teste

Os testes configuram automaticamente estas variaveis antes de importar o app:

```env
ADMIN_USERNAME=admin_test
ADMIN_PASSWORD=admin_test_password
SECRET_KEY=test-secret-key
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

Eles tambem apontam `DATABASE_URL` para um SQLite temporario criado pelo `pytest`, entao o arquivo real `backend/vilacafe.db` nao e usado.

## Rodar Testes do Backend

```powershell
cd E:\cadastro-vila\backend
pytest -v
```

## O Que Esta Coberto

- `test_public_cadastro.py`: health check, cadastro publico valido, credencial gerada, e-mail duplicado e payload invalido.
- `test_auth.py`: login admin valido, senha invalida e payload invalido.
- `test_admin_protection.py`: rotas `/api/admin/*` bloqueadas sem token ou com token invalido.
- `test_admin_cadastros.py`: listagem admin autenticada, estatisticas, dashboard e erro 404 ao remover cadastro inexistente.
- `test_credencial_status.py`: obtencao da credencial PNG autenticada, PDF da etiqueta autenticado, 404 para credencial inexistente, marcar como impressa e desmarcar para pendente.

## Frontend

Nao foi adicionada uma suite Vitest neste momento para evitar mudancas maiores em dependencias e lockfile. O comportamento critico do frontend depende principalmente dos contratos HTTP ja cobertos no backend.

Para adicionar testes de frontend depois, o caminho recomendado e:

```powershell
cd E:\cadastro-vila\frontend
npm install -D vitest @testing-library/react @testing-library/user-event @testing-library/jest-dom jsdom
```

Depois, configurar `test` no `package.json` e criar testes para:

- tela de login do `AdminPage` sem token;
- chamada para `/api/auth/login`;
- exibicao do painel apos login;
- logout limpando `localStorage`;
- botao de voltar para pendente em cadastro impresso;
- retorno 401 limpando token e voltando ao login.

## Falhas Comuns

- `ModuleNotFoundError`: rode os testes a partir de `backend` ou instale as dependencias com `requirements-dev.txt`.
- `RuntimeError` ou erro de importacao do FastAPI/TestClient: confira se `httpx` esta instalado.
- Erro relacionado a `email_validator`: rode `pip install -r requirements-dev.txt` ou instale `email-validator`.
- Teste de credencial falhando por Pillow/fonte/imagem/PDF: confira se as dependencias de `requirements.txt` foram instaladas e se os arquivos usados por `credential.py` existem no projeto.
- `401` em testes autenticados: confirme se o teste esta usando o fixture `auth_headers`.

## E-mail e LGPD

O backend valida e-mail com `EmailStr`, usando a dependencia `email-validator`. Antes de salvar, importar ou editar, o e-mail e normalizado com `strip().lower()`.

O campo `email` no modelo possui restricao unica:

```python
email = Column(String, nullable=False, unique=True, index=True)
```

O aceite LGPD e obrigatorio no cadastro publico. Quando aceito, o backend salva:

- `aceitou_lgpd = True`
- `lgpd_aceite_em = data/hora do aceite`

Na importacao CSV, o sistema nao marca aceite LGPD automaticamente. Se o CSV nao tiver uma coluna reconhecida como `lgpd`, `aceitou_lgpd` ou `aceite lgpd`, o registro importado fica com `aceitou_lgpd = False` e `lgpd_aceite_em = None`, e a previa exibe aviso.

Bancos antigos podem precisar de ajuste. O backend tenta adicionar as colunas LGPD de forma nao destrutiva e criar um indice unico para `email`. Se ja existirem e-mails duplicados no banco, a criacao do indice unico pode falhar; nesse caso, remova/mescle duplicados manualmente ou recrie/migre o banco antes de usar a restricao unica.

## Importacao CSV no Admin

O painel administrativo aceita importacao de cadastros por CSV em `Importar CSV`.

Campos reconhecidos:

- `nome`
- `instituicao`
- `email`
- `cpf`
- `genero`
- `cidade`
- `estado`
- `pais`
- `toma_cafe_especial`
- `quantas_xicaras`

Cabecalhos comuns tambem sao aceitos, como `nome completo`, `instituição`, `universidade`, `empresa`, `e-mail` e `país`.

Campos obrigatorios:

- `nome`
- `instituicao`
- `email`
- `cpf`
- `genero`
- `cidade`
- `pais`
- `toma_cafe_especial`

O campo `estado` e obrigatorio apenas quando `pais` for Brasil. Nesse caso, o valor deve ser uma UF ou nome valido de estado brasileiro. Para paises diferentes de Brasil, `estado` pode ficar vazio.

Exemplo:

```csv
nome,instituicao,email,cpf,genero,cidade,estado,pais,toma_cafe_especial,quantas_xicaras
Maria Silva,UFU,maria@example.com,,Feminino,Uberlandia,MG,Brasil,Sim,2
Joao Souza,UNIPAM,joao@example.com,,Masculino,Patos de Minas,MG,Brasil,Nao,
Giulia Rossi,Universita,giulia@example.com,,Feminino,Roma,,Italia,Sim,
```

Fluxo de uso:

1. Entre em `/admin`.
2. Clique em `Importar CSV`.
3. Selecione o arquivo `.csv`.
4. Clique em `Pre-validar CSV`.
5. Revise status, erros, avisos e desmarque linhas que nao devem ser importadas.
6. Clique em confirmar para inserir apenas as linhas selecionadas.

Linhas com erro ou duplicadas nao ficam selecionadas por padrao. A confirmacao revalida os dados antes de gravar e gera a credencial PNG para cada cadastro criado.

## Edicao e Exclusao no Admin

Na tabela de cadastros:

- O botao de lapis abre a edicao dos campos principais do cadastro.
- Ao salvar uma edicao, a credencial PNG e regenerada.
- Se o e-mail editado ja existir em outro cadastro, a API retorna `409`.
- O botao de lixeira pede confirmacao antes de excluir.

## Etiqueta de Impressao

A etiqueta gerada pelo backend usa o tamanho fisico de 62 mm x 29 mm em 300 dpi, com PNG aproximado de 732 x 343 px e fundo transparente.

A etiqueta imprime somente quatro linhas textuais, alinhadas a esquerda:

- `nome`
- `instituicao`
- `cidade`
- `pais`

Arquivo de logo usado na etiqueta:

```text
figuras/logo_preto_branco.png
```

Esse arquivo e um placeholder preto simples. Para substituir pela logo final, mantenha o mesmo nome e caminho. O backend carregara a nova imagem automaticamente na proxima geracao de etiqueta. Se o arquivo estiver ausente, a etiqueta usa um texto simples `VILLA` como fallback.

No admin, a visualizacao da etiqueta tem duas opcoes:

- `Imprimir`: abre a impressao direta pelo navegador em uma janela limpa com a etiqueta.
- `Baixar PDF`: baixa um PDF nativo da etiqueta com uma pagina no tamanho real de 62 mm x 29 mm.

O botao de impressao direta usa este tamanho de pagina:

```css
@page { size: 62mm 29mm; margin: 0; }
```

O PDF e gerado pelo endpoint autenticado:

```text
GET /api/admin/credencial/{cadastro_id}/pdf
```

Para imprimir pelo navegador ou pelo PDF, use escala 100%, tamanho real e sem ajustar a pagina. O navegador ou driver da impressora ainda pode aplicar margens ou alterar escala dependendo da configuracao; quando a impressao direta pelo Chrome nao respeitar o tamanho, use o botao `Baixar PDF`.
