from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.database import get_db_connection
from utils.helpers import login_required

bp = Blueprint('clientes_controller', __name__)

@bp.route('/')
@login_required
def index():
    """Mostrar lista de clientes"""
    conn = get_db_connection()
    clientes = conn.execute('SELECT * FROM clientes ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('clientes/list.html', clientes=clientes)


@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    """Añadir nuevo cliente"""
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form['email']
        telefono = request.form['telefono']

        conn = get_db_connection()
        conn.execute(
            'INSERT INTO clientes (nombre, email, telefono) VALUES (?, ?, ?)',
            (nombre, email, telefono)
        )
        conn.commit()
        conn.close()
        flash('✅ Cliente agregado correctamente.')
        return redirect(url_for('clientes_controller.index'))

    return render_template('clientes/add.html')

@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    """Editar cliente existente"""
    conn = get_db_connection()
    cliente = conn.execute('SELECT * FROM clientes WHERE id = ?', (id,)).fetchone()

    if not cliente:
        flash('Cliente no encontrado.')
        return redirect(url_for('clientes_controller.index'))

    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form['email']
        telefono = request.form['telefono']

        conn.execute('''
            UPDATE clientes
            SET nombre = ?, email = ?, telefono = ?
            WHERE id = ?
        ''', (nombre, email, telefono, id))
        conn.commit()
        conn.close()
        flash('✏️ Cliente actualizado correctamente.')
        return redirect(url_for('clientes_controller.index'))

    conn.close()
    return render_template('clientes/edit.html', cliente=cliente)


@bp.route('/delete/<int:id>')
@login_required
def delete(id):
    """Eliminar cliente"""
    conn = get_db_connection()
    conn.execute('DELETE FROM clientes WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('🗑️ Cliente eliminado correctamente.')
    return redirect(url_for('clientes_controller.index'))
    