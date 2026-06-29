import os
import uuid
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps

# ── App Setup ────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.config['SECRET_KEY'] = 'masa-enterprise-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///masa_enterprise.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'static', 'images', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

# ── Models ────────────────────────────────────────────────────────────────────
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='buyer')  # buyer, seller, admin
    full_name = db.Column(db.String(150))
    phone = db.Column(db.String(30))
    address = db.Column(db.Text)
    avatar = db.Column(db.String(200), default='default_avatar.png')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    products = db.relationship('Product', backref='seller', lazy=True, foreign_keys='Product.seller_id')
    orders_bought = db.relationship('Order', backref='buyer', lazy=True, foreign_keys='Order.buyer_id')
    sent_messages = db.relationship('Message', backref='sender', lazy=True, foreign_keys='Message.sender_id')
    received_messages = db.relationship('Message', backref='receiver', lazy=True, foreign_keys='Message.receiver_id')
    cart_items = db.relationship('CartItem', backref='user', lazy=True)
    reviews = db.relationship('Review', backref='author', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)

    def unread_message_count(self):
        return Message.query.filter_by(receiver_id=self.id, is_read=False).count()


class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    icon = db.Column(db.String(50), default='🛍️')
    products = db.relationship('Product', backref='category', lazy=True)


class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    stock = db.Column(db.Integer, default=0)
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    image = db.Column(db.String(200), default='no_image.png')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    cart_items = db.relationship('CartItem', backref='product', lazy=True)
    order_items = db.relationship('OrderItem', backref='product', lazy=True)
    reviews = db.relationship('Review', backref='product', lazy=True)

    def avg_rating(self):
        if not self.reviews:
            return 0
        return round(sum(r.rating for r in self.reviews) / len(self.reviews), 1)

    def review_count(self):
        return len(self.reviews)


class CartItem(db.Model):
    __tablename__ = 'cart_items'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)


class Order(db.Model):
    __tablename__ = 'orders'
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(50), unique=True, nullable=False)
    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(30), default='pending')
    shipping_address = db.Column(db.Text)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    items = db.relationship('OrderItem', backref='order', lazy=True)


class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price_at_purchase = db.Column(db.Float, nullable=False)
    seller_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)


class Message(db.Model):
    __tablename__ = 'messages'
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    subject = db.Column(db.String(200))
    body = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('messages.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    replies = db.relationship('Message', backref=db.backref('parent', remote_side=[id]), lazy=True)


class Review(db.Model):
    __tablename__ = 'reviews'
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# ── Login Manager ─────────────────────────────────────────────────────────────
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ── Helpers ───────────────────────────────────────────────────────────────────
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_image(file):
    if file and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        return filename
    return None


def format_ugx(amount):
    """Format a number as UGX currency."""
    return f"UGX {int(amount):,}"


def seller_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role not in ('seller', 'admin'):
            flash('Seller account required.', 'danger')
            return redirect(url_for('shop.index'))
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('shop.index'))
        return f(*args, **kwargs)
    return decorated


# ── Template filter ───────────────────────────────────────────────────────────
@app.template_filter('ugx')
def ugx_filter(amount):
    try:
        return f"UGX {int(float(amount)):,}"
    except (ValueError, TypeError):
        return "UGX 0"


# ── Context Processors ────────────────────────────────────────────────────────
@app.context_processor
def inject_globals():
    cart_count = 0
    unread_msgs = 0
    if current_user.is_authenticated:
        cart_count = CartItem.query.filter_by(user_id=current_user.id).count()
        unread_msgs = current_user.unread_message_count()
    categories = Category.query.all()
    return dict(
        cart_count=cart_count,
        unread_msgs=unread_msgs,
        categories=categories,
        current_year=datetime.utcnow().year,
        site_name='Masa Enterprise'
    )


# ── Register Blueprints ───────────────────────────────────────────────────────
from routes.auth import auth_bp
from routes.shop import shop_bp
from routes.seller import seller_bp
from routes.admin import admin_bp
from routes.messages import messages_bp
from routes.cart import cart_bp
from routes.orders import orders_bp

app.register_blueprint(auth_bp)
app.register_blueprint(shop_bp)
app.register_blueprint(seller_bp, url_prefix='/seller')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(messages_bp, url_prefix='/messages')
app.register_blueprint(cart_bp, url_prefix='/cart')
app.register_blueprint(orders_bp, url_prefix='/orders')


# ── DB Init & Seed ────────────────────────────────────────────────────────────
def seed_data():
    if User.query.first():
        return

    admin = User(username='admin', email='admin@masaenterprise.local',
                 full_name='Admin User', role='admin')
    admin.set_password('admin123')
    db.session.add(admin)

    seller = User(username='seller1', email='seller@masaenterprise.local',
                  full_name='Jane Seller', role='seller',
                  phone='+256 700 000001', address='Kampala, Uganda')
    seller.set_password('seller123')
    db.session.add(seller)

    buyer = User(username='buyer1', email='buyer@masaenterprise.local',
                 full_name='John Buyer', role='buyer',
                 phone='+256 700 000002', address='Entebbe, Uganda')
    buyer.set_password('buyer123')
    db.session.add(buyer)

    cats = [
        Category(name='Electronics', slug='electronics', description='Gadgets and devices', icon='💻'),
        Category(name='Clothing', slug='clothing', description='Fashion and apparel', icon='👕'),
        Category(name='Food & Drinks', slug='food', description='Local food products', icon='🍎'),
        Category(name='Books', slug='books', description='Books and stationery', icon='📚'),
        Category(name='Home & Garden', slug='home', description='Home goods', icon='🏡'),
        Category(name='Sports', slug='sports', description='Sports equipment', icon='⚽'),
    ]
    for c in cats:
        db.session.add(c)

    db.session.commit()

    products = [
        Product(name='Wireless Headphones', description='High-quality Bluetooth headphones with noise cancellation. 30hr battery life, foldable design.', price=90000, stock=15, seller_id=seller.id, category_id=1),
        Product(name='USB-C Hub 7-in-1', description='Expand your laptop ports. 4K HDMI, 3x USB-A, SD card, USB-C PD charging.', price=35000, stock=30, seller_id=seller.id, category_id=1),
        Product(name='Cotton T-Shirt (White)', description='Premium 100% cotton unisex tee. Sizes S to XXL available.', price=15000, stock=100, seller_id=seller.id, category_id=2),
        Product(name='Organic Honey 500g', description='Pure local wildflower honey. No preservatives, raw and unfiltered.', price=18000, stock=50, seller_id=seller.id, category_id=3),
        Product(name='Python Programming Book', description='Comprehensive Python guide for beginners to advanced. 600 pages.', price=45000, stock=20, seller_id=seller.id, category_id=4),
        Product(name='Stainless Steel Water Bottle', description='1L insulated bottle, keeps cold 24hr / hot 12hr. BPA-free.', price=25000, stock=40, seller_id=seller.id, category_id=5),
    ]
    for p in products:
        db.session.add(p)

    db.session.commit()
    print("✅ Seed data created.")


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        seed_data()
    app.run(host='0.0.0.0', port=5000, debug=False)
