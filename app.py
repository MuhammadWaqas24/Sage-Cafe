from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from authlib.integrations.flask_client import OAuth
import sqlite3
from datetime import datetime, timedelta
import json
import random
import string
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# Flask-Login setup
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# OAuth setup
oauth = OAuth(app)
google = oauth.register(
    name='google',
    client_id=Config.GOOGLE_CLIENT_ID,
    client_secret=Config.GOOGLE_CLIENT_SECRET,
    server_metadata_url=Config.GOOGLE_DISCOVERY_URL,
    client_kwargs={'scope': 'openid email profile'}
)

# User class for Flask-Login
class User(UserMixin):
    def __init__(self, id, email, name, google_id, profile_pic, phone=None, phone_verified=False):
        self.id = id
        self.email = email
        self.name = name
        self.google_id = google_id
        self.profile_pic = profile_pic
        self.phone = phone
        self.phone_verified = phone_verified

@login_manager.user_loader
def load_user(user_id):
    conn = get_db_connection()
    user_data = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    conn.close()
    
    if user_data:
        phone_data = None
        conn = get_db_connection()
        phone_row = conn.execute('SELECT phone FROM phone_verifications WHERE user_id = ? AND verified = 1', (user_id,)).fetchone()
        conn.close()
        
        phone = phone_row['phone'] if phone_row else None
        phone_verified = bool(phone_row)
        
        return User(
            id=user_data['id'],
            email=user_data['email'],
            name=user_data['name'],
            google_id=user_data['google_id'],
            profile_pic=user_data['profile_pic'],
            phone=phone,
            phone_verified=phone_verified
        )
    return None

# Database setup
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            google_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            profile_pic TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create Phone Verifications table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS phone_verifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            phone TEXT NOT NULL,
            otp TEXT,
            verified INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            UNIQUE(phone)
        )
    ''')
    
    # Create Menu Items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price INTEGER NOT NULL,
            description TEXT,
            image TEXT
        )
    ''')
    
    # Create Orders table (updated with user_id)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT NOT NULL,
            items TEXT NOT NULL,
            total INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Create Reviews table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            rating INTEGER NOT NULL,
            comment TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Check if menu items exist
    cursor.execute('SELECT COUNT(*) FROM menu_items')
    if cursor.fetchone()[0] == 0:
        menu_items = [
            ('Signature Nachos', 'Starters', 850, 'Our customer favorite! Crispy tortilla chips loaded with cheese, jalapeños, and special sauce', 'signature_nachos.png'),
            ('Buffalo Bites', 'Starters', 750, 'Crispy chicken bites tossed in spicy buffalo sauce with ranch dip', 'buffalo_bites.png'),
            ('Wild Mushroom Steak', 'Mains', 1850, 'Tender beef steak topped with sautéed wild mushrooms in creamy sauce', 'wild_mushroom_steak.png'),
            ('Chicken Parmesan Pasta', 'Mains', 1200, 'Breaded chicken breast over pasta with marinara sauce and melted mozzarella', 'chicken_parmesan_pasta.png'),
            ('Basil Pasta', 'Mains', 1100, 'Fresh pasta tossed in aromatic basil pesto with cherry tomatoes', 'basil_pasta.png'),
            ('Zinger Burger', 'Mains', 950, 'Crispy fried chicken burger with lettuce, tomato, and spicy mayo', 'zinger_burger.png'),
            ('Mint Margarita', 'Drinks', 350, 'Refreshing mint and lemon drink, perfect to beat the heat', 'mint_margarita.png'),
            ('Fresh Coffee', 'Drinks', 300, 'Freshly brewed aromatic coffee to complement your meal', 'fresh_coffee.png')
        ]
        cursor.executemany('INSERT INTO menu_items (name, category, price, description, image) VALUES (?, ?, ?, ?, ?)', menu_items)
    
    # Check if reviews exist
    cursor.execute('SELECT COUNT(*) FROM reviews')
    if cursor.fetchone()[0] == 0:
        reviews = [
            ('Ahmed Khan', 5, 'Best Nachos in town! The Signature Nachos are absolutely amazing. Perfect spot in F-7 for hanging out with friends.'),
            ('Sara Ali', 5, 'Great ambiance and even better food! The Wild Mushroom Steak is to die for. Highly recommend!'),
            ('Zain Malik', 4, 'Loved the Basil Pasta and the cozy atmosphere. Service was excellent. Will definitely come back!'),
            ('Fatima Sheikh', 5, 'Perfect place for family dinners. The Chicken Parmesan Pasta was delicious and the staff was very friendly.'),
        ]
        cursor.executemany('INSERT INTO reviews (name, rating, comment) VALUES (?, ?, ?)', reviews)
    
    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

# Helper function to generate OTP
def generate_otp():
    return ''.join(random.choices(string.digits, k=Config.OTP_LENGTH))

