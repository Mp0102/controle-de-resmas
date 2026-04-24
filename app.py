import datetime
from datetime import datetime

from flask import Flask, render_template, request, redirect, session
import sqlite3
import os
from dotenv import load_dotenv

# Carregar variáveis do .env
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET")

ADMIN_USER = os.getenv("ADMIN_USER")
ADMIN_PASS = os.getenv("ADMIN_PASS")

def db():
    conn = sqlite3.connect("./database/banco.db")
    conn.row_factory = sqlite3.Row
    return conn

# Função de proteção
def login_required(func):
    def wrapper(*args, **kwargs):
        if "usuario" not in session:
            return redirect("/login")
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

# --------------------------
# LOGIN
# --------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form["usuario"]
        senha = request.form["senha"]

        if usuario == ADMIN_USER and senha == ADMIN_PASS:
            session["usuario"] = usuario
            return redirect("/")
        else:
            return render_template("login.html", erro="Credenciais inválidas!")

    return render_template("login.html")

# --------------------------
# LOGOUT
# --------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# --------------------------
# INDEX
# --------------------------
@app.route("/")
@login_required
def index():
    return render_template("index.html")

# --------------------------
# REGISTRAR ENTRADA
# --------------------------
@app.route("/entrada", methods=["GET", "POST"])
@login_required
def entrada():
    if request.method == "POST":
        colaborador = request.form["colaborador"]
        departamento = request.form["departamento"]
        impressora = request.form["impressora"]
        quantidade = int(request.form["quantidade"])
        data = request.form["data"]

        conn = db()
        conn.execute("""
            INSERT INTO estoque (colaborador, departamento, impressora, quantidade, data)
            VALUES (?,?,?,?,?)
        """, (colaborador, departamento, impressora, quantidade, data))
        conn.commit()
        conn.close()
        return redirect("/")

    return render_template("entrada.html")

# --------------------------
# REGISTRAR SAÍDA
# --------------------------
@app.route("/saida", methods=["GET", "POST"])
@login_required
def saida():
    if request.method == "POST":
        colaborador = request.form["colaborador"]
        departamento = request.form["departamento"]
        impressora = request.form["impressora"]
        quantidade = -abs(int(request.form["quantidade"]))
        data = request.form["data"]

        conn = db()
        conn.execute("""
            INSERT INTO estoque (colaborador, departamento, impressora, quantidade, data)
            VALUES (?,?,?,?,?)
        """, (colaborador, departamento, impressora, quantidade, data))
        conn.commit()
        conn.close()
        return redirect("/")

    return render_template("saida.html")

# --------------------------
# HISTÓRICO
# --------------------------
#@app.route("/historico")
#@login_required
#def historico():
    #conn = db()
    #dados = conn.execute("SELECT * FROM estoque").fetchall()
    #conn.close()
   #return render_template("historico.html", dados=dados)
#from datetime import datetime

@app.route("/historico", methods=["GET", "POST"])
@login_required
def historico():
    conn = db()
    cursor = conn.cursor()

    # Capturar filtros (podem vir preenchidos ou vazios)
    data_inicio = request.form.get("data_inicio")
    data_fim = request.form.get("data_fim")
    colaborador = request.form.get("colaborador")
    departamento = request.form.get("departamento")
    impressora = request.form.get("impressora")

    # Base da query
    query = "SELECT * FROM estoque WHERE 1=1"
    params = []

    # Filtros opcionais
    if data_inicio and data_fim:
        query += " AND date(data) BETWEEN ? AND ?"
        params += [data_inicio, data_fim]

    if colaborador and colaborador != "":
        query += " AND colaborador = ?"
        params.append(colaborador)

    if departamento and departamento != "":
        query += " AND departamento = ?"
        params.append(departamento)

    if impressora and impressora != "":
        query += " AND impressora = ?"
        params.append(impressora)

    # Buscar dados filtrados
    cursor.execute(query, params)
    dados = cursor.fetchall()

    # Calcular total filtrado
    total_query = query.replace("SELECT *", "SELECT SUM(quantidade)")
    cursor.execute(total_query, params)
    total_periodo = cursor.fetchone()[0] or 0

    # Carregar listas para preencher SELECTs
    cursor.execute("SELECT DISTINCT colaborador FROM estoque")
    colaboradores = [c[0] for c in cursor.fetchall()]

    cursor.execute("SELECT DISTINCT departamento FROM estoque")
    departamentos = [d[0] for d in cursor.fetchall()]

    cursor.execute("SELECT DISTINCT impressora FROM estoque")
    impressoras = [i[0] for i in cursor.fetchall()]

    return render_template(
        "historico.html",
        dados=dados,
        total_periodo=total_periodo,
        data_inicio=data_inicio,
        data_fim=data_fim,
        colaboradores=colaboradores,
        departamentos=departamentos,
        impressoras=impressoras,
        colaborador=colaborador,
        departamento=departamento,
        impressora=impressora
    )

# --------------------------
# ESTOQUE ATUAL
# --------------------------
@app.route("/estoque")
@login_required
def estoque():
    conn = db()
    total = conn.execute("SELECT SUM(quantidade) AS total FROM estoque").fetchone()["total"]
    conn.close()
    if total is None:
        total = 0
    return render_template("estoque.html", total=total)

# --------------------------
# EDITAR
# --------------------------
@app.route("/editar/<int:editar_id>", methods=["GET", "POST"])
@login_required
def editar(editar_id):
    if request.method == "POST":
        colaborador = request.form["colaborador"]
        departamento = request.form["departamento"]
        impressora = request.form["impressora"]
        quantidade = int(request.form["quantidade"])
        data = request.form["data"]

        conn = db()
        conn.execute("""
            UPDATE estoque
            SET colaborador=?, departamento=?, impressora=?, quantidade=?, data=?
            WHERE id=?
        """, (colaborador, departamento, impressora, quantidade, data, editar_id))
        conn.commit()
        conn.close()
        return redirect("/historico")
    
    conn = db()
    registro = conn.execute("SELECT * FROM estoque WHERE id=?", (editar_id,)).fetchone()
    conn.close()
    return render_template("editar.html", registro=registro)

# --------------------------
# EXCLUIR
# --------------------------
@app.route("/excluir/<int:excluir_id>", methods=["GET", "POST"])
@login_required
def excluir(excluir_id):
    if request.method == "POST":
        conn = db()
        conn.execute("DELETE FROM estoque WHERE id=?", (excluir_id,))
        conn.commit()
        conn.close()
        return redirect("/historico")

    conn = db()
    registro = conn.execute("SELECT * FROM estoque WHERE id=?", (excluir_id,)).fetchone()
    conn.close()
    return render_template("excluir.html", registro=registro)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

    

