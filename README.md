# NekoBank ATM Simulator

Este proyecto es una demo educativa de portafolio de un simulador de cajero/banca digital. No está diseñado para producción bancaria real.

Este proyecto no usa API keys ni servicios externos. Todo corre localmente con SQLite y datos demo. Por eso la versión pública del repositorio es funcional sin secrets privados.

## Características Técnicas

- **Backend:** Python + FastAPI
- **Base de Datos:** SQLite con persistencia
- **Frontend:** HTML, CSS y JS vanilla (Sin frameworks pesados)
- **Documentación:** Generación automática de .docx con python-docx

## Features

- Login con validación y bloqueo por intentos fallidos.
- Consulta de saldo en tiempo real.
- Depósitos y retiros.
- Transferencias a otras cuentas.
- Historial de transacciones detallado.
- Recibos de operaciones.
- UI Dark mode elegante y responsivo.

## Cómo instalar

1. Clona el repositorio
2. Crea un entorno virtual e instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

## Cómo ejecutar

Ejecuta el siguiente comando en la raíz del proyecto:
```bash
python run.py
```

El servidor iniciará en http://127.0.0.1:8000

## Cuentas Demo

| Cuenta | Usuario | PIN | Saldo Inicial |
|---|---|---|---|
| 100001 | Aiden Dor | 1234 | $2,500,000 |
| 100002 | Fetuccini Guardian | 2222 | $900,000 |
| 100003 | Polar Sentinel | 3333 | $1,200,000 |
| 100004 | Aiko System | 4444 | $5,000,000 |

## Endpoints Principales

- `POST /api/auth/login`: Autenticación.
- `GET /api/me`: Información de usuario.
- `POST /api/deposit`: Depósitos.
- `POST /api/withdraw`: Retiros.
- `POST /api/transfer`: Transferencias.
- `GET /api/transactions`: Historial de operaciones.

## Tests

Para ejecutar las pruebas automáticas, corre:
```bash
pytest
```

## Seguridad y Persistencia

- No se guardan los PIN en texto plano. Se usa Bcrypt para el hash.
- Todos los datos persisten en `backend/data/nekobank.db` incluso tras reiniciar el PC o servidor.
- Las cuentas creadas o actualizadas permanecen estables.
