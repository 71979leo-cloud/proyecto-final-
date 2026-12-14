from modelo.dao.producto_dao import ProductoDAO

dao = ProductoDAO()

print("--- 1. CONSULTAR PRODUCTOS ---")
for p in dao.consultar():
    print(p)

print("\n--- 2. INSERTAR PRODUCTO ---")
print("Respuesta BD:", dao.insertar("PRU99", "Producto consola", "PZA", 99.50, 5))

print("\n--- 3. BUSCAR PRODUCTO PRU99 ---")
print("Encontrado:", dao.buscar("PRU99"))

print("\n--- 4. MODIFICAR PRODUCTO PRU99 ---")
print("Respuesta BD:", dao.modificar("PRU99", "Producto consola editado", "PZA", 120.00, 10))

print("\n--- 5. ELIMINAR PRODUCTO PRU99 ---")
print("Respuesta BD:", dao.eliminar("PRU99"))