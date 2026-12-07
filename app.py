import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import check_password_hash
from database import get_connection, init_db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "chave-local-desenvolvimento-eva")


def login_obrigatorio(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "usuario_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def calcular_saldo(valor_total, sinal_pago):
    return round(max(0.0, float(valor_total) - float(sinal_pago)), 2)


def verificar_estoque_baixo(quantidade_atual, estoque_minimo):
    return float(quantidade_atual) <= float(estoque_minimo)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("login", "").strip()
        senha = request.form.get("senha", "")
        conn = get_connection()
        user = conn.execute("SELECT * FROM Usuario WHERE login = ?", (usuario,)).fetchone()
        conn.close()

        if user and check_password_hash(user["senha_hash"], senha):
            session["usuario_id"] = user["id_usuario"]
            session["usuario_nome"] = user["nome"]
            return redirect(url_for("index"))
        flash("Usuário ou senha incorretos.")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_obrigatorio
def index():
    conn = get_connection()
    encomendas = conn.execute("SELECT * FROM Encomenda ORDER BY data_entrega ASC").fetchall()
    insumos_baixos = conn.execute("SELECT * FROM Insumo WHERE quantidade_atual <= estoque_minimo").fetchall()
    conn.close()
    return render_template("index.html", encomendas=encomendas, insumos_baixos=insumos_baixos)


@app.route("/encomenda/nova", methods=["GET", "POST"])
@login_obrigatorio
def nova_encomenda():
    if request.method == "POST":
        nome_cliente = request.form.get("nome_cliente", "").strip()
        telefone = request.form.get("telefone_contato", "").strip()
        descricao_peca = request.form.get("descricao_peca", "").strip()
        especificacoes = request.form.get("especificacoes", "").strip()
        data_entrega = request.form.get("data_entrega", "").strip()
        valor_total = float(request.form.get("valor_total", 0))
        sinal_pago = float(request.form.get("sinal_pago", 0))

        if not nome_cliente or not descricao_peca or not data_entrega:
            flash("Preencha nome da cliente, peça e data de entrega.")
            return render_template("nova_encomenda.html")

        if sinal_pago < 0 or valor_total < 0 or sinal_pago > valor_total:
            flash("Confira os valores: o sinal não pode ser negativo nem maior que o total.")
            return render_template("nova_encomenda.html")

        conn = get_connection()
        conn.execute("""
            INSERT INTO Encomenda (
                nome_cliente, telefone_contato, descricao_peca,
                especificacoes_cores_medidas, data_entrega, valor_total, sinal_pago
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (nome_cliente, telefone, descricao_peca, especificacoes, data_entrega, valor_total, sinal_pago))
        conn.commit()
        conn.close()
        flash("Encomenda salva com sucesso!")
        return redirect(url_for("index"))

    return render_template("nova_encomenda.html")


@app.route("/encomenda/<int:id_encomenda>/quitar", methods=["POST"])
@login_obrigatorio
def quitar_saldo(id_encomenda):
    conn = get_connection()
    conn.execute("UPDATE Encomenda SET sinal_pago = valor_total WHERE id_encomenda = ?", (id_encomenda,))
    conn.commit()
    conn.close()
    flash("Saldo quitado com sucesso!")
    return redirect(url_for("index"))


@app.route("/encomenda/<int:id_encomenda>/concluir", methods=["POST"])
@login_obrigatorio
def concluir_encomenda(id_encomenda):
    conn = get_connection()
    conn.execute("UPDATE Encomenda SET status_producao = 'Concluído' WHERE id_encomenda = ?", (id_encomenda,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))


@app.route("/estoque", methods=["GET", "POST"])
@login_obrigatorio
def estoque():
    conn = get_connection()
    if request.method == "POST":
        nome = request.form.get("nome_material", "").strip()
        categoria = request.form.get("categoria", "Linha").strip()
        cor = request.form.get("cor_referencia", "").strip()
        unidade = request.form.get("unidade_medida", "Rolo").strip()
        qtd = float(request.form.get("quantidade_atual", 0))
        minimo = float(request.form.get("estoque_minimo", 1))
        if nome and cor and qtd >= 0 and minimo >= 0:
            conn.execute("""
                INSERT INTO Insumo (
                    nome_material, categoria, cor_referencia,
                    unidade_medida, quantidade_atual, estoque_minimo
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (nome, categoria, cor, unidade, qtd, minimo))
            conn.commit()

    insumos = conn.execute("SELECT * FROM Insumo ORDER BY nome_material ASC").fetchall()
    lista_compras = [i for i in insumos if verificar_estoque_baixo(i["quantidade_atual"], i["estoque_minimo"])]
    conn.close()
    return render_template("estoque.html", insumos=insumos, lista_compras=lista_compras)


@app.route("/estoque/<int:id_insumo>/ajustar", methods=["POST"])
@login_obrigatorio
def ajustar_estoque(id_insumo):
    delta = float(request.form.get("delta", 0))
    conn = get_connection()
    conn.execute(
        "UPDATE Insumo SET quantidade_atual = MAX(0, quantidade_atual + ?) WHERE id_insumo = ?",
        (delta, id_insumo)
    )
    conn.commit()
    conn.close()
    return redirect(url_for("estoque"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)

init_db()
