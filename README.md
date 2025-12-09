# Sage Cafe and Grill - Restaurant Website

A fully functional, responsive restaurant website built with Flask, SQLite, and modern frontend technologies.

## Features

✅ **Home Page**: Welcoming hero section with restaurant information  
✅ **Dynamic Menu**: Database-driven menu with categorized items  
✅ **Online Ordering**: Shopping cart system with checkout functionality  
✅ **Customer Reviews**: Submit and view reviews with star ratings  
✅ **Contact Page**: Business hours, location, and embedded Google Maps  
✅ **Responsive Design**: Mobile-friendly rustic & cozy aesthetic  

## Tech Stack

- **Backend**: Python (Flask)
- **Database**: SQLite
- **Frontend**: HTML5, Modern CSS (Flexbox/Grid), Vanilla JavaScript
- **Styling**: Sage Green (#8A9A5B) theme with warm wood accents

## Project Structure

```
Sage/
├── app.py                      # Flask application
├── database.db                 # SQLite database (auto-created on first run)
├── static/
│   ├── css/
│   │   └── style.css          # Main stylesheet
│   ├── js/
│   │   └── main.js            # Client-side JavaScript
│   └── images/                # Image assets
└── templates/
    ├── base.html              # Base template
    ├── index.html             # Home page
    ├── menu.html              # Menu page
    ├── order.html             # Order/Cart page
    ├── reviews.html           # Reviews page
    └── contact.html           # Contact page
```

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Steps

1. **Install Python**
   - Download from [python.org](https://www.python.org/downloads/)
   - During installation, make sure to check "Add Python to PATH"

2. **Navigate to the project directory**

   ```bash
   cd c:\Users\Muhammad\Desktop\Sage
   ```

3. **Install Flask**

   ```bash
   pip install flask
   ```

## Running the Application

1. **Start the Flask server**

   ```bash
   python app.py
   ```

2. **Open your browser** and navigate to:

   ```
   http://localhost:5000
   ```

3. **The application will be running** on port 5000 with the following routes:
   - `/` - Home page
   - `/menu` - View menu
   - `/order` - Place orders
   - `/reviews` - Read and write reviews
   - `/contact` - Contact information

## Database

The SQLite database (`database.db`) is automatically created on first run with:

### Menu Items (Pre-populated)

- **Starters**: Signature Nachos, Buffalo Bites
- **Mains**: Wild Mushroom Steak, Chicken Parmesan Pasta, Basil Pasta, Zinger Burger
- **Drinks**: Mint Margarita, Fresh Coffee

### Mock Reviews (Pre-populated)

- 4 customer reviews highlighting popular dishes and ambiance

## Features in Detail

### Online Ordering System

- Add items to cart with quantity control
- Live cart updates
- Checkout form (Name, Phone, Address)
- Order confirmation with database persistence

### Review System

- 1-5 star rating system
- Customer name and comment
- Real-time review display
- Database storage for all reviews

### Responsive Design

- Mobile-first approach
- Breakpoints at 768px and 968px
- Touch-friendly interface
- Smooth animations and transitions

## Design Aesthetic

- **Theme**: Rustic & Cozy
- **Primary Color**: Sage Green (#8A9A5B)
- **Accent Color**: Warm Wood (#8B5A2B)
- **Typography**: Open Sans & Lato (Google Fonts)
- **Layout**: Modern CSS Grid and Flexbox

## Development

To modify the application:

- **Routes/API**: Edit `app.py`
- **Styling**: Edit `static/css/style.css`
- **JavaScript**: Edit `static/js/main.js`
- **Templates**: Edit files in `templates/` directory
- **Database**: Delete `database.db` to reset (will auto-recreate with seed data)

## Troubleshooting

**Issue**: Python not found  
**Solution**: Install Python and ensure it's added to your PATH

**Issue**: Flask not found  
**Solution**: Run `pip install flask` in the project directory

**Issue**: Port 5000 already in use  
**Solution**: Change the port in `app.py` on the last line: `app.run(debug=True, port=5001)`

---

**Location**: 6-B, Bhittai Rd, F-7 Markaz, Islamabad  
**Hours**: 12:00 PM - 12:00 AM (Daily)  
**Built with ❤️ for Sage Cafe and Grill**
