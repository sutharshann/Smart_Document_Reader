import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.colors import navy, lightgrey, black
import random
from datetime import datetime, timedelta

# Ensure 'synthetic_docs' directory exists
os.makedirs("synthetic_docs", exist_ok=True)

def generate_account_statement(filename="sample_account_statement.pdf", output_dir="synthetic_docs"):
    doc = SimpleDocTemplate(os.path.join(output_dir, filename))
    styles = getSampleStyleSheet()
    story = []

    # --- Styles ---
    header_style = ParagraphStyle(name='Header', fontSize=18, alignment=TA_CENTER, spaceAfter=14, textColor=navy)
    sub_header_style = ParagraphStyle(name='SubHeader', fontSize=14, alignment=TA_CENTER, spaceAfter=10, textColor=navy)
    body_style = styles['Normal']
    body_left_style = ParagraphStyle(name='BodyLeft', fontSize=10, alignment=TA_LEFT, spaceAfter=6)
    body_right_style = ParagraphStyle(name='BodyRight', fontSize=10, alignment=TA_RIGHT, spaceAfter=6)
    footer_style = ParagraphStyle(name='Footer', fontSize=8, alignment=TA_CENTER, textColor=lightgrey)
    table_style = [('BACKGROUND', (0, 0), (-1, 0), lightgrey),
                   ('TEXTCOLOR', (0, 0), (-1, 0), navy),
                   ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                   ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                   ('FONTSIZE', (0, 0), (-1, 0), 12),
                   ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                   ('BACKGROUND', (0, 1), (-1, -1), lightgrey),
                   ('GRID', (0, 0), (-1, -1), 1, black),
                   ('FONTSIZE', (0, 1), (-1, -1), 10)]

    # --- Data Generation ---
    account_holders = ["Alice Smith", "Bob Johnson", "Charlie Brown", "Diana Prince"]
    account_number = str(random.randint(1000000000, 9999999999))
    address = f"{random.randint(1, 100)} Main St, Anytown, CA {random.randint(10000, 99999)}"
    statement_year = random.randint(2023, 2025)
    statement_start_month_num = random.randint(1, 12)
    # Ensure end month is after start month, potentially in the next year
    month_offset = random.randint(1, 11) # Offset from 1 to 11 months
    statement_end_month_num = (statement_start_month_num + month_offset - 1) % 12 + 1
    
    # Adjust year if end month wraps around
    adjusted_statement_year = statement_year
    if statement_end_month_num < statement_start_month_num:
        adjusted_statement_year += 1

    statement_start_month = datetime(statement_year, statement_start_month_num, 1).strftime('%b')
    statement_end_month = datetime(adjusted_statement_year, statement_end_month_num, 1).strftime('%b')
    statement_period = f"{statement_start_month}–{statement_end_month} {statement_year}"

    opening_balance = round(random.uniform(10000.0, 50000.0), 2)
    closing_balance = round(opening_balance + random.uniform(-5000.0, 15000.0), 2)
    avg_balance = round((opening_balance + closing_balance) / 2, 2)

    transactions = []
    for i in range(random.randint(5, 15)):
        date_delta = timedelta(days=random.randint(0, 300))
        transaction_date = (datetime(statement_year, statement_start_month_num, 1) + date_delta).strftime('%Y-%m-%d')
        description = random.choice(["Groceries", "Utilities", "Salary Deposit", "Online Purchase", "Rent", "Transfer In/Out"])
        amount = round(random.uniform(-1000.0, 1000.0), 2)
        transactions.append([transaction_date, description, f"${amount:,.2f}"])

    status = random.choice(["verified", "pending", "active", "closed"])

    # --- Build Story ---
    story.append(Paragraph("MegaBank Financial Services", header_style))
    story.append(Paragraph("123 Commerce Ave, Metropolis, NY 10001", body_style))
    story.append(Spacer(1, 0.2*inch))

    story.append(Paragraph(f"Account Statement", sub_header_style))
    story.append(Spacer(1, 0.2*inch))

    # Account Info Table
    account_info_data = [
        ["Account Holder:", Paragraph(random.choice(account_holders), body_left_style)],
        ["Account Number:", Paragraph(account_number, body_left_style)],
        ["Statement Period:", Paragraph(statement_period, body_left_style)],
        ["Status:", Paragraph(status.capitalize(), body_left_style)],
    ]
    account_info_table = Table(account_info_data, colWidths=[1.5*inch, 4*inch])
    story.append(account_info_table)
    story.append(Spacer(1, 0.3*inch))

    # Balances Summary
    balance_data = [
        ["Description", "Amount"],
        ["Opening Balance", f"${opening_balance:,.2f}"],
        ["Closing Balance", f"${closing_balance:,.2f}"],
        ["Average Balance", f"${avg_balance:,.2f}"],
    ]
    balance_table = Table(balance_data, colWidths=[2.5*inch, 2.5*inch])
    balance_table.setStyle(table_style)
    story.append(balance_table)
    story.append(Spacer(1, 0.3*inch))

    # Transactions Table
    if transactions:
        transactions_header = ["Date", "Description", "Amount"]
        transactions_data = [transactions_header] + transactions
        transactions_table = Table(transactions_data, colWidths=[1.2*inch, 2.3*inch, 1.5*inch])
        transactions_table.setStyle(table_style)
        story.append(transactions_table)

    # Footer
    story.append(Spacer(1, 0.8*inch))
    story.append(Paragraph("Thank you for banking with MegaBank. For inquiries, please call 1-800-BANK-MEGA.", footer_style))

    doc.build(story)
    print(f"Generated: {os.path.join(output_dir, filename)}")

if __name__ == "__main__":
    print("Generating synthetic account statement PDFs for 12 months...")
    for i in range(12): # Generate 12 sample PDFs
        generate_account_statement(f"sample_account_statement_{i+1}.pdf")
    print("Done generating PDFs.")