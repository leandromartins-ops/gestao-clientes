"""Validações de dados do cliente (RNF-03)."""
import re
from datetime import date, datetime

STATUS_VALIDOS = ["Ativo", "Inativo", "Inadimplente", "Excluído"]

_REGEX_EMAIL = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")
_REGEX_DOCUMENTO = re.compile(
    r"(?:[0-9]{11}|[0-9]{14}|[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2}"
    r"|[0-9]{2}\.[0-9]{3}\.[0-9]{3}/[0-9]{4}-[0-9]{2})"
)
_CAMPOS_TEXTO = ("nome", "email", "documento", "data_nascimento",
                 "telefone", "endereco", "status")


def somente_digitos(texto):
    return re.sub(r"\D", "", texto or "")


def email_valido(email):
    return bool(email) and bool(_REGEX_EMAIL.match(email.strip()))


def cpf_valido(cpf):
    cpf = somente_digitos(cpf)
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False
    for tamanho in (9, 10):
        soma = sum(int(cpf[i]) * (tamanho + 1 - i) for i in range(tamanho))
        digito = (soma * 10 % 11) % 10
        if digito != int(cpf[tamanho]):
            return False
    return True


def cnpj_valido(cnpj):
    cnpj = somente_digitos(cnpj)
    if len(cnpj) != 14 or cnpj == cnpj[0] * 14:
        return False
    pesos = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    for tamanho in (12, 13):
        p = pesos[-tamanho:]
        soma = sum(int(cnpj[i]) * p[i] for i in range(tamanho))
        digito = 0 if soma % 11 < 2 else 11 - soma % 11
        if digito != int(cnpj[tamanho]):
            return False
    return True


def documento_valido(doc):
    if not _REGEX_DOCUMENTO.fullmatch(doc.strip()):
        return False
    d = somente_digitos(doc)
    return cpf_valido(d) if len(d) == 11 else cnpj_valido(d)


def formatar_documento(doc):
    d = somente_digitos(doc)
    if len(d) == 11:
        return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}"
    if len(d) == 14:
        return f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:]}"
    return doc


def validar_cliente(dados, atualizacao=False):
    """Valida os dados de um cliente. Retorna lista de mensagens de erro.

    Em atualização o CPF/CNPJ não é exigido (não pode ser alterado - RF-CL04).
    """
    tipos_invalidos = [
        f"O campo {campo} deve ser texto."
        for campo in _CAMPOS_TEXTO
        if dados.get(campo) is not None and not isinstance(dados[campo], str)
    ]
    if tipos_invalidos:
        return tipos_invalidos

    erros = []
    nome = (dados.get("nome") or "").strip()
    if not nome:
        erros.append("O nome completo é obrigatório.")

    email = (dados.get("email") or "").strip()
    if not email:
        erros.append("O e-mail é obrigatório.")
    elif not email_valido(email):
        erros.append("O e-mail informado é inválido.")

    if not atualizacao:
        doc = dados.get("documento") or ""
        if not doc.strip():
            erros.append("O CPF/CNPJ é obrigatório.")
        elif not documento_valido(doc):
            erros.append("O CPF/CNPJ informado é inválido.")

    data = (dados.get("data_nascimento") or "").strip()
    if not data:
        erros.append("A data de nascimento/fundação é obrigatória.")
    else:
        try:
            d = datetime.strptime(data, "%Y-%m-%d").date()
            if d > date.today():
                erros.append("A data de nascimento/fundação não pode ser futura.")
        except ValueError:
            erros.append("A data deve estar no formato AAAA-MM-DD.")

    status = dados.get("status")
    if status is not None and status not in STATUS_VALIDOS:
        erros.append("Status inválido. Use: " + ", ".join(STATUS_VALIDOS) + ".")
    return erros
