import os
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

def create_doc():
    doc = Document()
    
    # Title
    title = doc.add_heading('NekoBank ATM Simulator', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Intro
    doc.add_heading('1. Descripción del Proyecto', level=1)
    doc.add_paragraph('NekoBank ATM Simulator es una aplicación bancaria funcional y local, diseñada como prueba de concepto para demostrar habilidades full-stack. El proyecto incluye autenticación, manejo de saldos, persistencia local y UI en formato Single Page Application (SPA).')

    # Objectives
    doc.add_heading('2. Objetivo', level=1)
    doc.add_paragraph('Construir un simulador bancario demostrativo con un stack ligero, documentado y sin dependencias externas o servicios cloud.')

    # Tech Stack
    doc.add_heading('3. Tecnologías Usadas', level=1)
    doc.add_paragraph('- Backend: Python, FastAPI, SQLAlchemy, Pydantic, Bcrypt.')
    doc.add_paragraph('- Frontend: HTML5, CSS3, Vanilla JavaScript.')
    doc.add_paragraph('- Base de Datos: SQLite.')

    # Architecture
    doc.add_heading('4. Arquitectura y Modelo de Datos', level=1)
    doc.add_paragraph('El sistema sigue un modelo cliente-servidor clásico mediante una API REST.')
    
    doc.add_heading('Tabla Accounts', level=2)
    doc.add_paragraph('Almacena información de los usuarios, incluyendo el hash de sus PIN y su saldo. También lleva la cuenta de intentos fallidos para el bloqueo de seguridad.')

    doc.add_heading('Tabla Transactions', level=2)
    doc.add_paragraph('Registra todos los movimientos (depósitos, retiros y transferencias), manteniendo referencia al saldo anterior y nuevo.')

    # Features
    doc.add_heading('5. Funcionalidades y Reglas de Negocio', level=1)
    doc.add_paragraph('- No se permiten montos negativos ni ceros.')
    doc.add_paragraph('- Retiros y transferencias verifican fondos suficientes.')
    doc.add_paragraph('- Bloqueo de cuenta tras 3 intentos fallidos de PIN.')
    doc.add_paragraph('- Los PIN se almacenan como hashes (Bcrypt).')
    doc.add_paragraph('- Transacciones atómicas (dos operaciones DB si hay transferencia).')

    # Accounts
    doc.add_heading('6. Cuentas Demo', level=1)
    table = doc.add_table(rows=1, cols=4)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Cuenta'
    hdr_cells[1].text = 'Usuario'
    hdr_cells[2].text = 'PIN'
    hdr_cells[3].text = 'Saldo Inicial'
    
    accounts = [
        ('100001', 'Aiden Dor', '1234', '$2,500,000'),
        ('100002', 'Fetuccini Guardian', '2222', '$900,000'),
        ('100003', 'Polar Sentinel', '3333', '$1,200,000'),
        ('100004', 'Aiko System', '4444', '$5,000,000')
    ]
    
    for cuenta, user, pin, saldo in accounts:
        row_cells = table.add_row().cells
        row_cells[0].text = cuenta
        row_cells[1].text = user
        row_cells[2].text = pin
        row_cells[3].text = saldo

    # Instructions
    doc.add_heading('7. Instrucciones de Ejecución', level=1)
    doc.add_paragraph('1. pip install -r requirements.txt')
    doc.add_paragraph('2. python run.py')
    doc.add_paragraph('3. Abrir navegador en http://127.0.0.1:8000')

    # End
    doc.add_heading('8. Conclusiones y Futuro', level=1)
    doc.add_paragraph('El sistema es completamente funcional. Las futuras mejoras incluyen el uso de JWT verdadero y paginación en el historial.')

    # Save
    docs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'docs')
    os.makedirs(docs_dir, exist_ok=True)
    file_path = os.path.join(docs_dir, 'NekoBank_ATM_Documentation.docx')
    doc.save(file_path)
    print(f"Document saved to {file_path}")

if __name__ == "__main__":
    create_doc()