# Authentication Routes
@app.route('/login')
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/auth/google')
def google_login():
    redirect_uri = url_for('google_callback', _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route('/auth/google/callback')
def google_callback():
    token = google.authorize_access_token()
    user_info = token.get('userinfo')
    
    if user_info:
        conn = get_db_connection()
        
        # Check if user exists
        user_data = conn.execute('SELECT * FROM users WHERE google_id = ?', (user_info['sub'],)).fetchone()
        
        if not user_data:
            # Create new user
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO users (email, google_id, name, profile_pic)
                VALUES (?, ?, ?, ?)
            ''', (user_info['email'], user_info['sub'], user_info['name'], user_info.get('picture')))
            conn.commit()
            user_id = cursor.lastrowid
            user_data = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
        
        conn.close()
        
        # Create user object and log in
        user = User(
            id=user_data['id'],
            email=user_data['email'],
            name=user_data['name'],
            google_id=user_data['google_id'],
            profile_pic=user_data['profile_pic']
        )
        login_user(user)
        
        # Check if phone is verified
        if not current_user.phone_verified:
            return redirect(url_for('verify_phone'))
        
        return redirect(url_for('index'))
    
    return redirect(url_for('login'))

@app.route('/verify-phone', methods=['GET', 'POST'])
@login_required
def verify_phone():
    if current_user.phone_verified:
        return redirect(url_for('profile'))
    
    if request.method == 'POST':
        data = request.json
        action = data.get('action')
        
        if action == 'generate_otp':
            phone = data.get('phone')
            
            # Check if phone is already registered to another user
            conn = get_db_connection()
            existing_phone = conn.execute(
                'SELECT user_id FROM phone_verifications WHERE phone = ? AND verified = 1 AND user_id != ?',
                (phone, current_user.id)
            ).fetchone()
            
            if existing_phone:
                conn.close()
                return jsonify({'success': False, 'error': 'This phone number is already registered with another account'}), 400
            
            # Generate OTP
            otp = generate_otp()
            
            # Store or update phone verification
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO phone_verifications (user_id, phone, otp, verified)
                VALUES (?, ?, ?, 0)
            ''', (current_user.id, phone, otp))
            conn.commit()
            conn.close()
            
            # In production, you would send this OTP via SMS
            # For now, we'll return it in the response for testing
            print(f"[DEVELOPMENT] OTP for {phone}: {otp}")  # Console log
            
            return jsonify({'success': True, 'message': 'OTP generated', 'otp_dev': otp})
        
        elif action == 'verify_otp':
            phone = data.get('phone')
            otp = data.get('otp')
            
            conn = get_db_connection()
            verification = conn.execute(
                'SELECT * FROM phone_verifications WHERE user_id = ? AND phone = ? AND otp = ?',
                (current_user.id, phone, otp)
            ).fetchone()
            
            if verification:
                # Mark as verified
                cursor = conn.cursor()
                cursor.execute(
                    'UPDATE phone_verifications SET verified = 1 WHERE id = ?',
                    (verification['id'],)
                )
                conn.commit()
                conn.close()
                
                return jsonify({'success': True, 'message': 'Phone verified successfully'})
            else:
                conn.close()
                return jsonify({'success': False, 'error': 'Invalid OTP'}), 400
    
    return render_template('verify_phone.html')

@app.route('/profile')
@login_required
def profile():
    # Get user's orders
    conn = get_db_connection()
    orders = conn.execute('SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC', (current_user.id,)).fetchall()
    conn.close()
    
    return render_template('profile.html', orders=orders)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# Regular Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/menu')
def menu():
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM menu_items ORDER BY category, name').fetchall()
    conn.close()
    
    menu_by_category = {}
    for item in items:
        category = item['category']
        if category not in menu_by_category:
            menu_by_category[category] = []
        menu_by_category[category].append(dict(item))
    
    return render_template('menu.html', menu=menu_by_category)

@app.route('/order', methods=['GET', 'POST'])
@login_required
def order():
    if not current_user.phone_verified:
        flash('Please verify your phone number before placing an order', 'warning')
        return redirect(url_for('verify_phone'))
    
    if request.method == 'POST':
        data = request.json
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO orders (user_id, customer_name, phone, address, items, total)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            current_user.id,
            current_user.name,
            current_user.phone,
            data['address'],
            json.dumps(data['items']),
            data['total']
        ))
        
        conn.commit()
        order_id = cursor.lastrowid
        conn.close()
        
        return jsonify({'success': True, 'order_id': order_id})
    
    # GET request - show menu items for ordering
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM menu_items ORDER BY category, name').fetchall()
    conn.close()
    
    menu_by_category = {}
    for item in items:
        category = item['category']
        if category not in menu_by_category:
            menu_by_category[category] = []
        menu_by_category[category].append(dict(item))
    
    return render_template('order.html', menu=menu_by_category)

@app.route('/reviews', methods=['GET', 'POST'])
def reviews():
    conn = get_db_connection()
    
    if request.method == 'POST':
        data = request.json
        
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO reviews (name, rating, comment)
            VALUES (?, ?, ?)
        ''', (data['name'], data['rating'], data['comment']))
        
        conn.commit()
        review_id = cursor.lastrowid
        
        new_review = conn.execute('SELECT * FROM reviews WHERE id = ?', (review_id,)).fetchone()
        conn.close()
        
        return jsonify({
            'success': True,
            'review': dict(new_review)
        })
    
    all_reviews = conn.execute('SELECT * FROM reviews ORDER BY created_at DESC').fetchall()
    conn.close()
    
    return render_template('reviews.html', reviews=all_reviews)

@app.route('/contact')
def contact():
    return render_template('contact.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
