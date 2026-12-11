import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key-for-production")
DB_PATH = os.path.join(os.path.dirname(__file__), "store.db")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0)""")
        con.execute("""CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            category TEXT NOT NULL, price INTEGER NOT NULL,
            description TEXT NOT NULL, image TEXT NOT NULL DEFAULT '',
            stock INTEGER NOT NULL DEFAULT 0)""")
        con.execute("""CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            total INTEGER NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        con.execute("""CREATE TABLE IF NOT EXISTS order_items(
            id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL, quantity INTEGER NOT NULL,
            price INTEGER NOT NULL)""")
        count = con.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            samples = [
                ("Gaming PC Starter","PC",129800,"ゲーム入門におすすめのデスクトップPC。", "", 8),
                ("GeForce RTX Graphics Card","パーツ",79800,"高性能グラフィックカード。", "", 12),
                ("Mechanical Keyboard","周辺機器",8980,"打鍵感のよいメカニカルキーボード。", "", 25),
                ("Gaming Mouse","周辺機器",4980,"軽量で使いやすいゲーミングマウス。", "", 30),
                ("27-inch Gaming Monitor","周辺機器",32980,"高リフレッシュレート対応モニター。", "", 10),
                ("16GB DDR5 Memory","パーツ",6980,"デスクトップ向けDDR5メモリ。", "", 20),
                ("1TB NVMe SSD","パーツ",8980,"高速データ転送に対応したSSD。", "", 18),
                ("USB Gaming Headset","周辺機器",5980,"ボイスチャットにも使えるヘッドセット。", "", 16),
                ("Wi-Fi Router","周辺機器",7480,"家庭用高速Wi-Fiルーター。", "", 14),
                ("PC Case Mid Tower","パーツ",10800,"拡張性の高いミドルタワーケース。", "", 9),
            ]
            con.executemany("INSERT INTO products(name,category,price,description,image,stock) VALUES(?,?,?,?,?,?)", samples)

