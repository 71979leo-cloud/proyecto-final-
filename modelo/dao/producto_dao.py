from modelo.conexion.conexionbd import ConexionBD

class ProductoDAO:
    def _limpiar_producto(self, row):
        if not row:
            return None
        # Quita espacios sobrantes de char(6) y char(10)
        row["clave"] = row["clave"].strip() if row.get("clave") else ""
        row["unidad"] = row["unidad"].strip() if row.get("unidad") else ""
        # Convierte el tipo money (ej. '$1,250.50') a float limpio para formularios
        precio_raw = str(row.get("precio", "0")).replace("$", "").replace(",", "").strip()
        try:
            row["precio_num"] = float(precio_raw)
        except ValueError:
            row["precio_num"] = 0.0
        return row

    def consultar(self):
        db = ConexionBD()
        try:
            conn = db.conectar()
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM inventarios.fn_consultar_productos();")
                filas = cur.fetchall()
                return [self._limpiar_producto(f) for f in filas]
        finally:
            db.desconectar()

    def buscar(self, clave):
        db = ConexionBD()
        try:
            conn = db.conectar()
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM inventarios.fn_buscar_producto(%s);", (clave.strip(),))
                fila = cur.fetchone()
                return self._limpiar_producto(fila)
        finally:
            db.desconectar()

    def insertar(self, clave, descripcion, unidad, precio, existencia):
        db = ConexionBD()
        try:
            conn = db.conectar()
            with conn.cursor() as cur:
                cur.execute(
                    "CALL inventarios.sp_insertar_producto(%s, %s, %s, %s::numeric::money, %s);",
                    (clave.strip(), descripcion.strip(), unidad.strip(), precio, int(existencia))
                )
            conn.commit()
            return db.avisos[0] if db.avisos else "Operación realizada."
        except Exception as e:
            if db.conn:
                db.conn.rollback()
            raise e
        finally:
            db.desconectar()

    def modificar(self, clave, descripcion, unidad, precio, existencia):
        db = ConexionBD()
        try:
            conn = db.conectar()
            with conn.cursor() as cur:
                cur.execute(
                    "CALL inventarios.sp_modificar_producto(%s, %s, %s, %s::numeric::money, %s);",
                    (clave.strip(), descripcion.strip(), unidad.strip(), precio, int(existencia))
                )
            conn.commit()
            return db.avisos[0] if db.avisos else "Producto actualizado."
        except Exception as e:
            if db.conn:
                db.conn.rollback()
            raise e
        finally:
            db.desconectar()

    def eliminar(self, clave):
        db = ConexionBD()
        try:
            conn = db.conectar()
            with conn.cursor() as cur:
                cur.execute("CALL inventarios.sp_eliminar_producto(%s);", (clave.strip(),))
            conn.commit()
            return db.avisos[0] if db.avisos else "Producto eliminado."
        except Exception as e:
            if db.conn:
                db.conn.rollback()
            raise e
        finally:
            db.desconectar()