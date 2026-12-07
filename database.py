import sqlite3
from werkzeug.security import generate_password_hash

DB_NAME = "atelie.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Usuario (
            id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            login TEXT UNIQUE NOT NULL,
            senha_hash TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Insumo (
            id_insumo INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_material TEXT NOT NULL,
            categoria TEXT NOT NULL,
            cor_referencia TEXT NOT NULL,
            unidade_medida TEXT NOT NULL,
            quantidade_atual REAL NOT NULL CHECK(quantidade_atual >= 0),
            estoque_minimo REAL NOT NULL CHECK(estoque_minimo >= 0)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Encomenda (
            id_encomenda INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_cliente TEXT NOT NULL,
            telefone_contato TEXT,
            descricao_peca TEXT NOT NULL,
            especificacoes_cores_medidas TEXT NOT NULL,
            data_entrega TEXT NOT NULL,
            valor_total REAL NOT NULL CHECK(valor_total >= 0),
            sinal_pago REAL NOT NULL CHECK(sinal_pago >= 0),
            status_producao TEXT NOT NULL DEFAULT 'Pendente',
            id_insumo_principal INTEGER,
            FOREIGN KEY (id_insumo_principal) REFERENCES Insumo(id_insumo)
        )
    """)

    # Cria usuária padrão (Eva) se ainda não existir
    cursor.execute("SELECT id_usuario FROM Usuario WHERE login = ?", ("eva",))
    if not cursor.fetchone():
        senha_segura = generate_password_hash("atelie2026")
        cursor.execute(
            "INSERT INTO Usuario (nome, login, senha_hash) VALUES (?, ?, ?)",
            ("Eva Fernandes", "eva", senha_segura)
        )

    conn.commit()
    conn.close()
