"""
Admin module for Campus Lost and Found Management System
Contains admin dashboard routes and management functions
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from functools import wraps

import database as db

admin_bp = Blueprint('admin', __name__, template_folder='templates')

# ============ Admin Authentication Decorator ============

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'warning')
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash('Admin access required.', 'error')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# ============ Admin Dashboard Routes ============

@admin_bp.route('/')
@admin_required
def dashboard():
    """Admin dashboard overview"""
    stats = db.get_statistics()
    recent_items = db.get_all_items(limit=10)
    pending_claims = db.get_all_claims(status='pending')
    return render_template('admin/dashboard.html', stats=stats, 
                         recent_items=recent_items, 
                         pending_claims=pending_claims)

@admin_bp.route('/items')
@admin_required
def manage_items():
    """Manage all items"""
    item_type = request.args.get('type', '')
    category = request.args.get('category', '')
    status = request.args.get('status', '')
    search = request.args.get('search', '')
    
    items = db.get_all_items(
        item_type=item_type if item_type else None,
        category=category if category else None,
        status=status if status else None,
        search=search if search else None,
        limit=100
    )
    
    return render_template('admin/items.html', items=items,
                         current_type=item_type,
                         current_category=category,
                         current_status=status,
                         search_query=search)

@admin_bp.route('/items/<int:item_id>/status/<status>')
@admin_required
def update_item_status(item_id, status):
    """Update item status"""
    if status not in ['active', 'claimed', 'resolved', 'archived']:
        flash('Invalid status.', 'error')
        return redirect(url_for('admin.manage_items'))
    
    db.update_item_status(item_id, status)
    flash('Item status updated successfully.', 'success')
    return redirect(url_for('admin.manage_items'))

@admin_bp.route('/items/<int:item_id>/delete')
@admin_required
def delete_item(item_id):
    """Delete an item"""
    db.delete_item(item_id)
    flash('Item deleted successfully.', 'success')
    return redirect(url_for('admin.manage_items'))

@admin_bp.route('/users')
@admin_required
def manage_users():
    """Manage all users"""
    users = db.get_all_users()
    return render_template('admin/users.html', users=users)

@admin_bp.route('/users/<int:user_id>/role/<role>')
@admin_required
def update_user_role(user_id, role):
    """Update user role"""
    if role not in ['user', 'admin']:
        flash('Invalid role.', 'error')
        return redirect(url_for('admin.manage_users'))
    
    db.update_user_role(user_id, role)
    flash('User role updated successfully.', 'success')
    return redirect(url_for('admin.manage_users'))

@admin_bp.route('/users/<int:user_id>/delete')
@admin_required
def delete_user(user_id):
    """Delete a user"""
    if user_id == session['user_id']:
        flash('You cannot delete your own account.', 'error')
        return redirect(url_for('admin.manage_users'))
    
    db.delete_user(user_id)
    flash('User deleted successfully.', 'success')
    return redirect(url_for('admin.manage_users'))

@admin_bp.route('/claims')
@admin_required
def manage_claims():
    """Manage all claims"""
    status_filter = request.args.get('status', '')
    claims = db.get_all_claims(status=status_filter if status_filter else None)
    return render_template('admin/claims.html', claims=claims, current_status=status_filter)

@admin_bp.route('/claims/<int:claim_id>/<status>')
@admin_required
def resolve_claim(claim_id, status):
    """Approve or reject a claim"""
    if status not in ['approved', 'rejected']:
        flash('Invalid status.', 'error')
        return redirect(url_for('admin.manage_claims'))
    
    db.update_claim_status(claim_id, status)
    flash(f'Claim has been {status}.', 'success')
    return redirect(url_for('admin.manage_claims'))
