from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.database import get_db_connection
from utils.helpers import login_required

bp = Blueprint('productos_controller', __name__)

@bp.route('/')
@login_required
def index():
    conn = get_db_connection()
    productos = conn.execute('SELECT * FROM productos').fetchall()
    conn.close()
    return render_template('productos/list.html', productos=productos)


@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        nombre = request.form['nombre']
        precio = float(request.form['precio'])
        stock = int(request.form['stock'])
        categoria = request.form['categoria']

        conn = get_db_connection()
        conn.execute('INSERT INTO productos (nombre, precio, stock, categoria) VALUES (?, ?, ?, ?)',
                     (nombre, precio, stock, categoria))
        conn.commit()
        conn.close()

        flash('Producto agregado exitosamente.')
        return redirect(url_for('productos_controller.index'))

    return render_template('productos/add.html')

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def editar(id):
    conn = get_db_connection()
    producto = conn.execute('SELECT * FROM productos WHERE id = ?', (id,)).fetchone()

    if request.method == 'POST':
        nombre = request.form['nombre']
        precio = float(request.form['precio'])
        stock = int(request.form['stock'])
        categoria = request.form['categoria']

        conn.execute('UPDATE productos SET nombre = ?, precio = ?, stock = ?, categoria = ? WHERE id = ?',
                     (nombre, precio, stock, categoria, id))
        conn.commit()
        conn.close()

        flash('Producto actualizado correctamente.')
        return redirect(url_for('productos_controller.index'))

    conn.close()
    return render_template('productos/edit.html', producto=producto)

@bp.route('/delete/<int:id>')
@login_required
def eliminar(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM productos WHERE id = ?', (id,))
    conn.commit()
    conn.close()

    flash('Producto eliminado exitosamente.')
    return redirect(url_for('productos_controller.index'))
