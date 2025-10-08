# routes/admin.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
from extensions import db
from models.resource import Resource

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
def dashboard():
    return "Admin Dashboard"

@admin_bp.route('/users')
def users():
    return "Manage Users"


@admin_bp.route('/resources', methods=['GET', 'POST'])
def manage_resources():
    if request.method == 'POST':
        title = (request.form.get('title') or '').strip()
        description = request.form.get('description') or ''
        price_inr = int(request.form.get('price_inr') or 0)
        image_url = request.form.get('image_url') or ''
        buy_url = request.form.get('buy_url') or ''
        active = True if request.form.get('active') == 'on' else False
        if not title:
            flash('Title is required', 'error')
            return redirect(url_for('admin.manage_resources'))
        r = Resource(title=title, description=description, price_inr=price_inr, image_url=image_url, buy_url=buy_url, active=active)
        db.session.add(r)
        db.session.commit()
        flash('Resource added', 'success')
        return redirect(url_for('admin.manage_resources'))

    items = Resource.query.order_by(Resource.created_at.desc()).all()
    return render_template('admin_resources.html', items=items)

@admin_bp.route('/resources/<int:res_id>/toggle', methods=['POST'])
def toggle_resource(res_id):
    item = Resource.query.get_or_404(res_id)
    item.active = not bool(item.active)
    db.session.commit()
    flash('Resource status updated', 'success')
    return redirect(url_for('admin.manage_resources'))

@admin_bp.route('/resources/<int:res_id>/delete', methods=['POST'])
def delete_resource(res_id):
    item = Resource.query.get_or_404(res_id)
    db.session.delete(item)
    db.session.commit()
    flash('Resource deleted', 'success')
    return redirect(url_for('admin.manage_resources'))

