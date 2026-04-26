# ShopEase - E-Commerce Store

A full-featured e-commerce web application built with Flask, SQLAlchemy, and Bootstrap 5.

## Features

- **Product Catalog**: Browse products by category, search, and filter
- **Shopping Cart**: Add, update, and remove items with persistent cart
- **User Authentication**: Register, login, and manage accounts
- **Checkout**: Complete orders with shipping information
- **Order History**: View past orders and their status
- **Admin Panel**: Manage products, view orders, and update order status
- **Responsive Design**: Works on desktop, tablet, and mobile

## Tech Stack

- **Backend**: Flask, Flask-SQLAlchemy, Flask-Login
- **Frontend**: Bootstrap 5, Bootstrap Icons
- **Database**: SQLite (default), PostgreSQL compatible
- **Security**: Werkzeug password hashing, CSRF protection

## Quick Start

### 1. Install Dependencies

```bash
cd ecommerce-store
pip install -r requirements.txt
```

### 2. Initialize Database

```bash
flask --app app init-db
```

### 3. Seed Sample Data (30 Products)

```bash
flask --app app seed
```

This creates:
- 5 categories (Electronics, Fashion, Home & Living, Sports, Books)
- 30 products with images, descriptions, and prices
- Admin user: `admin` / `admin123`

### 4. Run the Application

```bash
python app.py
```

Visit `http://localhost:5000` in your browser.

## Project Structure

```
ecommerce-store/
├── app.py              # Main Flask application
├── models.py           # Database models
├── seed_data.py        # Sample data generator
├── requirements.txt    # Python dependencies
├── templates/          # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── shop.html
│   ├── product.html
│   ├── cart.html
│   ├── checkout.html
│   ├── login.html
│   ├── register.html
│   ├── my_orders.html
│   ├── order_confirmation.html
│   ├── admin.html
│   ├── edit_product.html
│   ├── category.html
│   └── 404.html
└── static/             # CSS, JS, images
```

## Admin Access

- URL: `/admin`
- Username: `admin`
- Password: `admin123`

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Flask secret key | `dev-secret-key-change-in-production` |
| `DATABASE_URL` | Database connection | `sqlite:///ecommerce.db` |

## License

MIT License

