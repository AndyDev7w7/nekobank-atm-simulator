# Project Notes - NekoBank ATM

## Decisiones tecnicas

- FastAPI se usa para exponer una API REST simple y documentable.
- SQLite se usa como base local real para persistencia sin servicios externos.
- El frontend es HTML, CSS y JavaScript vanilla para cumplir la restriccion de
  no usar frameworks pesados.
- Los PIN se guardan con PBKDF2-HMAC-SHA256 y salt aleatoria.
- Las sesiones son tokens demo en memoria para mantener el proyecto educativo y
  sin dependencias de autenticacion externa.
- Las transferencias se ejecutan con una transaccion SQLite que actualiza ambas
  cuentas y registra los dos movimientos.

## Que es demo

- La autenticacion no es de produccion.
- Los tokens no sobreviven reinicios del backend.
- No hay KYC, auditoria regulatoria ni gestion de usuarios reales.
- El limite diario existe en el modelo, pero no aplica una ventana diaria real.
- El sistema usa montos enteros en COP para evitar errores de coma flotante.

## Que no es produccion

Este proyecto no debe usarse para manejar dinero real. Es una demo educativa de
portafolio para ensenar arquitectura full-stack local, persistencia, validacion
de reglas y experiencia de usuario.

## Limitaciones conocidas

- No hay panel administrativo para desbloquear cuentas.
- No existe registro publico de nuevos usuarios desde la UI.
- La concurrencia esta protegida de forma basica por SQLite, no por una capa de
  dominio bancaria avanzada.
- No hay rate limiting ni MFA.
- El recibo se muestra en pantalla y se puede descargar como texto, pero no se
  genera PDF.

## Mejoras futuras

- Agregar desbloqueo administrativo con auditoria.
- Implementar limites diarios reales por fecha.
- Exportar recibos a PDF.
- Agregar busqueda y filtros de historial.
- Ampliar tests de concurrencia y consistencia.
- Agregar modo multi-idioma.
- Crear instalador opcional o script de setup.

## Sin secretos privados

El proyecto funciona localmente con datos demo y SQLite. No usa API keys,
servicios cloud, hosting, cuentas externas ni `.env` obligatorio.
