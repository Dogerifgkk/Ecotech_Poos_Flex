# Uso de herramientas de IA y validación crítica (criterios 2.1.5 y 3.1.4)

> Bitácora de uso de IA de la Unidad 4. Las filas 2 a 5 describen hechos reales ocurridos al desarrollar. El estudiante debe poder explicarlas en la defensa y completar la fila 6 con su propia propuesta previa.

## 1. Regla del equipo
El código generado por IA no se pega sin revisarlo: se lee, se ejecuta, se prueba
(`py -m unittest test_ecotech -v`) y se decide **adoptar, modificar o descartar** con un criterio
técnico (seguridad, eficiencia, coherencia con el modelo).

## 2. Bitácora

| # | Herramienta | Qué se pidió (prompt) | Qué entregó la IA | Problemas / riesgos detectados | Decisión (adoptar / modificar / descartar) y criterio |
|---|---|---|---|---|---|
| 1 | Claude | "Revisa mi repositorio y créame una carpeta con la actualización de todo lo que falte por implementar del material de estas carpetas (clases U2 y U3, guía de evaluación)." | Revisión del repo contra la guía; carpeta `Ecotech_actualizado` con: `.gitignore` (excluye `*.db` y `*.log`), parser de la API más tolerante a distintos formatos JSON, una prueba nueva, diagrama de clases alineado al código y esta bitácora. | La IA **no pudo consultar la API real** (sin acceso a la red) ni ejecutar bcrypt real; el formato real de `api.boostr.cl` quedó por verificar. | **Modificar/validar:** se adoptó el parser tolerante, pero se verifica con la respuesta real en nuestro equipo y se ajusta si hace falta. Se ejecutaron las 30 pruebas. COMPLETAR: resultado de la prueba con la API real. |
| 2 | Claude | Implementar revisión/corrección de horas y cierre de proyecto en las capas existentes. | Estados del registro y del proyecto, métodos `aprobar/rechazar/corregir`, UPDATE condicional por estado, bloqueo tras cierre y migración de columnas. | Una IA puede mover reglas al menú o permitir doble revisión; se revisó que los permisos estén en servicios y que el cambio de estado sea condicional. | **Adoptar con revisión:** se leyó cada capa, se probó (90 pruebas) y se mantuvo sin CHECK/FK sobre `estado` y `revisado_por` (decisión documentada). |
| 3 | Claude | Prueba de MySQL (`prueba_mysql.py`). | Script que generaba un correo único con `date.today().strftime("%H%M%S%f")`. | Al correrlo en MariaDB falló por correo duplicado: `date` no tiene hora, el sufijo salía siempre en ceros. | **Modificar:** se cambió a `datetime.now()`; el estudiante repitió la prueba y todo pasó. |
| 4 | Claude | Prueba automática del flujo de Luis. | Aserción `len(registros) == 1`. | Los datos semilla ya traen horas de Luis; la aserción era frágil y falló. | **Modificar:** la prueba verifica el estado del registro específico, no la cantidad total. |
| 5 | Claude | Instrucciones de ejecución en el README. | Comando `py persistencia/crear_bd.py`. | Falla con `ModuleNotFoundError` por los imports de paquete. | **Modificar:** se documentó `py -m persistencia.crear_bd` desde `src`. |
| 6 | (completar) | (completar) | (completar) | (completar) | (completar) Propuesta propia previa del estudiante antes de usar IA, comparada con la de la IA. |

## 3. Criterios de seguridad aplicados en el código final

| Riesgo | Qué hace el código | Dónde |
|---|---|---|
| Inyección SQL | Consultas parametrizadas (`?` / `%s`), nunca concatenación | `persistencia/*_dao.py`, `conexion.marcador()` |
| Contraseñas expuestas | Se guarda solo el hash bcrypt con sal; `Usuario.__repr__` no muestra el hash | `servicios/autenticacion.py`, `dominio/usuario.py` |
| Enumeración de usuarios | Mismo mensaje "Usuario o contraseña incorrectos." para usuario inexistente o clave errónea | `presentacion/menu_usuario.py` |
| Falla de BD no debe dar acceso | `ErrorBD` se propaga y el login se rechaza | `servicios/autenticacion.autenticar` |
| Acciones sin permiso | `exigir_admin` / `exigir_sesion` antes de tocar DAO o API (no basta ocultar el menú) | `servicios/permisos.py` |
| Rol elegido por el usuario | Las cuentas nuevas siempre son `empleado`; solo admin crea cuentas | `crear_cuenta_empleado` |
| Llamadas externas colgadas | `timeout=(3, 5)` y `raise_for_status()` | `servicios/api_indicadores.py` |
| API caída o respuesta inválida | `except (RequestException, ValueError)` → respaldo local con la fecha original | `servicios/indicadores.py` |
| Datos externos no confiables | El JSON se convierte en `Indicador`, que valida código, fecha y valor positivo | `dominio/indicador.py` |
| Mensajes que filtran detalles | El usuario ve mensajes genéricos; el detalle va a `ecotech.log` | `presentacion/comun.py`, `main.py` |
| Secretos en el repositorio | `.env`, `*.db` y `*.log` en `.gitignore`; se entrega `.env.example` | `.gitignore` |
| Entradas del usuario | Validación por campo y reintento; ID positivo; código de indicador permitido solo `uf`/`dolar` | `presentacion/comun.py`, `servicios/indicadores.py` |

## 4. Limitaciones conocidas
- La ejecución de `prueba_u4_motores.py` sobre MySQL/MariaDB queda por registrar (ver `Docs/matriz_pruebas.md`).
- No hubo revisor externo en los PR: el trabajo fue individual.
- El correo único se valida en la aplicación, no con restricción UNIQUE en la tabla.
