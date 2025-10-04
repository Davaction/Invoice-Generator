from flask import Flask, render_template, request, send_file
from fpdf import FPDF
from io import BytesIO
from datetime import datetime
import os

app = Flask(__name__)


@app.route('/')
def form():
    return render_template('Invoiceform.html')


@app.route('/generate', methods=['POST'])
def generate_invoice():
    company_name = "Commerceline Solutions"
    company_tagline = "Innovative Tech for Modern Business"
    logo_path = os.path.join("logo.png")
    client_name = request.form.get('client_name')
    client_email = request.form.get('client_email')
    items = []
    subtotal = 0

    for i in range(1, 6):
        desc = request.form.get(f'description{i}')
        qty = request.form.get(f'quantity{i}')
        price = request.form.get(f'price{i}')
        if desc and qty and price:
            try:
                qty = int(qty)
                price = float(price)
                line_total = qty * price
                subtotal += line_total
                items.append((desc, qty, price, line_total))
            except ValueError:
                continue

    if not items:
        return "No valid items entered. Please go back and fill out at least one item."

    tax = subtotal * 0.15
    total = subtotal + tax

    pdf = FPDF()
    pdf.add_page()

    if os.path.exists(logo_path):
        pdf.image(logo_path, x=10, y=8, w=30)

    pdf.set_font("Arial", 'B', 18)
    pdf.cell(200, 10, company_name, ln=True, align='C')
    pdf.set_font("Arial", 'I', 12)
    pdf.cell(200, 10, company_tagline, ln=True, align='C')
    pdf.ln(20)

    pdf.set_font("Arial", '', 12)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(
        100, 10, f"Date: {datetime.now().strftime('%Y-%m-%d')}", ln=True, fill=True)
    pdf.cell(100, 10, f"Client: {client_name}", ln=True, fill=True)
    pdf.cell(100, 10, f"Email: {client_email}", ln=True, fill=True)
    pdf.ln(10)

    pdf.set_font("Arial", 'B', 12)
    pdf.set_fill_color(200, 220, 255)
    pdf.cell(80, 10, "Description", border=1, fill=True)
    pdf.cell(30, 10, "Qty", border=1, fill=True)
    pdf.cell(40, 10, "Price", border=1, fill=True)
    pdf.cell(40, 10, "Total", border=1, fill=True)
    pdf.ln()

    pdf.set_font("Arial", '', 12)
    for desc, qty, price, line_total in items:
        pdf.cell(80, 10, desc, border=1)
        pdf.cell(30, 10, str(qty), border=1)
        pdf.cell(40, 10, f"${price:.2f}", border=1)
        pdf.cell(40, 10, f"${line_total:.2f}", border=1)
        pdf.ln()

    pdf.ln(10)
    pdf.set_font("Arial", 'B', 12)
    pdf.set_fill_color(230, 240, 255)
    pdf.set_text_color(0, 0, 80)

    def total_box(label, amount):
        pdf.cell(100, 10, label, border=1, fill=True)
        pdf.cell(90, 10, f"${amount:.2f}", border=1, fill=True, ln=True)

    total_box("Subtotal", subtotal)
    total_box("Tax (15%)", tax)
    total_box("Total", total)

    pdf.ln(20)
    pdf.set_font("Arial", 'I', 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(200, 10, "Thank you for choosing Commerceline Solutions!",
             ln=True, align='C')

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="invoice.pdf", mimetype='application/pdf')


if __name__ == '__main__':
    app.run(debug=True)
