from __future__ import annotations

from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = PROJECT_ROOT / "docs" / "NekoBank_ATM_Documentation.docx"

BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
INK = RGBColor(10, 22, 34)
MUTED = RGBColor(95, 111, 128)
ACCENT = RGBColor(20, 199, 166)
GOLD = RGBColor(184, 122, 31)
TABLE_FILL = "E8EEF5"


def set_run_font(run, *, size: float | None = None, color: RGBColor | None = None, bold=None):
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = tc_pr.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        tc_pr.append(shading)
    shading.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin_name, value in {
        "top": top,
        "start": start,
        "bottom": bottom,
        "end": end,
    }.items():
        node = tc_mar.find(qn(f"w:{margin_name}"))
        if node is None:
            node = OxmlElement(f"w:{margin_name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_width(table, widths: list[float]) -> None:
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    for row in table.rows:
        for index, width in enumerate(widths):
            cell = row.cells[index]
            cell.width = Inches(width)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)


def style_table(table, widths: list[float], header: bool = True) -> None:
    set_table_width(table, widths)
    for row_index, row in enumerate(table.rows):
        for cell in row.cells:
            if header and row_index == 0:
                set_cell_shading(cell, TABLE_FILL)
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                for run in paragraph.runs:
                    set_run_font(run, size=9.5, color=INK, bold=(header and row_index == 0))


def add_para(doc, text: str, *, style: str | None = None, bold=False, color=None, size=None, align=None):
    paragraph = doc.add_paragraph(style=style)
    run = paragraph.add_run(text)
    set_run_font(run, size=size, color=color or INK, bold=bold)
    if align is not None:
        paragraph.alignment = align
    return paragraph


def add_bullets(doc, items: list[str]) -> None:
    for item in items:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.left_indent = Inches(0.375)
        paragraph.paragraph_format.first_line_indent = Inches(-0.188)
        paragraph.paragraph_format.space_after = Pt(4)
        paragraph.paragraph_format.line_spacing = 1.25
        run = paragraph.add_run(item)
        set_run_font(run, size=11, color=INK)


