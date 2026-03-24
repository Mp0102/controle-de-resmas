from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def db():
    conn = sqlite3.connect("banco.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/entrada", methods=["GET", "POST"])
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

@app.route("/saida", methods=["GET", "POST"])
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

@app.route("/historico")
def historico():
    conn = db()
    dados = conn.execute("SELECT * FROM estoque").fetchall()
    conn.close()
    print(dados)
    return render_template("historico.html", dados=dados)

@app.route("/estoque")
def estoque():
    conn = db()
    total = conn.execute("SELECT SUM(quantidade) AS total FROM estoque").fetchone()["total"]
    conn.close()
    if total is None:
        total = 0
    return render_template("estoque.html", total=total)

@app.route("/editar/<int:editar_id>", methods=["GET", "POST"])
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
    registro = conn.execute("SELECT * FROM estoque where id = ?", (editar_id,)).fetchone()
    conn.close()
    return render_template("editar.html", registro = registro)

@app.route("/excluir/<int:excluir_id>", methods=["GET", "POST"])
def excluir(excluir_id):
    if request.method == "POST":
        conn = db()
        conn.execute("""
            DELETE FROM estoque WHERE id=?""", (excluir_id,)).fetchone()
        conn.commit()
        conn.close()
        return redirect("/historico")
    conn = db()
    registro = conn.execute("SELECT * FROM estoque where id = ?", (excluir_id,)).fetchone()
    conn.close()
    return render_template("excluir.html", registro = registro)

if __name__ == "__main__":
    app.run(debug=True)  

    