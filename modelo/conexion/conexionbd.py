import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()

class ConexionBD:
    def __init__(self):
        self.conn = None
        self.avisos = []

    def _capturar_aviso(self, diag):
        # Guarda el texto del RAISE NOTICE enviado por PostgreSQL
        if diag.message_primary:
            self.avisos.append(diag.message_primary)

    def conectar(self):
        self.avisos = []
        self.conn = psycopg.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            dbname=os.getenv("DB_NAME", "bdempresa"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", ""),
            row_factory=dict_row
        )
        self.conn.add_notice_handler(self._capturar_aviso)
        return self.conn

    def obtener_conexion(self):
        if self.conn is None or self.conn.closed:
            return self.conectar()
        return self.conn

    def desconectar(self):
        if self.conn and not self.conn.closed:
            self.conn.close()