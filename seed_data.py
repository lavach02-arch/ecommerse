from models import db, Category, Product, User
from app import app
from werkzeug.security import generate_password_hash
import secrets

PRODUCTS = [
    # Electronics (10 products)
    {"name": "Wireless Bluetooth Headphones", "price": 49.99, "original_price": 79.99, "stock": 50, "image": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400", "featured": True, "on_sale": True, "category": "Electronics", "desc": "Premium over-ear wireless headphones with active noise cancellation and 30-hour battery life."},
    {"name": "Smart Fitness Watch", "price": 89.99, "original_price": 129.99, "stock": 35, "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400", "featured": True, "on_sale": True, "category": "Electronics", "desc": "Track your workouts, heart rate, sleep, and more with this sleek smartwatch."},
    {"name": "Portable Bluetooth Speaker", "price": 35.00, "stock": 45, "image": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=400", "featured": False, "on_sale": False, "category": "Electronics", "desc": "Waterproof portable speaker with rich bass and 12-hour playtime."},
    {"name": "4K Action Camera", "price": 129.99, "stock": 20, "image": "https://images.unsplash.com/photo-1526170375885-4d8ecf77b99f?w=400", "featured": True, "on_sale": False, "category": "Electronics", "desc": "Capture your adventures in stunning 4K with this rugged action camera."},
    {"name": "Wireless Charging Pad", "price": 19.99, "stock": 60, "image": "https://images.unsplash.com/photo-1586816879360-004f5b0c51e3?w=400", "featured": False, "on_sale": False, "category": "Electronics", "desc": "Fast wireless charging for all Qi-enabled smartphones."},
    {"name": "Noise-Cancelling Earbuds", "price": 59.99, "original_price": 99.99, "stock": 40, "image": "https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=400", "featured": False, "on_sale": True, "category": "Electronics", "desc": "True wireless earbuds with active noise cancellation and transparent mode."},
    {"name": "Smart Home Hub", "price": 79.99, "stock": 25, "image": "https://images.unsplash.com/photo-1558002038-1055907df827?w=400", "featured": True, "on_sale": False, "category": "Electronics", "desc": "Central control for all your smart home devices with voice assistant."},
    {"name": "USB-C Hub Adapter", "price": 29.99, "stock": 80, "image": "https://images.unsplash.com/photo-1625766763788-95dcce9bf5ac?w=400", "featured": False, "on_sale": False, "category": "Electronics", "desc": "7-in-1 USB-C hub with HDMI, USB-A, SD card reader, and power delivery."},
    {"name": "Mechanical Gaming Keyboard", "price": 89.99, "original_price": 119.99, "stock": 30, "image": "https://images.unsplash.com/photo-1595225476474-87563907a212?w=400", "featured": True, "on_sale": True, "category": "Electronics", "desc": "RGB backlit mechanical keyboard with Cherry MX switches and programmable keys."},
    {"name": "Wireless Gaming Mouse", "price": 49.99, "stock": 40, "image": "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=400", "featured": False, "on_sale": False, "category": "Electronics", "desc": "Ergonomic wireless gaming mouse with 16,000 DPI sensor and customizable buttons."},

    # Fashion (8 products)
    {"name": "Classic Denim Jacket", "price": 69.99, "stock": 30, "image": "https://images.unsplash.com/photo-1576871337632-b9aef4c17ab9?w=400", "featured": True, "on_sale": False, "category": "Fashion", "desc": "Timeless denim jacket with a comfortable relaxed fit and vintage wash."},
    {"name": "Premium Leather Sneakers", "price": 89.99, "original_price": 119.99, "stock": 25, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400", "featured": True, "on_sale": True, "category": "Fashion", "desc": "Handcrafted leather sneakers with cushioned insole for all-day comfort."},
    {"name": "Minimalist Backpack", "price": 45.00, "stock": 40, "image": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=400", "featured": False, "on_sale": False, "category": "Fashion", "desc": "Sleek water-resistant backpack with laptop compartment and organizer pockets."},
    {"name": "Aviator Sunglasses", "price": 29.99, "stock": 55, "image": "https://images.unsplash.com/photo-1572635196237-14b3f281503f?w=400", "featured": False, "on_sale": False, "category": "Fashion", "desc": "UV400 protection aviator sunglasses with gold metal frame."},
    {"name": "Cotton Crew T-Shirt (3-Pack)", "price": 34.99, "stock": 100, "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400", "featured": False, "on_sale": False, "category": "Fashion", "desc": "Soft, breathable cotton t-shirts in essential colors."},
    {"name": "Wool Beanie Hat", "price": 19.99, "stock": 45, "image": "https://images.unsplash.com/photo-1576871337622-98d48d1cf531?w=400", "featured": False, "on_sale": False, "category": "Fashion", "desc": "Cozy merino wool beanie, perfect for chilly weather."},
    {"name": "Leather Crossbody Bag", "price": 59.99, "original_price": 79.99, "stock": 20, "image": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=400", "featured": True, "on_sale": True, "category": "Fashion", "desc": "Genuine leather crossbody bag with adjustable strap and multiple compartments."},
    {"name": "Running Shoes Pro", "price": 79.99, "stock": 35, "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400", "featured": False, "on_sale": False, "category": "Fashion", "desc": "Lightweight running shoes with breathable mesh and responsive cushioning."},

    # Home & Living (8 products)
    {"name": "Aromatherapy Diffuser", "price": 39.99, "stock": 35, "image": "https://images.unsplash.com/photo-1602928321679-560bb453f190?w=400", "featured": True, "on_sale": False, "category": "Home & Living", "desc": "Ultrasonic essential oil diffuser with LED mood lighting and timer."},
    {"name": "Ceramic Coffee Mug Set", "price": 24.99, "stock": 50, "image": "https://images.unsplash.com/photo-1514228742587-6b1558fcca3d?w=400", "featured": False, "on_sale": False, "category": "Home & Living", "desc": "Set of 4 handcrafted ceramic mugs in earth tones."},
    {"name": "Weighted Blanket", "price": 79.99, "original_price": 109.99, "stock": 20, "image": "https://images.unsplash.com/photo-1580301762395-21ce84d00bc6?w=400", "featured": True, "on_sale": True, "category": "Home & Living", "desc": "15lb weighted blanket for better sleep and reduced anxiety."},
    {"name": "Bamboo Cutting Board Set", "price": 32.00, "stock": 40, "image": "https://images.unsplash.com/photo-1584646857329-6f75961f324b?w=400", "featured": False, "on_sale": False, "category": "Home & Living", "desc": "3-piece bamboo cutting board set with juice grooves."},
    {"name": "Smart LED Bulb (4-Pack)", "price": 44.99, "stock": 60, "image": "https://images.unsplash.com/photo-1550989460-0adf9ea622e2?w=400", "featured": False, "on_sale": False, "category": "Home & Living", "desc": "WiFi-enabled color-changing LED bulbs compatible with Alexa and Google Home."},
    {"name": "Indoor Plant Pot Set", "price": 27.99, "stock": 35, "image": "https://images.unsplash.com/photo-1485955900006-10f4d324d411?w=400", "featured": False, "on_sale": False, "category": "Home & Living", "desc": "Set of 3 minimalist ceramic planters with drainage trays."},
    {"name": "Luxury Bed Sheets Set", "price": 69.99, "original_price": 99.99, "stock": 25, "image": "https://images.unsplash.com/photo-1631679706909-1844bbd07221?w=400", "featured": True, "on_sale": True, "category": "Home & Living", "desc": "100% Egyptian cotton 4-piece bed sheet set with 1000 thread count."},
    {"name": "Robot Vacuum Cleaner", "price": 199.99, "stock": 15, "image": "https://images.unsplash.com/photo-1518640467707-6811f4a6ab73?w=400", "featured": True, "on_sale": False, "category": "Home & Living", "desc": "Smart robot vacuum with mapping technology and app control."},

    # Sports (7 products)
    {"name": "Yoga Mat Premium", "price": 34.99, "stock": 40, "image": "https://images.unsplash.com/photo-1601925260368-ae2f83cf8b7f?w=400", "featured": True, "on_sale": False, "category": "Sports", "desc": "Extra thick non-slip yoga mat with carrying strap."},
    {"name": "Foam Roller", "price": 22.00, "stock": 50, "image": "https://images.unsplash.com/photo-1600881333168-2ef49b341f30?w=400", "featured": False, "on_sale": False, "category": "Sports", "desc": "High-density foam roller for muscle recovery and massage."},
    {"name": "Resistance Bands Set", "price": 18.99, "stock": 70, "image": "https://images.unsplash.com/photo-1598289431512-b97b0917affc?w=400", "featured": False, "on_sale": False, "category": "Sports", "desc": "5-level resistance bands with door anchor and handles."},
    {"name": "Stainless Steel Water Bottle", "price": 25.99, "stock": 55, "image": "https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=400", "featured": False, "on_sale": False, "category": "Sports", "desc": "Double-wall insulated bottle keeps drinks cold for 24 hours."},
    {"name": "Running Belt Pack", "price": 15.99, "stock": 45, "image": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=400", "featured": False, "on_sale": False, "category": "Sports", "desc": "Lightweight running belt with pockets for phone, keys, and cards."},
    {"name": "Adjustable Dumbbells (Pair)", "price": 149.99, "original_price": 199.99, "stock": 15, "image": "https://images.unsplash.com/photo-1638536532686-d610adfc8e5c?w=400", "featured": True, "on_sale": True, "category": "Sports", "desc": "Space-saving adjustable dumbbells from 5 to 52.5 lbs each."},
    {"name": "Tennis Racket Pro", "price": 89.99, "stock": 20, "image": "https://images.unsplash.com/photo-1622279457486-62dcc4a431d6?w=400", "featured": False, "on_sale": False, "category": "Sports", "desc": "Professional graphite tennis racket with vibration dampening."},

    # Books (5 products)
    {"name": "Minimalist Living Guide", "price": 16.99, "stock": 30, "image": "https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=400", "featured": False, "on_sale": False, "category": "Books", "desc": "A practical guide to decluttering and simplifying your life."},
    {"name": "The Art of Cooking", "price": 29.99, "original_price": 39.99, "stock": 25, "image": "https://images.unsplash.com/photo-1589829085413-56de8ae18c73?w=400", "featured": True, "on_sale": True, "category": "Books", "desc": "Master the fundamentals of cooking with 500+ recipes and techniques."},
    {"name": "Productivity Planner", "price": 21.99, "stock": 40, "image": "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=400", "featured": False, "on_sale": False, "category": "Books", "desc": "Daily planner designed to boost focus and achieve your goals."},
    {"name": "Python Programming Masterclass", "price": 34.99, "stock": 35, "image": "https://images.unsplash.com/photo-1515879218367-8466d910aaa4?w=400", "featured": False, "on_sale": False, "category": "Books", "desc": "Complete guide to Python programming from beginner to advanced."},
    {"name": "World History Encyclopedia", "price": 45.00, "stock": 20, "image": "https://images.unsplash.com/photo-1461360370896-922624d12aa1?w=400", "featured": True, "on_sale": False, "category": "Books", "desc": "Comprehensive visual history of human civilization from ancient times to present."},

    # Beauty & Health (7 products)
    {"name": "Organic Face Serum", "price": 39.99, "original_price": 54.99, "stock": 30, "image": "https://images.unsplash.com/photo-1620916566398-39f1143ab7be?w=400", "featured": True, "on_sale": True, "category": "Beauty & Health", "desc": "Vitamin C serum with hyaluronic acid for glowing, youthful skin."},
    {"name": "Electric Toothbrush", "price": 49.99, "stock": 40, "image": "https://images.unsplash.com/photo-1559671088-795c793c5eb2?w=400", "featured": False, "on_sale": False, "category": "Beauty & Health", "desc": "Sonic electric toothbrush with 5 cleaning modes and smart timer."},
    {"name": "Natural Shampoo Set", "price": 28.99, "stock": 50, "image": "https://images.unsplash.com/photo-1556228578-0d85b1a4d571?w=400", "featured": False, "on_sale": False, "category": "Beauty & Health", "desc": "Sulfate-free shampoo and conditioner set with argan oil."},
    {"name": "Fitness Tracker Band", "price": 34.99, "stock": 45, "image": "https://images.unsplash.com/photo-1575311373937-040b8e1fd5b6?w=400", "featured": False, "on_sale": False, "category": "Beauty & Health", "desc": "Slim fitness band with heart rate monitor and sleep tracking."},
    {"name": "Massage Gun", "price": 79.99, "original_price": 119.99, "stock": 25, "image": "https://images.unsplash.com/photo-1616394584738-fc6e612e71b9?w=400", "featured": True, "on_sale": True, "category": "Beauty & Health", "desc": "Deep tissue percussion massage gun with 6 attachments and 20 speeds."},
    {"name": "Essential Oils Set", "price": 24.99, "stock": 35, "image": "https://images.unsplash.com/photo-1608571423902-eed4a5ad8108?w=400", "featured": False, "on_sale": False, "category": "Beauty & Health", "desc": "Set of 8 pure essential oils including lavender, peppermint, and eucalyptus."},
    {"name": "Digital Body Scale", "price": 29.99, "stock": 40, "image": "https://images.unsplash.com/photo-1576515652031-fc429bab6503?w=400", "featured": False, "on_sale": False, "category": "Beauty & Health", "desc": "Smart body composition scale with Bluetooth app connectivity."},

    # Toys & Kids (5 products)
    {"name": "Building Blocks Set", "price": 34.99, "stock": 40, "image": "https://images.unsplash.com/photo-1585366119957-e9730b6d0f60?w=400", "featured": True, "on_sale": False, "category": "Toys & Kids", "desc": "500-piece creative building blocks set for ages 4+ with storage box."},
    {"name": "Educational Tablet", "price": 59.99, "original_price": 79.99, "stock": 25, "image": "https://images.unsplash.com/photo-1561154464-82e9adf32764?w=400", "featured": True, "on_sale": True, "category": "Toys & Kids", "desc": "Kid-friendly learning tablet with 100+ educational games and parental controls."},
    {"name": "Plush Teddy Bear", "price": 24.99, "stock": 60, "image": "https://images.unsplash.com/photo-1556012018-50c5c0da73bf?w=400", "featured": False, "on_sale": False, "category": "Toys & Kids", "desc": "Super soft 18-inch teddy bear, perfect gift for children of all ages."},
    {"name": "Remote Control Car", "price": 39.99, "stock": 30, "image": "https://images.unsplash.com/photo-1594787318286-3d835c1d207f?w=400", "featured": False, "on_sale": False, "category": "Toys & Kids", "desc": "High-speed RC car with 2.4GHz remote and off-road capabilities."},
    {"name": "Art Supplies Kit", "price": 19.99, "stock": 50, "image": "https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=400", "featured": False, "on_sale": False, "category": "Toys & Kids", "desc": "Complete art set with colored pencils, markers, paints, and sketch pad."},
]

def seed_database():
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        
        # Create categories
        categories = {}
        cat_data = [
            {"name": "Electronics", "image": "https://images.unsplash.com/photo-1498049860654-af1a5c5668ba?w=200"},
            {"name": "Fashion", "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=200"},
            {"name": "Home & Living", "image": "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=200"},
            {"name": "Sports", "image": "https://images.unsplash.com/photo-1517649763962-0c623066013b?w=200"},
            {"name": "Books", "image": "https://images.unsplash.com/photo-1512820790803-83ca734da794?w=200"},
            {"name": "Beauty & Health", "image": "https://images.unsplash.com/photo-1596462502278-27bfdc403348?w=200"},
            {"name": "Toys & Kids", "image": "https://images.unsplash.com/photo-1566576912321-d58ddd7a6088?w=200"},
            {"name": "Groceries", "image": "https://images.unsplash.com/photo-1542838132-92c53300491e?w=200"},
        ]
        for c in cat_data:
            slug = c["name"].lower().replace(" & ", "-").replace(" ", "-")
            cat = Category(name=c["name"], slug=slug, image=c["image"])
            db.session.add(cat)
            categories[c["name"]] = cat
        db.session.commit()
        
        # Create products
        for p in PRODUCTS:
            cat = categories[p["category"]]
            slug = p["name"].lower().replace(" ", "-")[:30] + "-" + secrets.token_hex(3)
            product = Product(
                name=p["name"],
                slug=slug,
                description=p["desc"],
                price=p["price"],
                original_price=p.get("original_price"),
                stock=p["stock"],
                image=p["image"],
                featured=p["featured"],
                on_sale=p["on_sale"],
                category_id=cat.id
            )
            db.session.add(product)
        db.session.commit()
        
        # Create admin user
        if not User.query.filter_by(username="admin").first():
            admin = User(
                username="admin",
                email="admin@shopease.com",
                password=generate_password_hash("admin123"),
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin user created (username: admin, password: admin123)")
        
        print(f"Database seeded with {len(PRODUCTS)} products across {len(cat_data)} categories!")

if __name__ == '__main__':
    seed_database()

