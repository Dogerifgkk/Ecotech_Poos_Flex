# Evidencia de pruebas · sqlite 3.53.1
Ejecutado: 2026-12-17 18:18

| Caso | Esperado | Observado | Resultado |
|---|---|---|---|
| Registro inicial pendiente | Los dos registros nacen pendientes | pendiente / pendiente | OK |
| Acceso y propietario | Empleado no aprueba ni modifica registros ajenos; BD sin cambios | aprobar: Acción solo para administrador. / corregir ajeno: No existe un registro tuyo con ese ID. | OK |
| Rechazo exige motivo | Sin motivo se rechaza la operación | El motivo del rechazo es obligatorio. | OK |
| Rechazo visible con motivo | El dueño ve estado y motivo | rechazado / Horas sin respaldo | OK |
| Proyecto con pendientes | El cierre se rechaza y el proyecto sigue activo | No se puede cerrar: quedan 1 registro(s) pendiente(s). | OK |
| Cierre solo administrador | Empleado no puede cerrar | Acción solo para administrador. | OK |
| Corrección y reenvío | El rechazado corregido vuelve a pendiente | pendiente, 3 h | OK |
| Registro aprobado | Se rechaza la modificación y se conserva el registro | Solo se corrigen registros rechazados. | OK |
| Resumen solo aprobadas | Suma solo aprobadas (Ana 2 h); rechazadas no suman | [('Ana Lopez', 2.0), ('Luis Perez', 0.0)] total 2 | OK |
| Cierre válido | Sin pendientes el admin cierra (con rechazados) | estado cerrado | OK |
| Después del cierre | Se bloquean altas, correcciones, revisiones, cambios de equipo y borrado | 5/5 bloqueos | OK |
| Consultas tras el cierre | Resumen y horas siguen disponibles | [('Ana Lopez', 2.0), ('Luis Perez', 0.0)] | OK |
| Resumen solo administrador | Empleado recibe permiso denegado | Acción solo para administrador. | OK |

Para comprobar el reinicio: `py prueba_u4_motores.py --reinicio 4`

