import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import secrets

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///ecommerce.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'

from models import db, Category, Product, User, Order, OrderItem, CartItem
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ===== Context Processors =====
@app.context_processor
def inject_globals():
    categories = Category.query.all()
    cart_count = 0
    if current_user.is_authenticated:
        cart_count = sum(item.quantity for item in CartItem.query.filter_by(user_id=current_user.id).all())
    return dict(categories=categories, cart_count=cart_count)

# ===== Public Routes =====
@app.route('/')
def index():
    featured = Product.query.filter_by(featured=True).limit(8).all()
    sale = Product.query.filter_by(on_sale=True).limit(4).all()
    return render_template('index.html', featured_products=featured, sale_products=sale)

@app.route('/shop')
def shop():
    cat_filter = request.args.get('category', type=int)
    sort = request.args.get('sort')
    q = request.args.get('q')
    query = Product.query
    if cat_filter:
        query = query.filter_by(category_id=cat_filter)
    if q:
        query = query.filter(Product.name.ilike(f'%{q}%'))
    if sort == 'price_low':
        query = query.order_by(Product.price.asc())
    elif sort == 'price_high':
        query = query.order_by(Product.price.desc())
    elif sort == 'name':
        query = query.order_by(Product.name.asc())
    products = query.all()
    return render_template('shop.html', products=products)

@app.route('/category/<slug>')
def category(slug):
    cat = Category.query.filter_by(slug=slug).first_or_404()
    products = Product.query.filter_by(category_id=cat.id).all()
    return render_template('category.html', category=cat, products=products)

@app.route('/product/<slug>')
def product_detail(slug):
    product = Product.query.filter_by(slug=slug).first_or_404()
    related = Product.query.filter(Product.category_id == product.category_id, Product.id != product.id).limit(4).all()
    return render_template('product.html', product=product, related_products=related)

# ===== Cart Routes =====
@app.route('/cart')
def cart():
    if not current_user.is_authenticated:
        flash('Please log in to view your cart.', 'info')
        return redirect(url_for('login'))
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    total = sum(i.product.price * i.quantity for i in items)
    return render_template('cart.html', cart=items, total=total)

@app.route('/cart/add/<int:product_id>')
def add_to_cart(product_id):
    if not current_user.is_authenticated:
        flash('Please log in to add items to cart.', 'info')
        return redirect(url_for('login'))
    product = Product.query.get_or_404(product_id)
    item = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if item:
        item.quantity += 1
    else:
        item = CartItem(user_id=current_user.id, product_id=product_id)
        db.session.add(item)
    db.session.commit()
    flash(f'Added {product.name} to cart!', 'success')
    return redirect(request.referrer or url_for('shop'))

@app.route('/cart/update/<int:product_id>', methods=['POST'])
def update_cart(product_id):
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    qty = request.form.get('quantity', type=int, default=1)
    item = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if item:
        if qty > 0:
            item.quantity = qty
        else:
            db.session.delete(item)
        db.session.commit()
    return redirect(url_for('cart'))

@app.route('/cart/remove/<int:product_id>')
def remove_from_cart(product_id):
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    item = CartItem.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if item:
        db.session.delete(item)
        db.session.commit()
        flash('Item removed from cart.', 'success')
    return redirect(url_for('cart'))

@app.route('/cart/clear')
def clear_cart():
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    CartItem.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    flash('Cart cleared.', 'success')
    return redirect(url_for('cart'))

# ===== Checkout & Orders =====
@app.route('/checkout')
def checkout():
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not items:
        flash('Your cart is empty.', 'info')
        return redirect(url_for('shop'))
    return render_template('checkout.html', cart=items)

@app.route('/order/create', methods=['POST'])
def create_order():
    if not current_user.is_authenticated:
        return redirect(url_for('login'))
    items = CartItem.query.filter_by(user_id=current_user.id).all()
    if not items:
        flash('Your cart is empty.', 'info')
        return redirect(url_for('shop'))
    total = sum(i.product.price * i.quantity for i in items)
    order = Order(
        user_id=current_user.id,
        total=total * 1.08,
        shipping_name=request.form.get('name'),
        shipping_address=request.form.get('address'),
        shipping_city=request.form.get('city'),
        shipping_phone=request.form.get('phone')
    )
    db.session.add(order)
    db.session.flush()
    for item in items:
        db.session.add(OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            price=item.product.price
        ))
    CartItem.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    flash('Order placed successfully!', 'success')
    return redirect(url_for('order_confirmation', order_id=order.id))

@app.route('/order/confirmation/<int:order_id>')
def order_confirmation(order_id):
    order = Order.query.get_or_404(order_id)
    return render_template('order_confirmation.html', order=order)

@app.route('/my-orders')
@login_required
def my_orders():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('my_orders.html', orders=orders)

