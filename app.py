from flask import Flask, render_template, request, jsonify, redirect, url_for
import sqlite3
from datetime import datetime
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'sage-cafe-secret-key-2024'

# Database setup
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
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
    
    # Create Orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT NOT NULL,
            items TEXT NOT NULL,
            total INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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
        # Seed menu items
        menu_items = [
            # Starters
            ('Signature Nachos', 'Starters', 850, 'Our customer favorite! Crispy tortilla chips loaded with cheese, jalapeños, and special sauce', 'signature_nachos.png'),
            ('Buffalo Bites', 'Starters', 750, 'Crispy chicken bites tossed in spicy buffalo sauce with ranch dip', 'buffalo_bites.png'),
            
            # Mains
            ('Wild Mushroom Steak', 'Mains', 1850, 'Tender beef steak topped with sautéed wild mushrooms in creamy sauce', 'wild_mushroom_steak.png'),
            ('Chicken Parmesan Pasta', 'Mains', 1200, 'Breaded chicken breast over pasta with marinara sauce and melted mozzarella', 'chicken_parmesan_pasta.png'),
            ('Basil Pasta', 'Mains', 1100, 'Fresh pasta tossed in aromatic basil pesto with cherry tomatoes', 'basil_pasta.png'),
            ('Zinger Burger', 'Mains', 950, 'Crispy fried chicken burger with lettuce, tomato, and spicy mayo', 'zinger_burger.png'),
            
            # Drinks
            ('Mint Margarita', 'Drinks', 350, 'Refreshing mint and lemon drink, perfect to beat the heat', 'mint_margarita.png'),
            ('Fresh Coffee', 'Drinks', 300, 'Freshly brewed aromatic coffee to complement your meal', 'fresh_coffee.png')
        ]
        
        cursor.executemany('INSERT INTO menu_items (name, category, price, description, image) VALUES (?, ?, ?, ?, ?)', menu_items)
    
    # Check if reviews exist
    cursor.execute('SELECT COUNT(*) FROM reviews')
    if cursor.fetchone()[0] == 0:
        # Seed reviews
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

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/menu')
def menu():
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM menu_items ORDER BY category, name').fetchall()
    conn.close()
    
    # Group items by category
    menu_by_category = {}
    for item in items:
        category = item['category']
        if category not in menu_by_category:
            menu_by_category[category] = []
        menu_by_category[category].append(dict(item))
    
    return render_template('menu.html', menu=menu_by_category)

@app.route('/order', methods=['GET', 'POST'])
def order():
    if request.method == 'POST':
        data = request.json
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO orders (customer_name, phone, address, items, total)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            data['name'],
            data['phone'],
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
        
        # Fetch the newly created review
        new_review = conn.execute('SELECT * FROM reviews WHERE id = ?', (review_id,)).fetchone()
        conn.close()
        
        return jsonify({
            'success': True,
            'review': dict(new_review)
        })
    
    # GET request
    all_reviews = conn.execute('SELECT * FROM reviews ORDER BY created_at DESC').fetchall()
    conn.close()
    
    return render_template('reviews.html', reviews=all_reviews)

@app.route('/contact')
def contact():
    return render_template('contact.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
