import streamlit as st
import pandas as pd
from datetime import date
import base64
import streamlit.components.v1 as components

# -------------------------------------------------
# CONFIGURACIÓN
# -------------------------------------------------
st.set_page_config(page_title="Factura Almeida", layout="wide")

# Ruta fija del logo
DEFAULT_LOGO_PATH ="Logo.jpg"

company_info = {
    "name": "ALMEIDA TRUCKS LLC",
    "subtitle": "Almeida Construction & Remodeling LLC",
    "address": "1270 White Plains Drive",
    "city": "Fayetteville, North Carolina 28312",
    "country": "United States",
    "phone": "910-988-8647",
    "email": "almeidaconstructionremodeling@gmail.com",
}


def get_base64_image(path: str):
    """Convierte una imagen en base64 para poder ponerla en HTML."""
    try:
        with open(path, "rb") as img:
            return base64.b64encode(img.read()).decode()
    except FileNotFoundError:
        return None


logo_base64 = get_base64_image(DEFAULT_LOGO_PATH)

# -------------------------------------------------
# UI PRINCIPAL
# -------------------------------------------------
st.title("Generador de Facturas - Almeida 💼")

if logo_base64:
    st.image(DEFAULT_LOGO_PATH, width=220)
else:
    st.warning("No se encontró el logo en la ruta configurada.")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Datos del cliente")
    client_name = st.text_input("Nombre / Empresa", "Freedom Home Roofing & Solar")
    client_addr = st.text_input("Dirección", "3101 North Elm Street")
    client_city = st.text_input("Ciudad / Estado / ZIP", "Greensboro, North Carolina 27408")
    client_country = st.text_input("País", "United States")
    client_phone = st.text_input("Teléfono", "919-922-0449")
    client_email = st.text_input("Email", "production@freedomhome.com")

with col2:
    st.subheader("Datos de la factura")
    invoice_number = st.text_input("Número de factura", "1320")
    invoice_date = st.date_input("Fecha de factura", value=date.today())
    due_date = st.date_input("Fecha de vencimiento", value=date.today())
    currency = st.selectbox("Moneda", ["USD", "COP"], index=0)

st.markdown("---")

# -------------------------------------------------
# ÍTEMS
# -------------------------------------------------
st.subheader("Ítems")

if "items_df" not in st.session_state:
    st.session_state["items_df"] = pd.DataFrame(
        {
            "Descripción": ["Shingles", "Step Flashing", "Ridge Vent"],
            "Cantidad": [47, 8, 8],
            "Precio": [85.00, 1.50, 13.00],
        }
    )

items_df = st.data_editor(
    st.session_state["items_df"],
    num_rows="dynamic",
    use_container_width=True,
)

items_df["Importe"] = items_df["Cantidad"] * items_df["Precio"]
subtotal = float(items_df["Importe"].sum())
tax_rate = st.number_input("Impuesto (%)", value=0.0, step=0.5)
tax_amount = subtotal * tax_rate / 100
total = subtotal + tax_amount

st.markdown("---")

# -------------------------------------------------
# FACTURA FINAL (HTML)
# -------------------------------------------------
st.subheader("Vista previa de la factura")

rows_html = ""
for _, row in items_df.iterrows():
    rows_html += f"""
      <tr>
        <td style="padding:6px;">{row['Descripción']}</td>
        <td style="padding:6px; text-align:right;">{row['Cantidad']}</td>
        <td style="padding:6px; text-align:right;">${row['Precio']:,.2f}</td>
        <td style="padding:6px; text-align:right;">${row['Importe']:,.2f}</td>
      </tr>
    """

logo_html = f'<img src="data:image/jpg;base64,{logo_base64}" width="200">' if logo_base64 else ""

invoice_body = f"""
<div style="border:1px solid #ddd; padding:30px; max-width:900px; width:900px; font-family: Arial, sans-serif; margin:auto;">

  <div style="display:flex; justify-content:space-between; align-items:flex-start;">
    <div>{logo_html}</div>
    <div style="text-align:right;">
      <h1 style="margin:0;">INVOICE</h1>
      <div><strong>Invoice Number:</strong> {invoice_number}</div>
      <div><strong>Invoice Date:</strong> {invoice_date.strftime('%B %d, %Y')}</div>
      <div><strong>Payment Due:</strong> {due_date.strftime('%B %d, %Y')}</div>
      <div><strong>Amount Due ({currency}):</strong> ${total:,.2f}</div>
    </div>
  </div>

  <hr style="margin:20px 0;">

  <div style="display:flex; justify-content:space-between; margin-bottom:20px;">
    <div>
      <h3 style="margin-bottom:4px;">Bill To</h3>
      <div>{client_name}</div>
      <div>{client_addr}</div>
      <div>{client_city}</div>
      <div>{client_country}</div>
      <div>{client_phone}</div>
      <div>{client_email}</div>
    </div>
    <div style="text-align:right;">
      <h3 style="margin-bottom:4px;">From</h3>
      <div>{company_info['name']}</div>
      <div>{company_info['subtitle']}</div>
      <div>{company_info['address']}</div>
      <div>{company_info['city']}</div>
      <div>{company_info['country']}</div>
      <div>Phone: {company_info['phone']}</div>
      <div>Email: {company_info['email']}</div>
    </div>
  </div>

  <table style="width:100%; border-collapse:collapse; border:1px solid #ccc; font-size:14px;">
    <thead>
      <tr style="background:#ff7878; color:white;">
        <th style="padding:8px; text-align:left;">Items</th>
        <th style="padding:8px; text-align:right;">Quantity</th>
        <th style="padding:8px; text-align:right;">Price</th>
        <th style="padding:8px; text-align:right;">Amount</th>
      </tr>
    </thead>
    <tbody>
      {rows_html}
    </tbody>
  </table>

  <div style="width:100%; display:flex; justify-content:flex-end; margin-top:20px;">
    <table style="border-collapse:collapse; font-size:14px;">
      <tr>
        <td style="padding:4px 12px; text-align:right;"><strong>Subtotal:</strong></td>
        <td style="padding:4px 0; text-align:right;">${subtotal:,.2f}</td>
      </tr>
      <tr>
        <td style="padding:4px 12px; text-align:right;"><strong>Tax ({tax_rate:.1f}%):</strong></td>
        <td style="padding:4px 0; text-align:right;">${tax_amount:,.2f}</td>
      </tr>
      <tr>
        <td style="padding:4px 12px; text-align:right;"><strong>Total:</strong></td>
        <td style="padding:4px 0; text-align:right;"><strong>${total:,.2f}</strong></td>
      </tr>
    </table>
  </div>

</div>
"""

# Para mostrarla dentro de Streamlit
components.html(invoice_body, height=800, scrolling=True)

# HTML completo para descargar y abrir aparte
html_to_download = f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Invoice {invoice_number}</title>
</head>
<body>
{invoice_body}
</body>
</html>
"""

st.download_button(
    label="⬇️ Descargar factura en HTML (para imprimir o guardar en PDF)",
    data=html_to_download,
    file_name=f"invoice_{invoice_number}.html",
    mime="text/html",
)

st.info(
    "Paso para generar PDF limpio:\n"
    "1) Haz clic en 'Descargar factura en HTML'.\n"
    "2) Abre el archivo .html en el navegador.\n"
    "3) CTRL+P → 'Guardar como PDF'.\n"
    "Así no saldrán páginas extra vacías."
)
