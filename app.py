"""Sistema de Gestão de Clientes (interface web)."""
from flask import Flask, flash, redirect, render_template, request, url_for

import banco
from validacoes import STATUS_VALIDOS, formatar_documento, validar_cliente

app = Flask(__name__)
app.secret_key = "chave-secreta-didatica"
app.jinja_env.filters["documento"] = formatar_documento
banco.inicializar()


@app.route("/")
def listar_clientes():
    busca = request.args.get("busca", "").strip()
    mostrar_excluidos = request.args.get("excluidos") == "1"
    clientes = banco.listar(busca, incluir_excluidos=mostrar_excluidos)
    return render_template("lista.html", clientes=clientes, busca=busca,
                           mostrar_excluidos=mostrar_excluidos)


@app.route("/clientes/novo", methods=["GET", "POST"])
def novo_cliente():
    dados = request.form.to_dict() if request.method == "POST" else {}
    if request.method == "POST":
        erros = validar_cliente(dados)
        if not erros:
            try:
                id_novo = banco.criar(dados)
                flash("Cliente cadastrado com sucesso!", "sucesso")
                return redirect(url_for("detalhar_cliente", id_cliente=id_novo))
            except banco.ErroDuplicidade as e:
                erros.append(str(e))
        for e in erros:
            flash(e, "erro")
    return render_template("formulario.html", cliente=dados, edicao=False,
                           status_validos=STATUS_VALIDOS)


@app.route("/clientes/<int:id_cliente>")
def detalhar_cliente(id_cliente):
    cliente = banco.buscar(id_cliente)
    if not cliente:
        flash("Cliente não encontrado.", "erro")
        return redirect(url_for("listar_clientes"))
    return render_template("detalhe.html", cliente=cliente)


@app.route("/clientes/<int:id_cliente>/editar", methods=["GET", "POST"])
def editar_cliente(id_cliente):
    cliente = banco.buscar(id_cliente)
    if not cliente:
        flash("Cliente não encontrado.", "erro")
        return redirect(url_for("listar_clientes"))
    if request.method == "POST":
        dados = request.form.to_dict()
        erros = validar_cliente(dados, atualizacao=True)
        if not erros:
            try:
                banco.atualizar(id_cliente, dados)
                flash("Cliente atualizado com sucesso!", "sucesso")
                return redirect(url_for("detalhar_cliente", id_cliente=id_cliente))
            except banco.ErroDuplicidade as e:
                erros.append(str(e))
        for e in erros:
            flash(e, "erro")
        cliente = {**cliente, **dados}
    return render_template("formulario.html", cliente=cliente, edicao=True,
                           status_validos=STATUS_VALIDOS)


@app.route("/clientes/<int:id_cliente>/excluir", methods=["POST"])
def excluir_cliente(id_cliente):
    """Exclusão lógica: o registro é mantido com status 'Excluído'."""
    if banco.excluir_logicamente(id_cliente):
        flash("Cliente excluído (exclusão lógica; histórico mantido).", "sucesso")
    else:
        flash("Cliente não encontrado.", "erro")
    return redirect(url_for("listar_clientes"))


@app.route("/clientes/<int:id_cliente>/inativar", methods=["POST"])
def inativar_cliente(id_cliente):
    if banco.excluir_logicamente(id_cliente, "Inativo"):
        flash("Cliente inativado.", "sucesso")
    else:
        flash("Cliente não encontrado.", "erro")
    return redirect(url_for("listar_clientes"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
