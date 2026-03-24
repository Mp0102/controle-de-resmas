import sqlite3
print("=== CONTROLE DE RESMAS ===")

# -------- FUNÇÕES --------
def init_db():
    conn = sqlite3.connect('banco.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS estoque (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   colaborador TEXT NOT NULL,
                   departamento TEXT NOT NULL,
                   impressora TEXT NOT NULL,
                   quantidade INTEGER,
                   data TEXT NOT NULL
                   )
                   ''' )
    conn.commit()
    conn.row_factory = sqlite3.Row  # transforma o resultado em dicionário
    return conn
    
def registrar_entrada(conn):

    colaborador = input("Colaborador da entrada: ")
    departamento = input("Departamento: ")
    impressora = input("Impressora: ")
    quantidade = int(input("Quantidade de resmas (entrada): "))
    data = input("Data da entrada (dd/mm/aaaa): ")

    cursor = conn.cursor()
    cursor.execute(
        """
                   INSERT INTO estoque
                   (colaborador, departamento, impressora, quantidade, data)
                   VALUES (?,?,?,?,?)
                   """,
                   (colaborador, departamento, impressora, quantidade, data)
    )
    conn.commit()

    print("\n✔ Entrada registrada com sucesso!")

def registrar_saida(conn):

    colaborador = input("Colaborador da saída: ")
    departamento = input("Departamento: ")
    impressora = input("Impressora: ")
    quantidade = int(input("Quantidade de resmas usadas: "))
    data = input("Data da saída (dd/mm/aaaa): ")

    quantidade = quantidade*-1

    cursor = conn.cursor()
    cursor.execute(
        """
                   INSERT INTO estoque
                   (colaborador, departamento, impressora, quantidade, data)
                   VALUES (?,?,?,?,?)
                   """,
                   (colaborador, departamento, impressora, quantidade, data)
    )
    conn.commit()



    print("\n✔ Saída registrada com sucesso!")

def mostrar_historico(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM estoque")
    dados = cursor.fetchall()
    print("\n===== HISTÓRICO DE MOVIMENTAÇÕES =====")
    for linha in dados:
        print(dict(linha))

    conn.close()

def mostrar_estoque(conn):
    estoque_total=calcular_estoque_total(conn)
    print(f"\n📦 ESTOQUE ATUAL: {estoque_total} resmas\n")

def calcular_estoque_total(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(quantidade) AS total FROM estoque")
    resultado = cursor.fetchone()
    conn.close()

    if resultado["total"] is None:
        return 0
    return resultado["total"]

def editar_registro(conn):
    cursor = conn.cursor()

    print("\n===== EDITAR REGISTRO =====")
    cursor.execute("SELECT * FROM estoque")
    registros = cursor.fetchall()

    if not registros:
        print("\n⚠ Nenhum registro para editar!")
        return

    # Mostrar registros
    for r in registros:
        print(dict(r))

    id_alterar = input("\nDigite o ID do registro que deseja editar: ")
    
    if not id_alterar.isdigit():
        print("ID inválido!")
        return

    id_alterar = int(id_alterar)

    # Novos valores
    colaborador = input("Novo colaborador: ")
    departamento = input("Novo departamento: ")
    impressora = input("Nova impressora: ")
    quantidade = int(input("Nova quantidade (use negativo para saída): "))
    data = input("Nova data (dd/mm/aaaa): ")

    cursor.execute("""
        UPDATE estoque
        SET colaborador=?, departamento=?, impressora=?, quantidade=?, data=?
        WHERE id=?
    """, (colaborador, departamento, impressora, quantidade, data, id_alterar))

    conn.commit()
    print("\n✔ Registro atualizado com sucesso!")

def excluir_registro(conn):
    cursor = conn.cursor()

    print("\n===== EXCLUIR REGISTRO =====")
    cursor.execute("SELECT * FROM estoque")
    registros = cursor.fetchall()

    if not registros:
        print("\n⚠ Nenhum registro para excluir!")
        return

    # Mostrar registros
    for r in registros:
        print(dict(r))

    id_excluir = input("\nDigite o ID do registro que deseja excluir: ")

    if not id_excluir.isdigit():
        print("ID inválido!")
        return

    id_excluir = int(id_excluir)

    confirmar = input(f"Tem certeza que deseja excluir o ID {id_excluir}? (s/n): ").lower()
    if confirmar != "s":
        print("❌ Operação cancelada.")
        return

    cursor.execute("DELETE FROM estoque WHERE id=?", (id_excluir,))
    conn.commit()

    print("\n✔ Registro excluído com sucesso!")

# -------- MENU PRINCIPAL --------
opcao = -1
while opcao != 0:
    conn_singleton = init_db()
    print("\nMENU PRINCIPAL")
    print("1 - Registrar entrada")
    print("2 - Registrar saída")
    print("3 - Mostrar estoque")
    print("4 - Mostrar histórico")
    print("5 - Editar registro")
    print("6 - Excluir registro")
    print("0 - Sair")

    get_opcao = input("Escolha uma opção: ")
    if get_opcao.isdigit():
        opcao = int(get_opcao)
        
    if opcao == 1:
        registrar_entrada(conn_singleton)
    elif opcao == 2:
        registrar_saida(conn_singleton)
    elif opcao == 3:
        mostrar_estoque(conn_singleton)
    elif opcao == 4:
        mostrar_historico(conn_singleton)
    elif opcao == 5:
        editar_registro(conn_singleton)
    elif opcao == 6:
        excluir_registro(conn_singleton)
    elif opcao == 0:
        print("\nSaindo... Até mais!")
    else:
        print("\nOpção inválida! Tente novamente.")
        