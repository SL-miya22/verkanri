from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
import html
import os

PORT = 8000

PRODUCTS = [
    {
        "id": 1,
        "name": "ゲーミングPC RTX 4070",
        "category": "PC",
        "price": 198000,
        "description": "高性能なゲーミングPC。RTX 4070搭載。",
        "image": "🖥️"
    },
    {
        "id": 2,
        "name": "ゲーミングマウス G502",
        "category": "マウス",
        "price": 9980,
        "description": "高精度センサー搭載のゲーミングマウス。",
        "image": "🖱️"
    },
    {
        "id": 3,
        "name": "ゲーミングキーボード",
        "category": "キーボード",
        "price": 19800,
        "description": "RGBライティング対応のゲーミングキーボード。",
        "image": "⌨️"
    },
    {
        "id": 4,
        "name": "ゲーミングヘッドセット",
        "category": "ヘッドセット",
        "price": 16800,
        "description": "高音質でゲームを楽しめるヘッドセット。",
        "image": "🎧"
    },
    {
        "id": 5,
        "name": "24インチゲーミングモニター",
        "category": "モニター",
        "price": 29800,
        "description": "144Hz対応のゲーミングモニター。",
        "image": "🖥️"
    },
    {
        "id": 6,
        "name": "ゲーミングチェア",
        "category": "その他",
        "price": 24800,
        "description": "長時間のゲームにも使いやすいゲーミングチェア。",
        "image": "💺"
    }
]


