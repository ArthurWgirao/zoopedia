from coleta.banco import conectar

CONSULTA_TABELAS = """
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;
"""

def main():
    with conectar() as conexao:
        versao = conexao.execute("SELECT version();").fetchone()[0]
        tabelas = conexao.execute(CONSULTA_TABELAS).fetchall()

    print("Conectado ao", versao.split(",")[0])
    print(f"{len(tabelas)} tabelas encontradas:")
    for (nome,) in tabelas:
        print("-", nome)

if __name__ == "__main__":
    main()