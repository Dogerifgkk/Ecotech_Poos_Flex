# prueba_mysql.py: comprueba que TODO el recorrido funciona con MySQL.
# Antes: configura tu .env con DB_ENGINE=mysql y crea la base de datos vacía.
# Ejecutar desde src:   py prueba_mysql.py
import sys
from datetime import date, datetime

from persistencia.conexion import ErrorIntegridad, obtener_motor, transaccion

if obtener_motor() != "mysql":
    sys.exit("Esta prueba es para MySQL: pon DB_ENGINE=mysql en tu archivo .env.")

from dominio.indicador import Indicador                          # noqa: E402
from persistencia.crear_bd import crear_tablas                   # noqa: E402
from persistencia.departamento_dao import DepartamentoDAO        # noqa: E402
from persistencia.empleado_dao import EmpleadoDAO                # noqa: E402
from persistencia.indicador_dao import IndicadorDAO              # noqa: E402
from persistencia.semilla import sembrar                         # noqa: E402
from servicios import empleados as emp                           # noqa: E402
from servicios import proyectos as proy                          # noqa: E402
from servicios import tiempo                                     # noqa: E402
from servicios.autenticacion import autenticar                   # noqa: E402

fallas = []


def comprobar(descripcion, condicion):
    print(("OK     " if condicion else "FALLA  ") + descripcion)
    if not condicion:
        fallas.append(descripcion)


def contar(tabla):
    with transaccion() as cursor:
        cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
        return cursor.fetchone()[0]


def lanza(excepcion, funcion):
    try:
        funcion()
    except excepcion:
        return True
    return False


print("== Esquema")
crear_tablas()
crear_tablas()                      # repetir no debe romper nada
with transaccion() as cursor:
    cursor.execute("SHOW TABLES")
    tablas = {fila[0] for fila in cursor.fetchall()}
esperadas = {"departamento", "empleado", "usuario", "indicador",
             "proyecto", "empleado_proyecto", "registro_tiempo"}
comprobar("las 7 tablas existen", esperadas <= tablas)

print("== Semilla")
sembrar()
antes = {t: contar(t) for t in esperadas - {"indicador"}}
sembrar()
despues = {t: contar(t) for t in esperadas - {"indicador"}}
comprobar("la semilla repetida no duplica datos", antes == despues)

print("== Login")
admin = autenticar("admin", "Admin2026!")
ana = autenticar("ana_lopez", "Ana2026!")
comprobar("admin entra con su rol", admin is not None and admin.rol == "admin")
comprobar("empleado entra con su rol", ana is not None and ana.rol == "empleado")
comprobar("clave incorrecta se rechaza", autenticar("admin", "mala") is None)
with transaccion() as cursor:
    cursor.execute("SELECT password_hash FROM usuario WHERE nombre_usuario = 'admin'")
    comprobar("la clave se guarda con hash bcrypt", cursor.fetchone()[0].startswith("$2"))

print("== Empleados (atributos)")
ana_emp = EmpleadoDAO.buscar_por_correo("ana@ecotech.cl")
comprobar("atributos de Ana se leen bien",
          ana_emp.telefono == "+56 9 1234 5678" and ana_emp.salario == 950000.0
          and ana_emp.fecha_inicio_contrato == date(2023, 5, 15)
          and ana_emp.direccion.endswith("Ñuñoa"))
sufijo = datetime.now().strftime("%H%M%S%f")
nuevo = emp.registrar_empleado(admin, "prueba mysql", f"pm{sufijo}@ecotech.cl",
                               direccion="Av. Prueba 1", telefono="+56 9 0000 1111",
                               fecha_inicio_contrato="2025-01-02", salario=123456)
leido = EmpleadoDAO.buscar_por_id(nuevo.id)
comprobar("registrar y leer un empleado nuevo", leido.salario == 123456.0
          and leido.fecha_inicio_contrato == date(2025, 1, 2))
comprobar("actualizar devuelve 1 aunque el valor sea el mismo (FOUND_ROWS)",
          emp.actualizar_empleado(admin, leido, salario=123456) == 1)