def load_cart():
    if not os.path.exists("cart.json"):
        return {}

    try:
        with open("cart.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


def save_cart(cart):
    with open("cart.json", "w", encoding="utf-8") as f:
        json.dump(cart, f, ensure_ascii=False, indent=2)


def load_orders():
    if not os.path.exists("orders.json"):
        return []

    try:
        with open("orders.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []


def save_orders(orders):
    with open("orders.json", "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)


def money(value):
    return "¥" + f"{value:,}"


def page(title, content, cart_count=0):
    return f"""
<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(title)} | ApexTech Store</title>

<style>
* {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}}

body {{
    font-family:
        -apple-system,
        BlinkMacSystemFont,
        "Segoe UI",
        "Yu Gothic",
        sans-serif;
    background: #f4f7fb;
    color: #172033;
}}

a {{
    text-decoration: none;
    color: inherit;
}}

header {{
    background: #101c30;
    color: white;
    height: 82px;
    display: flex;
    align-items: center;
    padding: 0 45px;
    gap: 40px;
}}

.logo {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-right: auto;
}}

.logo-icon {{
    width: 48px;
    height: 48px;
    border-radius: 12px;
    background: linear-gradient(135deg,#1597ff,#665cff);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 25px;
    font-weight: bold;
}}

.logo-title {{
    font-size: 23px;
    font-weight: bold;
}}

.logo-sub {{
    font-size: 12px;
    color: #b9c4d8;
}}

nav {{
    display: flex;
    gap: 10px;
}}

nav a {{
    padding: 13px 18px;
    border-radius: 8px;
    font-weight: bold;
    color: #dce5f4;
}}

nav a:hover {{
    background: #237bea;
    color: white;
}}

.cart {{
    background: #26364f;
    padding: 13px 20px;
    border-radius: 9px;
    font-weight: bold;
}}

.hero {{
    min-height: 390px;
    background:
        linear-gradient(90deg,
        #091426 0%,
        #142d55 45%,
        #172a4b 100%);
    color: white;
    display: flex;
    align-items: center;
    padding: 45px 8%;
    position: relative;
    overflow: hidden;
}}

.hero::after {{
    content: "⚡";
    position: absolute;
    right: 12%;
    top: 35px;
    font-size: 230px;
    opacity: 0.08;
}}

.hero-text {{
    max-width: 650px;
    z-index: 1;
}}

.hero h1 {{
    font-size: 45px;
    line-height: 1.2;
    margin-bottom: 15px;
}}

.hero p {{
    font-size: 18px;
    color: #ccd9ec;
    margin-bottom: 25px;
}}

.btn {{
    display: inline-block;
    background: linear-gradient(135deg,#1687ff,#315de7);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 13px 24px;
    font-size: 15px;
    font-weight: bold;
    cursor: pointer;
}}

.btn:hover {{
    transform: translateY(-1px);
    opacity: 0.92;
}}

.container {{
    max-width: 1450px;
    margin: 30px auto;
    padding: 0 25px;
}}

.search {{
    display: flex;
    gap: 10px;
    margin-bottom: 28px;
}}

.search input {{
    flex: 1;
    border: 1px solid #d8deea;
    border-radius: 8px;
    padding: 15px;
    font-size: 16px;
}}

.layout {{
    display: grid;
    grid-template-columns: 230px 1fr;
    gap: 25px;
}}

.sidebar {{
    background: white;
    border-radius: 12px;
    padding: 25px;
    height: fit-content;
    box-shadow: 0 2px 12px rgba(0,0,0,.05);
}}

.sidebar h2 {{
    margin-bottom: 18px;
}}

.category {{
    display: block;
    padding: 12px 5px;
    color: #42516b;
    font-weight: 600;
}}

.category:hover {{
    color: #1677ed;
}}

.section-title {{
    font-size: 27px;
    margin-bottom: 20px;
}}

.products {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 18px;
}}

.product {{
    background: white;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 2px 13px rgba(0,0,0,.06);
    transition: .2s;
}}

.product:hover {{
    transform: translateY(-4px);
    box-shadow: 0 8px 25px rgba(0,0,0,.12);
}}

.product-image {{
    height: 190px;
    background: linear-gradient(135deg,#eef4fc,#dfe9f8);
    display: flex;
    justify-content: center;
    align-items: center;
    font-size: 90px;
}}

.product-info {{
    padding: 18px;
}}

.product-info h3 {{
    font-size: 17px;
    margin-bottom: 8px;
}}

.category-label {{
    display: inline-block;
    font-size: 12px;
    background: #e8f1ff;
    color: #2474d9;
    border-radius: 20px;
    padding: 5px 9px;
    margin-bottom: 10px;
}}

.price {{
    color: #0878ed;
    font-size: 22px;
    font-weight: bold;
    margin: 10px 0 15px;
}}

.product .btn {{
    width: 100%;
}}

.detail {{
    background: white;
    border-radius: 14px;
    padding: 35px;
    max-width: 1000px;
    margin: 40px auto;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 40px;
}}

.detail-image {{
    background: #edf3fb;
    min-height: 350px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 160px;
    border-radius: 12px;
}}

.detail h1 {{
    font-size: 30px;
    margin: 15px 0;
}}

.description {{
    color: #66738a;
    line-height: 1.8;
    margin: 20px 0;
}}

.cart-box,
.checkout {{
    background: white;
    border-radius: 12px;
    padding: 30px;
    max-width: 1000px;
    margin: 35px auto;
    box-shadow: 0 2px 12px rgba(0,0,0,.05);
}}

.cart-item {{
    display: flex;
    align-items: center;
    gap: 20px;
    padding: 20px 0;
    border-bottom: 1px solid #e4e8ef;
}}

.cart-item-icon {{
    width: 80px;
    height: 80px;
    background: #eef4fc;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 40px;
}}

.cart-info {{
    flex: 1;
}}

.quantity {{
    display: flex;
    gap: 8px;
    align-items: center;
}}

.quantity button {{
    width: 32px;
    height: 32px;
    border: 1px solid #ccd5e4;
    background: white;
    cursor: pointer;
    border-radius: 5px;
}}

.total {{
    text-align: right;
    font-size: 26px;
    font-weight: bold;
    color: #0878ed;
    margin-top: 25px;
}}

.form-group {{
    margin-bottom: 18px;
}}

.form-group label {{
    display: block;
    font-weight: bold;
    margin-bottom: 7px;
}}

.form-group input,
.form-group textarea {{
    width: 100%;
    padding: 13px;
    border: 1px solid #d1d8e4;
    border-radius: 7px;
    font-size: 15px;
}}

footer {{
    margin-top: 60px;
    background: #101c30;
    color: #aebbd0;
    text-align: center;
    padding: 30px;
}}

.empty {{
    text-align: center;
    padding: 80px 20px;
}}

@media(max-width: 1000px) {{
    .products {{
        grid-template-columns: repeat(2,1fr);
    }}

    .layout {{
        grid-template-columns: 1fr;
    }}

    header {{
        padding: 0 20px;
    }}

    nav {{
        display: none;
    }}
}}

@media(max-width: 600px) {{
    .products {{
        grid-template-columns: 1fr;
    }}

    .hero h1 {{
        font-size: 30px;
    }}

    .detail {{
        grid-template-columns: 1fr;
    }}

    .logo-sub {{
        display: none;
    }}
}}
</style>
</head>

<body>

<header>
<a href="/" class="logo">
    <div class="logo-icon">A</div>
    <div>
        <div class="logo-title">ApexTech Store</div>
        <div class="logo-sub">PC・周辺機器のオンラインショップ</div>
    </div>
</a>

<nav>
    <a href="/">🏠 ホーム</a>
    <a href="/?category=all">▦ 商品一覧</a>
    <a href="/?category=PC">カテゴリ</a>
</nav>

<a href="/cart" class="cart">
    🛒 カート ({cart_count})
</a>
</header>

{content}

<footer>
    <p>ApexTech Store</p>
    <p>PC・ゲーミング周辺機器のオンラインショップ</p>
    <p style="margin-top:10px;">© 2026 ApexTech Store</p>
</footer>

</body>
</html>
"""


def product_card(product):
    return f"""
<div class="product">
    <a href="/product?id={product['id']}">
        <div class="product-image">{product['image']}</div>
    </a>

    <div class="product-info">
        <span class="category-label">
            {html.escape(product['category'])}
        </span>

        <h3>{html.escape(product['name'])}</h3>

        <div class="price">
            {money(product['price'])}
        </div>

        <form action="/add" method="post">
            <input type="hidden" name="id" value="{product['id']}">
            <button class="btn" type="submit">
                🛒 カートに追加
            </button>
        </form>
    </div>
</div>
"""


class Handler(BaseHTTPRequestHandler):

    def send_html(self, content, status=200):
        data = content.encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()

        self.wfile.write(data)

    def redirect(self, location):
        self.send_response(302)
        self.send_header("Location", location)
        self.end_headers()

    def do_GET(self):

        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        cart = load_cart()
        cart_count = sum(cart.values())

        # ホーム
        if path == "/":

            category = query.get("category", ["all"])[0]
            keyword = query.get("q", [""])[0].lower()

            products = PRODUCTS

            if category != "all":
                products = [
                    p for p in products
                    if p["category"] == category
                ]

            if keyword:
                products = [
                    p for p in products
                    if keyword in p["name"].lower()
                ]

            cards = "".join(product_card(p) for p in products)

            content = f"""
<section class="hero">
    <div class="hero-text">
        <h1>最高のゲーミング環境を、<br>もっと身近に。</h1>

        <p>
            ApexTech Storeで始める、<br>
            新しいPCライフ
        </p>

        <a href="#products" class="btn">
            今すぐ商品を見る →
        </a>
    </div>
</section>

<div class="container">

<form class="search" action="/" method="get">
    <input
        type="text"
        name="q"
        placeholder="商品を検索..."
        value="{html.escape(query.get("q", [""])[0])}">
    <button class="btn">🔍 検索</button>
</form>

<div class="layout">

<aside class="sidebar">
    <h2>カテゴリ</h2>

    <a class="category" href="/?category=PC">
        🖥️ PC・ゲーミングPC
    </a>

    <a class="category" href="/?category=マウス">
        🖱️ マウス
    </a>

    <a class="category" href="/?category=キーボード">
        ⌨️ キーボード
    </a>

    <a class="category" href="/?category=ヘッドセット">
        🎧 ヘッドセット
    </a>

    <a class="category" href="/?category=モニター">
        🖥️ モニター
    </a>

    <a class="category" href="/?category=all">
        すべて見る →
    </a>
</aside>

<main id="products">

<h2 class="section-title">
    {("おすすめ商品" if category == "all" else html.escape(category) + "の商品")}
</h2>

<div class="products">
    {cards if cards else "<p>商品が見つかりませんでした。</p>"}
</div>

</main>

</div>
</div>
"""

            self.send_html(page(
                "ホーム",
                content,
                cart_count
            ))

        # 商品詳細
        elif path == "/product":

            try:
                product_id = int(query.get("id", ["0"])[0])
            except:
                product_id = 0

            product = next(
                (p for p in PRODUCTS if p["id"] == product_id),
                None
            )

            if not product:
                self.send_html(
                    page("エラー", "<div class='empty'><h2>商品が見つかりません</h2></div>"),
                    404
                )
                return

            content = f"""
<div class="container">

<div class="detail">

<div class="detail-image">
    {product["image"]}
</div>

<div>
    <span class="category-label">
        {html.escape(product["category"])}
    </span>

    <h1>{html.escape(product["name"])}</h1>

    <div class="price">
        {money(product["price"])}
    </div>

    <p class="description">
        {html.escape(product["description"])}
    </p>

    <form action="/add" method="post">
        <input type="hidden" name="id" value="{product["id"]}">
        <button class="btn">
            🛒 カートに追加
        </button>
    </form>

</div>

</div>

</div>
"""

            self.send_html(page(
                product["name"],
                content,
                cart_count
            ))

        # カート
        elif path == "/cart":

            if not cart:
                content = """
<div class="cart-box">
    <div class="empty">
        <h2>🛒 カートは空です</h2>
        <p style="margin:20px 0;">
            商品を追加してください。
        </p>
        <a class="btn" href="/">
            商品を見る
        </a>
    </div>
</div>
"""

            else:

                items = []
                total = 0

                for product_id, quantity in cart.items():

                    product = next(
                        (p for p in PRODUCTS
                         if p["id"] == int(product_id)),
                        None
                    )

                    if not product:
                        continue

                    subtotal = product["price"] * quantity
                    total += subtotal

                    items.append(f"""
<div class="cart-item">

<div class="cart-item-icon">
    {product["image"]}
</div>

<div class="cart-info">
    <h3>{html.escape(product["name"])}</h3>

    <p>
        {money(product["price"])}
    </p>
</div>

<div class="quantity">

<form action="/update" method="post">
    <input type="hidden" name="id" value="{product["id"]}">
    <input type="hidden" name="quantity" value="{max(0, quantity - 1)}">
    <button type="submit">−</button>
</form>

<span>{quantity}</span>

<form action="/update" method="post">
    <input type="hidden" name="id" value="{product["id"]}">
    <input type="hidden" name="quantity" value="{quantity + 1}">
    <button type="submit">＋</button>
</form>

</div>

<div>
    <strong>{money(subtotal)}</strong>
</div>

</div>
""")

                content = f"""
<div class="cart-box">

<h1>🛒 ショッピングカート</h1>

{"".join(items)}

<div class="total">
    合計 {money(total)}
</div>

<div style="text-align:right;margin-top:20px;">

<a href="/" class="btn" style="background:#66738a;">
    買い物を続ける
</a>

<a href="/checkout" class="btn">
    注文手続きへ →
</a>

</div>

</div>
"""

            self.send_html(page(
                "カート",
                content,
                cart_count
            ))

        # 注文
        elif path == "/checkout":

            if not cart:
                self.redirect("/cart")
                return

            total = 0

            for product_id, quantity in cart.items():
                product = next(
                    (p for p in PRODUCTS
                     if p["id"] == int(product_id)),
                    None
                )

                if product:
                    total += product["price"] * quantity

            content = f"""
<div class="checkout">

<h1>注文情報入力</h1>

<p style="margin:15px 0 25px;">
    お届け先の情報を入力してください。
</p>

<form action="/order" method="post">

<div class="form-group">
    <label>お名前</label>
    <input
        type="text"
        name="name"
        required
        placeholder="山田 太郎">
</div>

<div class="form-group">
    <label>メールアドレス</label>
    <input
        type="email"
        name="email"
        required
        placeholder="example@example.com">
</div>

<div class="form-group">
    <label>住所</label>
    <input
        type="text"
        name="address"
        required
        placeholder="東京都○○区○○">
</div>

<div class="form-group">
    <label>電話番号</label>
    <input
        type="text"
        name="phone"
        required
        placeholder="090-0000-0000">
</div>

<div class="total">
    お支払い金額：{money(total)}
</div>

<div style="margin-top:25px;">
    <button class="btn" type="submit">
        注文を確定する
    </button>
</div>

</form>

</div>
"""

            self.send_html(page(
                "注文手続き",
                content,
                cart_count
            ))

        # 注文完了
        elif path == "/complete":

            content = """
<div class="checkout">

<div class="empty">

<h1>🎉 ご注文ありがとうございます！</h1>

<p style="margin:20px 0;">
    ご注文を受け付けました。
</p>

<p style="margin-bottom:25px;">
    ご入力いただいたメールアドレスに<br>
    注文確認メールが送信された想定です。
</p>

<a href="/" class="btn">
    ショッピングを続ける
</a>

</div>

</div>
"""

            self.send_html(page(
                "注文完了",
                content,
                0
            ))

        else:
            self.send_html(
                page("404", "<div class='empty'><h2>ページがありません</h2></div>"),
                404
            )

    def do_POST(self):

        parsed = urlparse(self.path)

        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        data = parse_qs(body)

        # カート追加
        if parsed.path == "/add":

            product_id = data.get("id", [""])[0]

            cart = load_cart()

            if product_id:
                cart[product_id] = cart.get(product_id, 0) + 1

            save_cart(cart)

            self.redirect("/cart")

        # 数量変更
        elif parsed.path == "/update":

            product_id = data.get("id", [""])[0]
            quantity = int(data.get("quantity", ["0"])[0])

            cart = load_cart()

            if quantity <= 0:
                cart.pop(product_id, None)
            else:
                cart[product_id] = quantity

            save_cart(cart)

            self.redirect("/cart")

        # 注文
        elif parsed.path == "/order":

            name = data.get("name", [""])[0]
            email = data.get("email", [""])[0]
            address = data.get("address", [""])[0]
            phone = data.get("phone", [""])[0]

            cart = load_cart()

            orders = load_orders()

            order = {
                "name": name,
                "email": email,
                "address": address,
                "phone": phone,
                "cart": cart
            }

            orders.append(order)

            save_orders(orders)

            save_cart({})

            self.redirect("/complete")

        else:
            self.send_html("Not Found", 404)


if __name__ == "__main__":
    print()
    print("==============================")
    print("   ApexTech Store")
    print("==============================")
    print()
    print(f"ECサイトを起動しました")
    print(f"http://localhost:{PORT}")
    print()
    print("終了する場合は Ctrl + C")
    print()

    server = HTTPServer(
        ("localhost", PORT),
        Handler
    )

    server.serve_forever()