def add_numbered(doc, items: list[str]) -> None:
    for item in items:
        paragraph = doc.add_paragraph(style="List Number")
        paragraph.paragraph_format.left_indent = Inches(0.375)
        paragraph.paragraph_format.first_line_indent = Inches(-0.188)
        paragraph.paragraph_format.space_after = Pt(4)
        paragraph.paragraph_format.line_spacing = 1.25
        run = paragraph.add_run(item)
        set_run_font(run, size=11, color=INK)


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.right_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.25

    for style_name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 18, 10),
        ("Heading 2", 13, BLUE, 14, 7),
        ("Heading 3", 12, DARK_BLUE, 10, 5),
    ]:
        style = styles[style_name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.font.bold = True
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.line_spacing = 1.25

    header = section.header.paragraphs[0]
    header.text = "NekoBank ATM Simulator | Technical Documentation"
    header.paragraph_format.space_after = Pt(0)
    header.runs[0].font.size = Pt(9)
    header.runs[0].font.color.rgb = MUTED

    footer = section.footer.paragraphs[0]
    footer.text = "Local educational demo - FastAPI, SQLite, Vanilla JS"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.runs[0].font.size = Pt(9)
    footer.runs[0].font.color.rgb = MUTED


def add_cover(doc: Document) -> None:
    doc.add_paragraph()
    doc.add_paragraph()
    kicker = add_para(
        doc,
        "Technical Reference Guide",
        bold=True,
        color=GOLD,
        size=11,
        align=WD_ALIGN_PARAGRAPH.CENTER,
    )
    kicker.paragraph_format.space_after = Pt(16)

    title = add_para(
        doc,
        "NekoBank ATM Documentation",
        bold=True,
        color=BLUE,
        size=28,
        align=WD_ALIGN_PARAGRAPH.CENTER,
    )
    title.paragraph_format.space_after = Pt(8)

    subtitle = add_para(
        doc,
        "Simulador local de cajero y banca digital con FastAPI, SQLite y JavaScript vanilla.",
        color=MUTED,
        size=13,
        align=WD_ALIGN_PARAGRAPH.CENTER,
    )
    subtitle.paragraph_format.space_after = Pt(24)

    meta = doc.add_table(rows=4, cols=2)
    meta.style = "Table Grid"
    rows = [
        ("Proyecto", "NekoBank ATM Simulator"),
        ("Autor visual", "Aiden / Andy / Nekophrenic"),
        ("Version", "1.0.0 local demo"),
        ("Fecha", date.today().isoformat()),
    ]
    for row, (label, value) in zip(meta.rows, rows, strict=True):
        row.cells[0].text = label
        row.cells[1].text = value
    style_table(meta, [1.65, 4.65], header=False)

    doc.add_page_break()


def add_overview(doc: Document) -> None:
    doc.add_heading("Descripcion del proyecto", level=1)
    add_para(
        doc,
        "NekoBank ATM Simulator es una aplicacion bancaria educativa que corre "
        "completamente en local. La app permite iniciar sesion con cuentas demo, "
        "consultar saldo, depositar, retirar, transferir, revisar historial y abrir "
        "recibos de transaccion.",
    )
    add_para(
        doc,
        "El proyecto no usa API keys, servicios externos ni hosting. La persistencia "
        "vive en SQLite dentro del proyecto y el seed respeta datos existentes.",
    )

    doc.add_heading("Objetivo", level=1)
    add_para(
        doc,
        "Entregar una base full-stack verificable para portafolio: frontend web, API "
        "REST, base de datos local, reglas bancarias basicas, documentacion y pruebas.",
    )

    doc.add_heading("Tecnologias usadas", level=1)
    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "Capa"
    table.rows[0].cells[1].text = "Tecnologia"
    for layer, technology in [
        ("Backend", "Python + FastAPI"),
        ("Base de datos", "SQLite en archivo local"),
        ("Frontend", "HTML, CSS y JavaScript vanilla"),
        ("Documentacion", "Markdown + Word generado con python-docx"),
        ("Tests", "pytest + FastAPI TestClient"),
    ]:
        cells = table.add_row().cells
        cells[0].text = layer
        cells[1].text = technology
    style_table(table, [1.8, 4.5])


def add_architecture(doc: Document) -> None:
    doc.add_heading("Arquitectura", level=1)
    add_para(
        doc,
        "La aplicacion sirve el frontend desde FastAPI y expone endpoints bajo /api. "
        "El navegador guarda un token demo en localStorage; el backend mantiene la "
        "sesion en memoria y consulta SQLite como fuente de verdad.",
    )
    add_bullets(
        doc,
        [
            "run.py inicializa SQLite, ejecuta seed idempotente e inicia uvicorn.",
            "backend/routes contiene los endpoints REST.",
            "backend/services concentra reglas de negocio y transacciones.",
            "frontend/app.js consume la API y maneja estados de UI.",
            "tests usa una base SQLite temporal aislada.",
        ],
    )

    doc.add_heading("Modelo de base de datos", level=1)
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "Tabla"
    table.rows[0].cells[1].text = "Campos clave"
    table.rows[0].cells[2].text = "Proposito"
    rows = [
        (
            "accounts",
            "account_number, owner_name, pin_hash, balance, failed_attempts, is_blocked",
            "Guarda cuentas, saldos y estado de seguridad.",
        ),
        (
            "transactions",
            "account_id, target_account_id, type, amount, previous_balance, new_balance",
            "Registra cada movimiento y soporta recibos.",
        ),
    ]
    for values in rows:
        cells = table.add_row().cells
        for index, value in enumerate(values):
            cells[index].text = value
    style_table(table, [1.25, 3.0, 2.05])


def add_functionality(doc: Document) -> None:
    doc.add_heading("Funcionalidades", level=1)
    add_bullets(
        doc,
        [
            "Login demo con numero de cuenta y PIN.",
            "Bloqueo tras 3 intentos fallidos.",
            "Dashboard con saldo, estado y ultimos movimientos.",
            "Depositos, retiros y transferencias.",
            "Historial con saldos anterior/nuevo y descripcion.",
            "Recibo visible en pantalla, imprimible y descargable como texto.",
        ],
    )

    doc.add_heading("Reglas de negocio", level=1)
    add_numbered(
        doc,
        [
            "No permitir monto negativo ni cero.",
            "No permitir retiros o transferencias por encima del saldo disponible.",
            "No permitir transferencias a cuentas inexistentes o a la misma cuenta.",
            "No permitir operaciones desde una cuenta bloqueada.",
            "Registrar cada movimiento en SQLite.",
            "Usar transacciones SQLite cuando una operacion afecta dos cuentas.",
            "No guardar PIN en texto plano.",
        ],
    )


def add_api_and_demo(doc: Document) -> None:
    doc.add_heading("Endpoints API", level=1)
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "Metodo"
    table.rows[0].cells[1].text = "Endpoint"
    table.rows[0].cells[2].text = "Uso"
    endpoints = [
        ("GET", "/api/health", "Estado del sistema"),
        ("POST", "/api/auth/login", "Login demo"),
        ("POST", "/api/auth/logout", "Cerrar sesion"),
        ("GET", "/api/me", "Cuenta autenticada"),
        ("GET", "/api/balance", "Saldo actual"),
        ("POST", "/api/deposit", "Depositar"),
        ("POST", "/api/withdraw", "Retirar"),
        ("POST", "/api/transfer", "Transferir"),
        ("GET", "/api/transactions", "Historial"),
        ("GET", "/api/receipt/{transaction_id}", "Recibo"),
    ]
    for values in endpoints:
        cells = table.add_row().cells
        for index, value in enumerate(values):
            cells[index].text = value
    style_table(table, [0.85, 2.65, 2.8])

    doc.add_heading("Cuentas demo", level=1)
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "Cuenta"
    table.rows[0].cells[1].text = "Usuario"
    table.rows[0].cells[2].text = "PIN"
    table.rows[0].cells[3].text = "Saldo inicial"
    accounts = [
        ("100001", "Aiden Dor", "1234", "2500000"),
        ("100002", "Fetuccini Guardian", "2222", "900000"),
        ("100003", "Polar Sentinel", "3333", "1200000"),
        ("100004", "Aiko System", "4444", "5000000"),
    ]
    for values in accounts:
        cells = table.add_row().cells
        for index, value in enumerate(values):
            cells[index].text = value
    style_table(table, [1.1, 2.45, 0.8, 1.95])


def add_execution_and_tests(doc: Document) -> None:
    doc.add_heading("Instrucciones de ejecucion", level=1)
    add_numbered(
        doc,
        [
            "Instalar dependencias con pip install -r requirements.txt.",
            "Ejecutar python run.py desde la raiz del proyecto.",
            "Abrir http://127.0.0.1:8000 en el navegador.",
            "Iniciar sesion con una de las cuentas demo.",
        ],
    )

    doc.add_heading("Evidencia para capturas", level=1)
    add_para(
        doc,
        "Se recomienda capturar: pantalla de login, dashboard, operacion exitosa, "
        "historial y recibo. Estas capturas pueden agregarse al README cuando el "
        "repositorio se publique.",
    )

    doc.add_heading("Plan de pruebas", level=1)
    add_bullets(
        doc,
        [
            "Login correcto e incorrecto.",
            "Bloqueo despues de 3 intentos fallidos.",
            "Depositos validos e invalidos.",
            "Retiros validos y con fondos insuficientes.",
            "Transferencias validas, a cuenta inexistente y a la misma cuenta.",
            "Historial y recibos despues de operaciones.",
            "Persistencia despues de reiniciar backend y PC.",
        ],
    )


def add_close(doc: Document) -> None:
    doc.add_heading("Conclusiones", level=1)
    add_para(
        doc,
        "NekoBank ATM Simulator cumple como demo full-stack local: no depende de "
        "servicios externos, conserva datos en SQLite y demuestra reglas bancarias "
        "basicas con una UI responsiva.",
    )

    doc.add_heading("Mejoras futuras", level=1)
    add_bullets(
        doc,
        [
            "Panel administrativo para desbloqueo y auditoria.",
            "Exportacion de recibos a PDF.",
            "Limites diarios por fecha real.",
            "Filtros de historial y exportacion CSV.",
            "Mayor cobertura de concurrencia y seguridad.",
        ],
    )


def build_document() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    configure_document(doc)
    add_cover(doc)
    add_overview(doc)
    add_architecture(doc)
    add_functionality(doc)
    add_api_and_demo(doc)
    add_execution_and_tests(doc)
    add_close(doc)
    doc.save(OUTPUT_PATH)
    print(f"Generated {OUTPUT_PATH}")


if __name__ == "__main__":
    build_document()
