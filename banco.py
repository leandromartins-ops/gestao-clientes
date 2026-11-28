"""Acesso ao banco de dados relacional (SQLite) - RNF-01."""
import os
import sqlite3

from validacoes import somente_digitos

CAMINHO_BANCO = os.environ.get(
    "CAMINHO_BANCO", os.path.join(os.path.dirname(__file__), "clientes.db")
)

CAMPOS = ["id", "nome", "email", "documento", "data_nascimento",
          "telefone", "endereco", "status"]


class ErroDuplicidade(Exception):
    """CPF/CNPJ ou e-mail já cadastrado."""


def conectar():
    con = sqlite3.connect(CAMINHO_BANCO)
    con.row_factory = sqlite3.Row
    return con


def inicializar():
    with conectar() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                documento TEXT NOT NULL UNIQUE,
                data_nascimento TEXT NOT NULL,
                telefone TEXT,
                endereco TEXT,
                status TEXT NOT NULL DEFAULT 'Ativo'
            )""")


def _para_dict(linha):
    return dict(linha) if linha else None


def listar(busca="", incluir_excluidos=False):
    sql = "SELECT * FROM clientes WHERE 1=1"
    params = []
    if not incluir_excluidos:
        sql += " AND status <> 'Excluído'"
    if busca:
        sql += " AND (nome LIKE ? OR email LIKE ? OR documento LIKE ?)"
        params += [f"%{busca}%", f"%{busca}%", f"%{somente_digitos(busca) or busca}%"]
    sql += " ORDER BY nome COLLATE NOCASE"
    with conectar() as con:
        return [dict(l) for l in con.execute(sql, params)]


def buscar(id_cliente):
    with conectar() as con:
        return _para_dict(con.execute(
            "SELECT * FROM clientes WHERE id = ?", (id_cliente,)).fetchone())


def _checar_duplicidade(con, email, documento=None, ignorar_id=None):
    q = "SELECT 1 FROM clientes WHERE LOWER(email) = LOWER(?) AND id IS NOT ?"
    if con.execute(q, (email, ignorar_id)).fetchone():
        raise ErroDuplicidade("Já existe um cliente cadastrado com este e-mail.")
    if documento:
        q = "SELECT 1 FROM clientes WHERE documento = ? AND id IS NOT ?"
        if con.execute(q, (documento, ignorar_id)).fetchone():
            raise ErroDuplicidade("Já existe um cliente cadastrado com este CPF/CNPJ.")


def criar(dados):
    documento = somente_digitos(dados["documento"])
    email = dados["email"].strip()
    with conectar() as con:
        _checar_duplicidade(con, email, documento)
        cur = con.execute(
            """INSERT INTO clientes
               (nome, email, documento, data_nascimento, telefone, endereco, status)
               VALUES (?, ?, ?, ?, ?, ?, 'Ativo')""",
            (dados["nome"].strip(), email, documento,
             dados["data_nascimento"].strip(),
             (dados.get("telefone") or "").strip(),
             (dados.get("endereco") or "").strip()))
        return cur.lastrowid


def atualizar(id_cliente, dados):
    """Atualiza os dados (exceto CPF/CNPJ). Retorna False se não existir."""
    atual = buscar(id_cliente)
    if not atual:
        return False
    email = dados["email"].strip()
    with conectar() as con:
        _checar_duplicidade(con, email, ignorar_id=id_cliente)
        con.execute(
            """UPDATE clientes SET nome=?, email=?, data_nascimento=?,
               telefone=?, endereco=?, status=? WHERE id=?""",
            (dados["nome"].strip(), email, dados["data_nascimento"].strip(),
             (dados.get("telefone") or "").strip(),
             (dados.get("endereco") or "").strip(),
             dados.get("status") or atual["status"], id_cliente))
    return True


def excluir_logicamente(id_cliente, status="Excluído"):
    """Exclusão lógica (RF-CL05): apenas muda o status, mantendo o histórico."""
    with conectar() as con:
        cur = con.execute("UPDATE clientes SET status=? WHERE id=?",
                          (status, id_cliente))
        return cur.rowcount > 0
