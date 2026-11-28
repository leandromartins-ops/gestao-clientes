"""API REST de Gestão de Clientes.

Rotas:
  GET    /api/clientes          -> lista clientes (?busca=, ?incluir_excluidos=true)
  GET    /api/clientes/<id>     -> detalha um cliente
  POST   /api/clientes          -> cadastra um novo cliente
  PUT    /api/clientes/<id>     -> atualiza os dados (exceto CPF/CNPJ)
  DELETE /api/clientes/<id>     -> exclui o cliente (exclusão lógica)
"""
from flask import Flask, jsonify, request

import banco
from validacoes import documento_valido, formatar_documento, somente_digitos, validar_cliente

app = Flask(__name__)
app.json.ensure_ascii = False  # mantém acentos nas respostas
banco.inicializar()


def apresentar(cliente):
    return {**cliente, "documento": formatar_documento(cliente["documento"])}


def erro(status, mensagem, detalhes=None):
    corpo = {"erro": mensagem}
    if detalhes:
        corpo["detalhes"] = detalhes
    return jsonify(corpo), status


def ler_json():
    dados = request.get_json(silent=True)
    return dados if isinstance(dados, dict) else None


@app.get("/api/clientes")
def listar_clientes():
    incluir = request.args.get("incluir_excluidos", "").lower() in ("1", "true", "sim")
    clientes = banco.listar(request.args.get("busca", "").strip(), incluir)
    return jsonify([apresentar(c) for c in clientes])


@app.get("/api/clientes/<int:id_cliente>")
def detalhar_cliente(id_cliente):
    cliente = banco.buscar(id_cliente)
    if not cliente:
        return erro(404, "Cliente não encontrado.")
    return jsonify(apresentar(cliente))


@app.post("/api/clientes")
def cadastrar_cliente():
    dados = ler_json()
    if dados is None:
        return erro(400, "Envie um corpo JSON válido.")
    erros = validar_cliente(dados)
    if erros:
        return erro(400, "Dados inválidos.", erros)
    try:
        id_novo = banco.criar(dados)
    except banco.ErroDuplicidade as e:
        return erro(409, str(e))
    resposta = jsonify(apresentar(banco.buscar(id_novo)))
    resposta.status_code = 201
    resposta.headers["Location"] = f"/api/clientes/{id_novo}"
    return resposta


@app.put("/api/clientes/<int:id_cliente>")
def atualizar_cliente(id_cliente):
    cliente = banco.buscar(id_cliente)
    if not cliente:
        return erro(404, "Cliente não encontrado.")
    dados = ler_json()
    if dados is None:
        return erro(400, "Envie um corpo JSON válido.")
    erros = validar_cliente(dados, atualizacao=True)
    if erros:
        return erro(400, "Dados inválidos.", erros)
    if "documento" in dados:
        documento = dados["documento"] or ""
        if not documento_valido(documento) or somente_digitos(documento) != cliente["documento"]:
            return erro(400, "O CPF/CNPJ não pode ser alterado.")
    try:
        banco.atualizar(id_cliente, dados)
    except banco.ErroDuplicidade as e:
        return erro(409, str(e))
    return jsonify(apresentar(banco.buscar(id_cliente)))


@app.delete("/api/clientes/<int:id_cliente>")
def excluir_cliente(id_cliente):
    if not banco.excluir_logicamente(id_cliente):
        return erro(404, "Cliente não encontrado.")
    return jsonify({"mensagem": "Cliente excluído (exclusão lógica)."})


@app.errorhandler(404)
def rota_inexistente(_):
    return erro(404, "Rota não encontrada.")


@app.errorhandler(405)
def metodo_nao_permitido(_):
    return erro(405, "Método HTTP não permitido nesta rota.")


if __name__ == "__main__":
    app.run(debug=True, port=5001)
