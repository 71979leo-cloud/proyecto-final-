from modelo.conexion.conexionbd import ConexionBD

class UsuarioDAO:
    def validar(self, nickname, password):
        db = ConexionBD()
        try:
            conn = db.conectar()
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM mantenimiento.fn_validar_usuario(%s, %s);",
                    (nickname, password)
                )
                return cur.fetchone()  # Devuelve dict {'nickname': ..., 'nombre': ...} o None
        finally:
            db.desconectar() 