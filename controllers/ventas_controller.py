from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from models.database import get_db_connection
from utils.helpers import login_required
from datetime import datetime
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors

bp = Blueprint('ventas_controller', __name__)

@bp.route('/')
@login_required
def index():
    conn = get_db_connection()
    ventas = conn.execute("""
        SELECT v.id, c.nombre AS cliente_nombre, p.nombre AS producto_nombre,
               v.cantidad, v.subtotal, v.fecha
        FROM ventas v
        JOIN clientes c ON v.id_cliente = c.id
        JOIN productos p ON v.id_producto = p.id
        ORDER BY v.fecha DESC
    """).fetchall()
    conn.close()
    return render_template('ventas/list.html', ventas=ventas)

@bp.route('/agregar', methods=['GET', 'POST'])
@login_required
def agregar():
    conn = get_db_connection()
    clientes = conn.execute('SELECT * FROM clientes').fetchall()
    productos = conn.execute('SELECT * FROM productos').fetchall()

    if request.method == 'POST':
        id_cliente = request.form['id_cliente']
        id_producto = request.form['id_producto']
        cantidad = int(request.form['cantidad'])

        # Obtener precio del producto
        producto = conn.execute('SELECT precio, stock FROM productos WHERE id = ?', (id_producto,)).fetchone()

      
        if not producto:
            flash('Producto no encontrado.')
            return redirect(url_for('ventas_controller.agregar'))

        if cantidad > producto['stock']:
            flash('Stock insuficiente.')
            return redirect(url_for('ventas_controller.agregar'))

        subtotal = cantidad * producto['precio']
        fecha = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Insertar venta
        conn.execute('''
            INSERT INTO ventas (id_cliente, id_producto, cantidad, subtotal, fecha)
            VALUES (?, ?, ?, ?, ?)
        ''', (id_cliente, id_producto, cantidad, subtotal, fecha))

        # Actualizar stock
        nuevo_stock = producto['stock'] - cantidad
        conn.execute('UPDATE productos SET stock = ? WHERE id = ?', (nuevo_stock, id_producto))

        conn.commit()
        conn.close()

        flash('Venta registrada correctamente.')
        return redirect(url_for('ventas_controller.index'))

    conn.close()
    return render_template('ventas/add.html', clientes=clientes, productos=productos)

@bp.route('/reporte')
@login_required
def reporte():
    conn = get_db_connection()
    ventas = conn.execute("""
        SELECT v.id, c.nombre AS cliente, p.nombre AS producto,
               v.cantidad, v.subtotal, v.fecha
        FROM ventas v
        JOIN clientes c ON v.id_cliente = c.id
        JOIN productos p ON v.id_producto = p.id
        ORDER BY v.fecha DESC
    """).fetchall()

    total_diario = conn.execute("""
        SELECT DATE(fecha) as dia, SUM(subtotal) as total
        FROM ventas
        GROUP BY DATE(fecha)
        ORDER BY dia DESC
    """).fetchall()

    conn.close()
    return render_template('ventas/reporte.html', ventas=ventas, total_diario=total_diario)




@bp.route('/reporte_pdf')
@login_required
def reporte_pdf():
    conn = get_db_connection()
    
    # Ventas detalladas
    ventas = conn.execute("""
        SELECT v.id, c.nombre AS cliente, p.nombre AS producto,
               v.cantidad, v.subtotal, v.fecha
        FROM ventas v
        JOIN clientes c ON v.id_cliente = c.id
        JOIN productos p ON v.id_producto = p.id
        ORDER BY v.fecha DESC
    """).fetchall()

    # Totales por día
    total_diario = conn.execute("""
        SELECT DATE(fecha) as dia, SUM(subtotal) as total
        FROM ventas
        GROUP BY DATE(fecha)
        ORDER BY dia DESC
    """).fetchall()
    
    conn.close()

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []

    styles = getSampleStyleSheet()
    titulo = Paragraph("Reporte de Ventas", styles['Title'])

    # Logo a la derecha
    try:
        logo = Image("static/logo.png", width=80, height=50)
        logo.hAlign = 'RIGHT'
        elements.append(logo)
    except:
        pass

    elements.append(titulo)
    elements.append(Spacer(1, 20))

    doc = SimpleDocTemplate(buffer, pagesize=letter,
                        leftMargin=40,  # menos margen izquierdo
                        rightMargin=30,
                        topMargin=50,
                        bottomMargin=30)

    # Tabla de ventas
    data = [['ID', 'Cliente', 'Producto', 'Cantidad', 'SubTotal (Bs)', 'Fecha']]
    for venta in ventas:
        data.append([venta['id'], venta['cliente'], venta['producto'],
                     venta['cantidad'], f"{venta['subtotal']:.2f}", venta['fecha']])

    # Estilo tabla de ventas
    table = Table(data, hAlign='LEFT', colWidths=[40, 150, 90, 60, 80, 105])  

    style = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.black),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
    ])
    table.setStyle(style)
    elements.append(table)
    elements.append(Spacer(1, 20))

    # Tabla de totales por día
    total_data = [['Fecha', 'Total Diario (Bs)']]
    for td in total_diario:
        total_data.append([td['dia'], f"{td['total']:.2f}"])

    total_table = Table(total_data, hAlign='LEFT', colWidths=[200, 200])
    total_style = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.black),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
    ])
    total_table.setStyle(total_style)
    elements.append(Paragraph("Totales por Día", styles['Heading2']))
    elements.append(Spacer(1, 10))
    elements.append(total_table)

    doc.build(elements)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="reporte_ventas.pdf", mimetype="application/pdf")