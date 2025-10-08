from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models.notification import Notification

notifications_bp = Blueprint('notifications', __name__, url_prefix='/notifications')


def current_role():
    return getattr(current_user, 'role', None) or 'anonymous'


@notifications_bp.route('/')
@login_required
def list_notifications():
    role = current_role()
    items = Notification.query.filter(Notification.active == True).all()
    visible = [n for n in items if n.role in ('all', role)]
    return render_template('notifications.html', notifications=visible)


@notifications_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_notification():
    if current_role() != 'admin':
        flash('Only super admin can create notifications.', 'error')
        return redirect(url_for('notifications.list_notifications'))

    if request.method == 'POST':
        message = request.form.get('message')
        role = request.form.get('role') or 'all'
        n = Notification(message=message, role=role)
        db.session.add(n)
        db.session.commit()
        flash('Notification created.', 'success')
        return redirect(url_for('notifications.list_notifications'))

    return render_template('notification_form.html')
