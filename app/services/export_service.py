from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer


def build_excel_report(transactions, summary, category_summary, month_label, applied_filters):
    workbook = Workbook()

    sheet_summary = workbook.active
    sheet_summary.title = "Resumo"

    title_fill = PatternFill("solid", fgColor="1F2937")
    title_font = Font(color="FFFFFF", bold=True)

    sheet_summary["A1"] = "ControlCash - Relatório Financeiro"
    sheet_summary["A2"] = f"Período: {month_label}"
    sheet_summary["A4"] = "Receitas"
    sheet_summary["B4"] = float(summary["total_income"])
    sheet_summary["A5"] = "Despesas"
    sheet_summary["B5"] = float(summary["total_expense"])
    sheet_summary["A6"] = "Saldo"
    sheet_summary["B6"] = float(summary["balance"])
    sheet_summary["A7"] = "Total de lançamentos"
    sheet_summary["B7"] = summary["total_transactions"]

    sheet_summary["D4"] = "Filtros aplicados"
    sheet_summary["D5"] = f"Tipo: {applied_filters.get('type') or 'Todos'}"
    sheet_summary["D6"] = f"Origem: {applied_filters.get('origin') or 'Todas'}"
    sheet_summary["D7"] = f"Categoria ID: {applied_filters.get('category_id') or 'Todas'}"
    sheet_summary["D8"] = f"Status: {applied_filters.get('status') or 'Todos'}"

    for cell in ["A1", "A4", "A5", "A6", "A7", "D4"]:
        sheet_summary[cell].fill = title_fill
        sheet_summary[cell].font = title_font

    sheet_summary.column_dimensions["A"].width = 24
    sheet_summary.column_dimensions["B"].width = 18
    sheet_summary.column_dimensions["D"].width = 24
    sheet_summary.column_dimensions["E"].width = 24

    sheet_categories = workbook.create_sheet("Categorias")
    headers_categories = ["Categoria", "Receitas", "Despesas", "Saldo"]
    sheet_categories.append(headers_categories)

    for col in range(1, len(headers_categories) + 1):
        cell = sheet_categories.cell(row=1, column=col)
        cell.fill = title_fill
        cell.font = title_font

    for item in category_summary:
        sheet_categories.append([
            item["category"],
            float(item["income"]),
            float(item["expense"]),
            float(item["balance"]),
        ])

    sheet_categories.column_dimensions["A"].width = 28
    sheet_categories.column_dimensions["B"].width = 18
    sheet_categories.column_dimensions["C"].width = 18
    sheet_categories.column_dimensions["D"].width = 18

    sheet_transactions = workbook.create_sheet("Lançamentos")
    headers_transactions = [
        "Data Fluxo",
        "Descrição",
        "Tipo",
        "Origem",
        "Categoria",
        "Cliente/Fornecedor",
        "Valor",
        "Status",
        "Forma de Pagamento",
    ]
    sheet_transactions.append(headers_transactions)

    for col in range(1, len(headers_transactions) + 1):
        cell = sheet_transactions.cell(row=1, column=col)
        cell.fill = title_fill
        cell.font = title_font

    for item in transactions:
        flow_date = item.payment_date or item.due_date or item.launch_date

        sheet_transactions.append([
            flow_date.strftime("%d/%m/%Y") if flow_date else "",
            item.description,
            item.type,
            item.origin,
            item.category.name if item.category else "Sem categoria",
            item.client_supplier or "",
            float(item.amount),
            item.status,
            item.payment_method or "",
        ])

    widths = {
        "A": 14,
        "B": 34,
        "C": 12,
        "D": 18,
        "E": 24,
        "F": 26,
        "G": 14,
        "H": 14,
        "I": 22,
    }

    for column, width in widths.items():
        sheet_transactions.column_dimensions[column].width = width

    buffer = BytesIO()
    workbook.save(buffer)
    buffer.seek(0)
    return buffer


def build_pdf_report(transactions, summary, category_summary, month_label):
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        leftMargin=24,
        rightMargin=24,
        topMargin=24,
        bottomMargin=24,
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("ControlCash - Relatório Financeiro", styles["Title"]))
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(f"Período: {month_label}", styles["Normal"]))
    elements.append(Spacer(1, 12))

    summary_data = [
        ["Receitas", "Despesas", "Saldo", "Lançamentos"],
        [
            f"R$ {summary['total_income']:.2f}",
            f"R$ {summary['total_expense']:.2f}",
            f"R$ {summary['balance']:.2f}",
            str(summary["total_transactions"]),
        ]
    ]

    summary_table = Table(summary_data, colWidths=[130, 130, 130, 130])
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 16))

    elements.append(Paragraph("Resumo por categoria", styles["Heading2"]))
    category_data = [["Categoria", "Receitas", "Despesas", "Saldo"]]

    for item in category_summary:
        category_data.append([
            item["category"],
            f"R$ {item['income']:.2f}",
            f"R$ {item['expense']:.2f}",
            f"R$ {item['balance']:.2f}",
        ])

    if len(category_data) == 1:
        category_data.append(["Sem dados", "-", "-", "-"])

    category_table = Table(category_data, colWidths=[220, 110, 110, 110])
    category_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(category_table)
    elements.append(Spacer(1, 16))

    elements.append(Paragraph("Lançamentos do período", styles["Heading2"]))
    transaction_data = [[
        "Data",
        "Descrição",
        "Tipo",
        "Origem",
        "Categoria",
        "Valor",
        "Status",
    ]]

    for item in transactions[:35]:
        flow_date = item.payment_date or item.due_date or item.launch_date
        transaction_data.append([
            flow_date.strftime("%d/%m/%Y") if flow_date else "",
            item.description[:28],
            item.type,
            item.origin,
            (item.category.name if item.category else "Sem categoria")[:18],
            f"R$ {float(item.amount):.2f}",
            item.status,
        ])

    if len(transaction_data) == 1:
        transaction_data.append(["", "Sem lançamentos", "", "", "", "", ""])

    transaction_table = Table(
        transaction_data,
        colWidths=[65, 180, 65, 90, 110, 85, 80]
    )
    transaction_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F2937")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    elements.append(transaction_table)

    doc.build(elements)
    buffer.seek(0)
    return buffer