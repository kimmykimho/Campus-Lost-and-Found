"""
Database module for Campus Lost and Found Management System
Handles SQLite database operations for users, items, and claims
"""
import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

DATABASE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'campus_lost_found.db')

def get_db_connection():
    """Create a database connection with row factory"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize the database with required tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT,
            phone TEXT,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Items table (lost or found items)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            date_lost_found DATE,
            item_type TEXT NOT NULL,
            status TEXT DEFAULT 'active',
            image_path TEXT,
            reporter_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (reporter_id) REFERENCES users (id)
        )
    ''')
    
    # Claims table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS claims (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            claimer_id INTEGER NOT NULL,
            message TEXT,
            proof_description TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            resolved_at TIMESTAMP,
            FOREIGN KEY (item_id) REFERENCES items (id),
            FOREIGN KEY (claimer_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    
    # Create default admin if not exists
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, full_name, role)
            VALUES (?, ?, ?, ?, ?)
        ''', ('admin', 'admin@campus.edu', generate_password_hash('admin123'), 'System Administrator', 'admin'))
        conn.commit()
    
    conn.close()

# ============ User Operations ============

def create_user(username, email, password, full_name=None, phone=None):
    """Create a new user account"""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO users (username, email, password_hash, full_name, phone)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, email, generate_password_hash(password), full_name, phone))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError as e:
        return None
    finally:
        conn.close()

def verify_user(username, password):
    """Verify user credentials and return user data if valid"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()
    
    if user and check_password_hash(user['password_hash'], password):
        return dict(user)
    return None

def get_user_by_id(user_id):
    """Get user by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    return dict(user) if user else None

def get_all_users():
    """Get all users (admin only)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, email, full_name, phone, role, created_at FROM users ORDER BY created_at DESC")
    users = cursor.fetchall()
    conn.close()
    return [dict(u) for u in users]

def update_user_role(user_id, role):
    """Update user role (admin only)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))
    conn.commit()
    conn.close()

def delete_user(user_id):
    """Delete a user (admin only)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id = ? AND role != 'admin'", (user_id,))
    conn.commit()
    conn.close()

# ============ Item Operations ============

def create_item(title, description, category, location, date_lost_found, item_type, reporter_id, image_path=None):
    """Create a new lost or found item"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO items (title, description, category, location, date_lost_found, item_type, reporter_id, image_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (title, description, category, location, date_lost_found, item_type, reporter_id, image_path))
    conn.commit()
    item_id = cursor.lastrowid
    conn.close()
    return item_id

def get_item_by_id(item_id):
    """Get item by ID with reporter info"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT items.*, users.username as reporter_name, users.email as reporter_email
        FROM items
        JOIN users ON items.reporter_id = users.id
        WHERE items.id = ?
    ''', (item_id,))
    item = cursor.fetchone()
    conn.close()
    return dict(item) if item else None

def get_all_items(item_type=None, category=None, status='active', search=None, limit=50):
    """Get all items with optional filters"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = '''
        SELECT items.*, users.username as reporter_name
        FROM items
        JOIN users ON items.reporter_id = users.id
        WHERE 1=1
    '''
    params = []
    
    if item_type:
        query += " AND items.item_type = ?"
        params.append(item_type)
    
    if category:
        query += " AND items.category = ?"
        params.append(category)
    
    if status:
        query += " AND items.status = ?"
        params.append(status)
    
    if search:
        query += " AND (items.title LIKE ? OR items.description LIKE ? OR items.location LIKE ?)"
        search_term = f"%{search}%"
        params.extend([search_term, search_term, search_term])
    
    query += " ORDER BY items.created_at DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    items = cursor.fetchall()
    conn.close()
    return [dict(i) for i in items]

def get_user_items(user_id):
    """Get all items reported by a specific user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT * FROM items WHERE reporter_id = ? ORDER BY created_at DESC
    ''', (user_id,))
    items = cursor.fetchall()
    conn.close()
    return [dict(i) for i in items]