# ===== Auth Routes =====
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            flash('Login successful!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        flash('Invalid username or password.', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        if User.query.filter_by(username=request.form['username']).first():
            flash('Username already taken.', 'danger')
            return render_template('register.html')
        if User.query.filter_by(email=request.form['email']).first():
            flash('Email already registered.', 'danger')
            return render_template('register.html')
        user = User(
            username=request.form['username'],
            email=request.form['email'],
            password=generate_password_hash(request.form['password'])
        )
        db.session.add(user)
        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

# ===== Admin Routes =====
@app.route('/admin')
@login_required
def admin():
    if not current_user.is_admin:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    products = Product.query.all()
    orders = Order.query.order_by(Order.created_at.desc()).all()
    users = User.query.all()
    categories = Category.query.all()
    
    # Calculate statistics
    total_revenue = sum(o.total for o in orders)
    today = datetime.now().date()
    today_revenue = sum(o.total for o in orders if o.created_at.date() == today)
    pending_orders = sum(1 for o in orders if o.status == 'pending')
    new_users_today = sum(1 for u in users if u.created_at and u.created_at.date() == today)
    active_products = len([p for p in products if p.stock > 0])
    low_stock = len([p for p in products if 0 < p.stock <= 10])
    
    # Status counts
    status_counts = {
        'pending': sum(1 for o in orders if o.status == 'pending'),
        'processing': sum(1 for o in orders if o.status == 'processing'),
        'shipped': sum(1 for o in orders if o.status == 'shipped'),
        'delivered': sum(1 for o in orders if o.status == 'delivered'),
        'cancelled': sum(1 for o in orders if o.status == 'cancelled')
    }
    
    # Top categories by product count
    top_categories = sorted(categories, key=lambda c: len(c.products), reverse=True)[:5]
    for cat in top_categories:
        cat.product_count = len(cat.products)
    
    return render_template('admin.html', 
                         products=products, 
                         orders=orders, 
                         users=users,
                         categories=categories,
                         total_revenue=total_revenue,
                         today_revenue=today_revenue,
                         pending_orders=pending_orders,
                         new_users_today=new_users_today,
                         active_products=active_products,
                         low_stock=low_stock,
                         status_counts=status_counts,
                         top_categories=top_categories,
                         now=datetime.now())

@app.route('/admin/product/new', methods=['GET', 'POST'])
@login_required
def new_product():
    if not current_user.is_admin:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    if request.method == 'POST':
        product = Product(
            name=request.form['name'],
            slug=secrets.token_hex(4),
            description=request.form['description'],
            price=float(request.form['price']),
            original_price=float(request.form['original_price']) if request.form.get('original_price') else None,
            stock=int(request.form['stock']),
            image=request.form.get('image'),
            featured=bool(request.form.get('featured')),
            on_sale=bool(request.form.get('on_sale')),
            category_id=int(request.form['category_id'])
        )
        db.session.add(product)
        db.session.commit()
        flash('Product created!', 'success')
        return redirect(url_for('admin'))
    categories = Category.query.all()
    return render_template('edit_product.html', categories=categories)

@app.route('/admin/product/edit/<int:product_id>', methods=['GET', 'POST'])
@login_required
def edit_product(product_id):
    if not current_user.is_admin:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    product = Product.query.get_or_404(product_id)
    if request.method == 'POST':
        product.name = request.form['name']
        product.description = request.form['description']
        product.price = float(request.form['price'])
        product.original_price = float(request.form['original_price']) if request.form.get('original_price') else None
        product.stock = int(request.form['stock'])
        product.image = request.form.get('image')
        product.featured = bool(request.form.get('featured'))
        product.on_sale = bool(request.form.get('on_sale'))
        product.category_id = int(request.form['category_id'])
        db.session.commit()
        flash('Product updated!', 'success')
        return redirect(url_for('admin'))
    categories = Category.query.all()
    return render_template('edit_product.html', product=product, categories=categories)

@app.route('/admin/product/delete/<int:product_id>')
@login_required
def delete_product(product_id):
    if not current_user.is_admin:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted.', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/order/status/<int:order_id>', methods=['POST'])
@login_required
def update_order_status(order_id):
    if not current_user.is_admin:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    order = Order.query.get_or_404(order_id)
    new_status = request.form['status']
    order.status = new_status
    
    # Auto-set timestamps based on status
    if new_status == 'shipped' and not order.shipped_at:
        order.shipped_at = datetime.now()
        # Generate a tracking number if not set
        if not order.tracking_number:
            order.tracking_number = f"TRK{order.id:06d}{secrets.token_hex(2).upper()}"
        if not order.carrier:
            order.carrier = 'FedEx'
        if not order.estimated_delivery:
            from datetime import timedelta
            order.estimated_delivery = datetime.now() + timedelta(days=5)
    elif new_status == 'delivered' and not order.delivered_at:
        order.delivered_at = datetime.now()
    
    db.session.commit()
    flash('Order status updated.', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/order/tracking/<int:order_id>', methods=['POST'])
@login_required
def update_tracking(order_id):
    if not current_user.is_admin:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    order = Order.query.get_or_404(order_id)
    order.tracking_number = request.form.get('tracking_number')
    order.carrier = request.form.get('carrier')
    est_date = request.form.get('estimated_delivery')
    if est_date:
        order.estimated_delivery = datetime.strptime(est_date, '%Y-%m-%d')
    db.session.commit()
    flash('Tracking information updated.', 'success')
    return redirect(url_for('admin'))

# ===== Delivery Tracking Routes =====
@app.route('/track-order', methods=['GET', 'POST'])
def track_order():
    order = None
    if request.method == 'POST':
        order_id = request.form.get('order_id', type=int)
        email = request.form.get('email')
        if order_id:
            order = Order.query.get(order_id)
            if order and order.user.email == email:
                return render_template('track_order.html', order=order, found=True)
            else:
                flash('Order not found. Please check your order ID and email.', 'danger')
    return render_template('track_order.html', order=order, found=False)

@app.route('/order/<int:order_id>')
@login_required
def view_order(order_id):
    order = Order.query.get_or_404(order_id)
    if not current_user.is_admin and order.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    return render_template('track_order.html', order=order, found=True)

# ===== Error Handlers =====
@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

# ===== CLI Commands =====
@app.cli.command('init-db')
def init_db():
    db.create_all()
    print('Database initialized.')

@app.cli.command('seed')
def seed():
    from seed_data import seed_database
    seed_database()
    print('Database seeded!')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