emp.actualizar_empleado(admin, leido, salario=200000)
comprobar("actualizar guarda el cambio", EmpleadoDAO.buscar_por_id(nuevo.id).salario == 200000.0)

print("== Departamentos")
soporte = [d for d in DepartamentoDAO.listar() if d.nombre == "Soporte"][0]
comprobar("asignar departamento y repetir",
          emp.asignar_departamento(admin, leido, soporte) == 1
          and emp.asignar_departamento(admin, leido, soporte) == 1)
comprobar("departamento con empleados no se elimina",
          lanza(ErrorIntegridad, lambda: emp.eliminar_departamento(admin, soporte.id)))
vacio = emp.crear_departamento(admin, f"Temporal {sufijo}", "para la prueba")
comprobar("departamento vacío sí se elimina",
          emp.eliminar_departamento(admin, vacio.id) == 1
          and emp.buscar_departamento(admin, vacio.id) is None)
comprobar("consultar con empleados reconstruye la lista",
          any(e.id == nuevo.id for e in emp.consultar_departamento(admin, soporte.id).empleados))

print("== Proyectos")
p = proy.crear_proyecto(admin, f"Proyecto {sufijo}", "prueba", "2026-01-10")
comprobar("crear y leer proyecto",
          proy.consultar_proyecto(admin, p.id).fecha_inicio == date(2026, 1, 10))
comprobar("asignar empleado", proy.asignar_empleado(admin, nuevo.id, p.id) is True)
comprobar("asignar de nuevo no duplica", proy.asignar_empleado(admin, nuevo.id, p.id) is False)
comprobar("proyecto con empleados no se elimina",
          lanza(ErrorIntegridad, lambda: proy.eliminar_proyecto(admin, p.id)))

print("== Registro de tiempo")
cuenta_nueva = {"rol": "empleado", "empleado_id": nuevo.id}   # sesión del empleado nuevo
r = tiempo.registrar_horas(cuenta_nueva, p.id, "2026-01-12", 3.5, "Primera sesión")
comprobar("registrar horas", r.id is not None)
comprobar("pendiente no suma al total", tiempo.mis_horas(cuenta_nueva)[1] == 0)
tiempo.aprobar_registro(admin, r.id)
comprobar("aprobada sí suma al total", tiempo.mis_horas(cuenta_nueva)[1] == 3.5)
comprobar("resumen por proyecto",
          tiempo.resumen_proyecto(admin, p.id)[1] == [("Prueba Mysql", 3.5)])
proy.cerrar_proyecto(admin, p.id)
comprobar("cerrado no admite registros nuevos",
          lanza(ValueError, lambda: tiempo.registrar_horas(cuenta_nueva, p.id, "2026-01-13", 1)))
comprobar("no registra en proyecto ajeno",
          lanza(ValueError, lambda: tiempo.registrar_horas(cuenta_nueva, 1, "2026-01-12", 1)))
comprobar("empleado con horas no se elimina",
          lanza(ErrorIntegridad, lambda: EmpleadoDAO.eliminar(nuevo.id)))

print("== Permisos")
comprobar("empleado no puede crear proyectos",
          lanza(PermissionError, lambda: proy.crear_proyecto(ana, "Intruso")))

print("== Indicadores (guardado con ON DUPLICATE KEY)")
IndicadorDAO.guardar(Indicador("uf", "2026-02-01", 100.0))
IndicadorDAO.guardar(Indicador("uf", "2026-02-01", 100.0))
comprobar("misma fecha dos veces = una fila", IndicadorDAO.contar("uf", "2026-02-01") == 1)
IndicadorDAO.guardar(Indicador("uf", "2026-02-01", 123.5))
comprobar("el valor se actualiza", IndicadorDAO.ultimo("uf").valor == 123.5)

print()
if fallas:
    print(f"RESULTADO: {len(fallas)} comprobación(es) fallaron:")
    for f in fallas:
        print("  -", f)
    sys.exit(1)
print("RESULTADO: todo funciona con MySQL.")
