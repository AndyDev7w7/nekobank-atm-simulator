# Project Notes

## Decisiones Técnicas
- **FastAPI:** Se eligió por su rapidez, autogeneración de docs (Swagger) y validaciones con Pydantic.
- **SQLite:** Permite persistencia sin necesidad de instalar bases de datos externas, ideal para portafolio/demo.
- **Vanilla JS & CSS:** Se evitó el uso de frameworks frontend (React, Angular) o CSS (Tailwind, Bootstrap) para demostrar dominio de las tecnologías base web, construyendo un SPA ligero desde cero.

## Limitaciones Conocidas
- **Seguridad:** El token de sesión (`token_{cuenta}`) es extremadamente simple y con fines demostrativos. En producción se usaría JWT u OAuth2.
- **Concurrencia:** SQLite puede tener problemas bajo alta concurrencia o locks, pero para la demostración funciona perfectamente.

## Mejoras Futuras
- Implementar JWT real para autenticación.
- Añadir paginación al historial de transacciones.
- Exportar historial a CSV/PDF en el frontend.