def update_item_status(item_id, status):
    """Update item status"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE items SET status = ? WHERE id = ?", (status, item_id))
    conn.commit()
    conn.close()

def delete_item(item_id):
    """Delete an item"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()

# ============ Claim Operations ============

def create_claim(item_id, claimer_id, message, proof_description):
    """Create a new claim for an item"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if user already claimed this item
    cursor.execute("SELECT * FROM claims WHERE item_id = ? AND claimer_id = ?", (item_id, claimer_id))
    if cursor.fetchone():
        conn.close()
        return None
    
    cursor.execute('''
        INSERT INTO claims (item_id, claimer_id, message, proof_description)
        VALUES (?, ?, ?, ?)
    ''', (item_id, claimer_id, message, proof_description))
    conn.commit()
    claim_id = cursor.lastrowid
    conn.close()
    return claim_id

def get_claim_by_id(claim_id):
    """Get claim by ID with related info"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT claims.*, items.title as item_title, items.item_type,
               users.username as claimer_name, users.email as claimer_email
        FROM claims
        JOIN items ON claims.item_id = items.id
        JOIN users ON claims.claimer_id = users.id
        WHERE claims.id = ?
    ''', (claim_id,))
    claim = cursor.fetchone()
    conn.close()
    return dict(claim) if claim else None

def get_all_claims(status=None):
    """Get all claims with optional status filter"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = '''
        SELECT claims.*, items.title as item_title, items.item_type,
               users.username as claimer_name, users.email as claimer_email
        FROM claims
        JOIN items ON claims.item_id = items.id
        JOIN users ON claims.claimer_id = users.id
    '''
    params = []
    
    if status:
        query += " WHERE claims.status = ?"
        params.append(status)
    
    query += " ORDER BY claims.created_at DESC"
    
    cursor.execute(query, params)
    claims = cursor.fetchall()
    conn.close()
    return [dict(c) for c in claims]

def get_user_claims(user_id):
    """Get all claims made by a specific user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT claims.*, items.title as item_title, items.item_type
        FROM claims
        JOIN items ON claims.item_id = items.id
        WHERE claims.claimer_id = ?
        ORDER BY claims.created_at DESC
    ''', (user_id,))
    claims = cursor.fetchall()
    conn.close()
    return [dict(c) for c in claims]

def get_item_claims(item_id):
    """Get all claims for a specific item"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT claims.*, users.username as claimer_name, users.email as claimer_email
        FROM claims
        JOIN users ON claims.claimer_id = users.id
        WHERE claims.item_id = ?
        ORDER BY claims.created_at DESC
    ''', (item_id,))
    claims = cursor.fetchall()
    conn.close()
    return [dict(c) for c in claims]

def update_claim_status(claim_id, status):
    """Update claim status and resolve item if approved"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    resolved_at = datetime.now() if status in ['approved', 'rejected'] else None
    cursor.execute('''
        UPDATE claims SET status = ?, resolved_at = ? WHERE id = ?
    ''', (status, resolved_at, claim_id))
    
    # If claim is approved, mark item as claimed
    if status == 'approved':
        cursor.execute("SELECT item_id FROM claims WHERE id = ?", (claim_id,))
        claim = cursor.fetchone()
        if claim:
            cursor.execute("UPDATE items SET status = 'claimed' WHERE id = ?", (claim['item_id'],))
    
    conn.commit()
    conn.close()

# ============ Statistics ============

def get_statistics():
    """Get dashboard statistics"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    stats = {}
    
    cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'user'")
    stats['total_users'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM items WHERE item_type = 'lost'")
    stats['total_lost'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM items WHERE item_type = 'found'")
    stats['total_found'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM items WHERE status = 'claimed'")
    stats['total_claimed'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM claims WHERE status = 'pending'")
    stats['pending_claims'] = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM items WHERE status = 'active'")
    stats['active_items'] = cursor.fetchone()[0]
    
    conn.close()
    return stats

# Initialize database when module is imported
init_db()
