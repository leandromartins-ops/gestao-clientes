# Gestão de Clientes

Projeto acadêmico com uma interface web e uma API REST em Python, Flask e SQLite. As duas aplicações usam o mesmo arquivo `clientes.db`, criado automaticamente nesta pasta.

## Executar localmente

Use Python 3.12. No PowerShell, abra esta pasta e execute:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Abra a interface em http://127.0.0.1:5000. Em outro terminal, na mesma pasta, inicie a API:

```powershell
.\.venv\Scripts\python.exe api.py
```

A API fica em http://127.0.0.1:5001/api/clientes. O banco compartilhado funciona por padrão. Para usar outro arquivo SQLite, configure `CAMINHO_BANCO` com o mesmo caminho absoluto nos dois terminais.

## API REST

| Método | Rota | Operação |
| --- | --- | --- |
| GET | `/api/clientes` | Listar clientes |
| GET | `/api/clientes/{id}` | Detalhar cliente |
| POST | `/api/clientes` | Cadastrar cliente |
| PUT | `/api/clientes/{id}` | Atualizar dados e status |
| DELETE | `/api/clientes/{id}` | Marcar cliente como Excluído |

A API recebe JSON e dispensa autenticação. Para cadastrar, envie `nome`, `email`, `documento` e `data_nascimento` no formato AAAA-MM-DD. `telefone` e `endereco` são opcionais. Todo cliente começa com status Ativo. Para atualizar, envie os campos obrigatórios do cadastro, com o documento opcional e imutável.

```powershell
$api = 'http://127.0.0.1:5001/api/clientes'
$cliente = @{
    nome = 'Maria Silva'
    email = 'maria@example.com'
    documento = '529.982.247-25'
    data_nascimento = '1990-05-10'
}
$novo = Invoke-RestMethod $api -Method Post -ContentType 'application/json' -Body ($cliente | ConvertTo-Json)
$item = "$api/$($novo.id)"
Invoke-RestMethod $api
Invoke-RestMethod $item
$cliente.status = 'Inadimplente'
Invoke-RestMethod $item -Method Put -ContentType 'application/json' -Body ($cliente | ConvertTo-Json)
Invoke-RestMethod $item -Method Delete
Invoke-RestMethod "${api}?incluir_excluidos=true"
```

A listagem aceita `?busca=texto` e `?incluir_excluidos=true`. A API responde com 400 para dados inválidos, 404 para recurso inexistente e 409 para e-mail ou CPF/CNPJ duplicado.

## Testes

```powershell
.\.venv\Scripts\python.exe testar_sistema.py
.\.venv\Scripts\python.exe testar_api.py
```

As duas suítes usam bancos temporários. O GitHub Actions roda os mesmos testes a cada push e pull request.