@app.context_processor
def inject_cart_count():
    return {"cart_count": sum(session.get("cart", {}).values())}

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("ログインしてください。", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("is_admin"):
            abort(403)
        return fn(*args, **kwargs)
    return wrapper

@app.route("/")
def index():
    keyword = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    sql = "SELECT * FROM products WHERE 1=1"
    params = []
    if keyword:
        sql += " AND (name LIKE ? OR description LIKE ?)"
        params += [f"%{keyword}%", f"%{keyword}%"]
    if category:
        sql += " AND category = ?"
        params.append(category)
    sql += " ORDER BY id DESC"
    with db() as con:
        products = con.execute(sql, params).fetchall()
    return render_template("index.html", products=products, keyword=keyword, category=category)

@app.route("/product/<int:product_id>")
def product_detail(product_id):
    with db() as con:
        product = con.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
    if not product:
        abort(404)
    return render_template("product.html", product=product)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("名前・メールアドレスを入力し、パスワードは8文字以上にしてください。", "danger")
            return redirect(url_for("register"))
        is_admin = int(email == os.environ.get("ADMIN_EMAIL", "admin@example.com").lower())
        try:
            with db() as con:
                con.execute("INSERT INTO users(name,email,password_hash,is_admin) VALUES(?,?,?,?)",
                            (name, email, generate_password_hash(password), is_admin))
            flash("登録しました。ログインしてください。", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("このメールアドレスは既に登録されています。", "danger")
    return render_template("auth.html", mode="register")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with db() as con:
            user = con.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["is_admin"] = bool(user["is_admin"])
            flash("ログインしました。", "success")
            return redirect(url_for("index"))
        flash("メールアドレスまたはパスワードが違います。", "danger")
    return render_template("auth.html", mode="login")

@app.route("/logout")
def logout():
    session.clear()
    flash("ログアウトしました。", "success")
    return redirect(url_for("index"))

@app.route("/cart")
def cart():
    cart_data = session.get("cart", {})
    items, total = [], 0
    with db() as con:
        for pid, qty in cart_data.items():
            p = con.execute("SELECT * FROM products WHERE id=?", (int(pid),)).fetchone()
            if p:
                subtotal = p["price"] * qty
                items.append({"product": p, "quantity": qty, "subtotal": subtotal})
                total += subtotal
    return render_template("cart.html", items=items, total=total)

@app.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    with db() as con:
        product = con.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
    if not product:
        abort(404)
    cart_data = session.get("cart", {})
    key = str(product_id)
    cart_data[key] = min(cart_data.get(key, 0) + 1, product["stock"])
    session["cart"] = cart_data
    flash("カートに追加しました。", "success")
    return redirect(request.referrer or url_for("index"))

@app.route("/cart/update", methods=["POST"])
def update_cart():
    cart_data = session.get("cart", {})
    with db() as con:
        for pid in list(cart_data):
            try:
                qty = int(request.form.get(f"qty_{pid}", 0))
            except ValueError:
                qty = 0
            p = con.execute("SELECT stock FROM products WHERE id=?", (int(pid),)).fetchone()
            cart_data[pid] = max(0, min(qty, p["stock"] if p else 0))
            if cart_data[pid] == 0:
                cart_data.pop(pid)
    session["cart"] = cart_data
    flash("カートを更新しました。", "success")
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["POST"])
@login_required
def checkout():
    cart_data = session.get("cart", {})
    if not cart_data:
        flash("カートが空です。", "warning")
        return redirect(url_for("cart"))
    with db() as con:
        total = 0
        products = []
        for pid, qty in cart_data.items():
            p = con.execute("SELECT * FROM products WHERE id=?", (int(pid),)).fetchone()
            if not p or qty > p["stock"] or qty < 1:
                flash("在庫が不足しています。カートを確認してください。", "danger")
                return redirect(url_for("cart"))
            total += p["price"] * qty
            products.append((p, qty))
        cur = con.execute("INSERT INTO orders(user_id,total) VALUES(?,?)", (session["user_id"], total))
        order_id = cur.lastrowid
        for p, qty in products:
            con.execute("INSERT INTO order_items(order_id,product_id,quantity,price) VALUES(?,?,?,?)",
                        (order_id, p["id"], qty, p["price"]))
            con.execute("UPDATE products SET stock=stock-? WHERE id=?", (qty, p["id"]))
    session["cart"] = {}
    flash(f"注文を受け付けました（注文番号: {order_id}）。このサイトは決済デモです。", "success")
    return redirect(url_for("orders"))

@app.route("/orders")
@login_required
def orders():
    with db() as con:
        rows = con.execute("SELECT * FROM orders WHERE user_id=? ORDER BY id DESC",
                           (session["user_id"],)).fetchall()
    return render_template("orders.html", orders=rows)

@app.route("/admin")
@admin_required
def admin():
    with db() as con:
        products = con.execute("SELECT * FROM products ORDER BY id DESC").fetchall()
        orders = con.execute("SELECT orders.*, users.name FROM orders JOIN users ON users.id=orders.user_id ORDER BY orders.id DESC LIMIT 10").fetchall()
    return render_template("admin.html", products=products, orders=orders)

@app.route("/admin/product", methods=["POST"])
@admin_required
def admin_add_product():
    fields = [request.form.get(x, "").strip() for x in ("name","category","description")]
    try:
        price, stock = int(request.form.get("price", 0)), int(request.form.get("stock", 0))
        if not all(fields) or price < 0 or stock < 0:
            raise ValueError()
        with db() as con:
            con.execute("INSERT INTO products(name,category,price,description,stock) VALUES(?,?,?,?,?)",
                        (fields[0], fields[1], price, fields[2], stock))
        flash("商品を登録しました。", "success")
    except ValueError:
        flash("入力内容を確認してください。", "danger")
    return redirect(url_for("admin"))

@app.route("/admin/product/<int:product_id>/delete", methods=["POST"])
@admin_required
def admin_delete_product(product_id):
    with db() as con:
        con.execute("DELETE FROM products WHERE id=?", (product_id,))
    flash("商品を削除しました。", "success")
    return redirect(url_for("admin"))

@app.errorhandler(403)
def forbidden(_):
    return render_template("message.html", title="アクセスできません", message="管理者専用ページです。"), 403

@app.errorhandler(404)
def not_found(_):
    return render_template("message.html", title="ページが見つかりません", message="指定されたページは存在しません。"), 404

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
