"""
Campus Lost and Found Management System
Main Flask application with user-facing routes
"""
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.utils import secure_filename
from functools import wraps
import os
from datetime import datetime

import database as db
from admin import admin_bp

app = Flask(__name__)
app.secret_key = 'campus_lost_found_secret_key_2024'
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Register admin blueprint
app.register_blueprint(admin_bp, url_prefix='/admin')

# Allowed file extensions for image uploads
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ============ Authentication Decorator ============

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ============ Context Processors ============

@app.context_processor
def inject_user():
    """Make user data available in all templates"""
    if 'user_id' in session:
        user = db.get_user_by_id(session['user_id'])
        return {'current_user': user}
    return {'current_user': None}

@app.context_processor
def inject_categories():
    """Make categories available in all templates"""
    categories = [
        'Electronics', 'Books & Documents', 'Clothing', 'Accessories',
        'Keys', 'ID Cards', 'Bags & Wallets', 'Sports Equipment', 'Other'
    ]
    return {'categories': categories}

# ============ Public Routes ============

@app.route('/')
def index():
    """Homepage with recent items"""
    recent_lost = db.get_all_items(item_type='lost', limit=6)
    recent_found = db.get_all_items(item_type='found', limit=6)
    stats = db.get_statistics()
    return render_template('index.html', recent_lost=recent_lost, recent_found=recent_found, stats=stats)

@app.route('/help')
def help_page():
    """Help page with claim instructions"""
    return render_template('help.html')

@app.route('/items')
def browse_items():
    """Browse and search all items"""
    item_type = request.args.get('type', '')
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    
    items = db.get_all_items(
        item_type=item_type if item_type else None,
        category=category if category else None,
        search=search if search else None
    )
    
    return render_template('items.html', items=items, 
                         current_type=item_type, 
                         current_category=category,
                         search_query=search)

@app.route('/item/<int:item_id>')
def item_detail(item_id):
    """View single item details"""
    item = db.get_item_by_id(item_id)
    if not item:
        flash('Item not found.', 'error')
        return redirect(url_for('browse_items'))
    
    claims = []
    user_claimed = False
    is_owner = False
    
    if 'user_id' in session:
        # Check if current user is the owner
        is_owner = item['reporter_id'] == session['user_id']
        
        # Check if current user already claimed
        user_claims = db.get_user_claims(session['user_id'])
        user_claimed = any(c['item_id'] == item_id for c in user_claims)
        
        # If owner, show all claims
        if is_owner:
            claims = db.get_item_claims(item_id)
    
    return render_template('item_detail.html', item=item, claims=claims, 
                         user_claimed=user_claimed, is_owner=is_owner)

# ============ Authentication Routes ============

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        
        user = db.verify_user(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f'Welcome back, {user["username"]}!', 'success')
            
            if user['role'] == 'admin':
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '')
        email = request.form.get('email', '')
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        full_name = request.form.get('full_name', '')
        phone = request.form.get('phone', '')
        
        # Validation
        if not username or not email or not password:
            flash('Please fill in all required fields.', 'error')
        elif password != confirm_password:
            flash('Passwords do not match.', 'error')
        elif len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
        else:
            user_id = db.create_user(username, email, password, full_name, phone)
            if user_id:
                flash('Registration successful! Please login.', 'success')
                return redirect(url_for('login'))
            else:
                flash('Username or email already exists.', 'error')
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

# ============ User Dashboard Routes ============

@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    user_items = db.get_user_items(session['user_id'])
    user_claims = db.get_user_claims(session['user_id'])
    
    # Separate items by type
    lost_items = [i for i in user_items if i['item_type'] == 'lost']
    found_items = [i for i in user_items if i['item_type'] == 'found']
    
    return render_template('dashboard.html', 
                         lost_items=lost_items, 
                         found_items=found_items,
                         claims=user_claims)

@app.route('/report/<item_type>', methods=['GET', 'POST'])
@login_required
def report_item(item_type):
    """Report a lost or found item"""
    if item_type not in ['lost', 'found']:
        flash('Invalid item type.', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        title = request.form.get('title', '')
        description = request.form.get('description', '')
        category = request.form.get('category', '')
        location = request.form.get('location', '')
        date_lost_found = request.form.get('date_lost_found', '')
        
        # Handle image upload
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_path = filename
        
        # Validation
        if not title or not category or not location:
            flash('Please fill in all required fields.', 'error')
        else:
            item_id = db.create_item(
                title=title,
                description=description,
                category=category,
                location=location,
                date_lost_found=date_lost_found,
                item_type=item_type,
                reporter_id=session['user_id'],
                image_path=image_path
            )
            flash(f'{item_type.title()} item reported successfully!', 'success')
            return redirect(url_for('item_detail', item_id=item_id))
    
    return render_template('report_item.html', item_type=item_type)

@app.route('/claim/<int:item_id>', methods=['POST'])
@login_required
def claim_item(item_id):
    """Submit a claim for an item"""
    item = db.get_item_by_id(item_id)
    if not item:
        flash('Item not found.', 'error')
        return redirect(url_for('browse_items'))
    
    if item['reporter_id'] == session['user_id']:
        flash('You cannot claim your own item.', 'error')
        return redirect(url_for('item_detail', item_id=item_id))
    
    message = request.form.get('message', '')
    proof_description = request.form.get('proof_description', '')
    
    if not message or not proof_description:
        flash('Please provide a message and proof of ownership.', 'error')
        return redirect(url_for('item_detail', item_id=item_id))
    
    claim_id = db.create_claim(item_id, session['user_id'], message, proof_description)
    if claim_id:
        flash('Claim submitted successfully! The item owner will review your claim.', 'success')
    else:
        flash('You have already submitted a claim for this item.', 'warning')
    
    return redirect(url_for('item_detail', item_id=item_id))

@app.route('/my-claims')
@login_required
def my_claims():
    """View user's claims"""
    claims = db.get_user_claims(session['user_id'])
    return render_template('my_claims.html', claims=claims)

@app.route('/resolve-claim/<int:claim_id>/<status>')
@login_required
def resolve_claim(claim_id, status):
    """Approve or reject a claim (item owner only)"""
    if status not in ['approved', 'rejected']:
        flash('Invalid status.', 'error')
        return redirect(url_for('dashboard'))
    
    claim = db.get_claim_by_id(claim_id)
    if not claim:
        flash('Claim not found.', 'error')
        return redirect(url_for('dashboard'))
    
    # Verify current user is the item owner
    item = db.get_item_by_id(claim['item_id'])
    if item['reporter_id'] != session['user_id']:
        flash('You are not authorized to resolve this claim.', 'error')
        return redirect(url_for('dashboard'))
    
    db.update_claim_status(claim_id, status)
    flash(f'Claim has been {status}.', 'success')
    return redirect(url_for('item_detail', item_id=claim['item_id']))

@app.route('/delete-item/<int:item_id>')
@login_required
def delete_item(item_id):
    """Delete an item (owner only)"""
    item = db.get_item_by_id(item_id)
    if not item:
        flash('Item not found.', 'error')
        return redirect(url_for('dashboard'))
    
    if item['reporter_id'] != session['user_id'] and session.get('role') != 'admin':
        flash('You are not authorized to delete this item.', 'error')
        return redirect(url_for('dashboard'))
    
    db.delete_item(item_id)
    flash('Item deleted successfully.', 'success')
    return redirect(url_for('dashboard'))

# ============ Error Handlers ============

@app.errorhandler(404)
def page_not_found(e):
    return render_template('error.html', error_code=404, message='Page not found'), 404

@app.errorhandler(500)
def internal_error(e):
    return render_template('error.html', error_code=500, message='Internal server error'), 500

# ============ Run Application ============

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)