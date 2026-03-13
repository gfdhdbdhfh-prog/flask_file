from flask import Flask, session, request, redirect, url_for, flash, get_flashed_messages
import json
import os

app = Flask(__name__)
app.secret_key = 'супер-секретный-ключ-для-сессий-измените'

DATA_FILE = 'data.json'

def read_data():
    """Читает data.json, создаёт с настройками по умолчанию, если файла нет."""
    if not os.path.exists(DATA_FILE):
        default_data = {
            "card_number": "1234 5678 9012 3456",
            "promo_codes": {
                "СКИДКА10": 10,
                "СТАРТ5": 5
            },
            "products": [
                # Старые товары
                {
                    "id": 1,
                    "name": "🗡️ Меч 1-разка",
                    "price": 220,
                    "description": "Это супер меч. Но только на 1 раз.",
                    "image_url": "https://via.placeholder.com/200?text=Меч"
                },
                {
                    "id": 2,
                    "name": "🧪 Хал зелье",
                    "price": 135,
                    "description": "При применении: +28 к макс. здоровью, +12 к урону. Эффекты: Жал, Прими здоровье (6), Последние IV, Огнестойкость, Сила IV, Регенерация (длительность 00:30).",
                    "image_url": "https://via.placeholder.com/200?text=Зелье"
                },
                {
                    "id": 3,
                    "name": "👨‍🚀 Шлем космонавта",
                    "price": 150,
                    "description": "Это украшение. Внимание: имеет проклятие несьёмности.\n\nХарактеристики:\n• Голова +10%: Скорость атаки\n• Голова +10%: Безение\n• Голова +10%: Максимальное здоровье\n• Голова +10%: Скорость\n• Голова +5%: Гравитация",
                    "image_url": "https://via.placeholder.com/200?text=Шлем"
                },
                # Новый товар
                {
                    "id": 4,
                    "name": "📦 Кит «Пустота»",
                    "price": 26,
                    "description": "Хороший сет для хорошего старта.",
                    "image_url": "https://via.placeholder.com/200?text=Кит+Пустота"
                }
            ]
        }
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(default_data, f, indent=4, ensure_ascii=False)
        return default_data
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def render_flash_messages():
    """Возвращает HTML для отображения flash-сообщений."""
    messages = get_flashed_messages(with_categories=True)
    if not messages:
        return ''
    html = ''
    for category, message in messages:
        html += f'<div class="alert alert-{category}">{message}</div>'
    return html

def get_cart():
    """Возвращает текущую корзину из сессии."""
    return session.get('cart', {})

def save_cart(cart):
    """Сохраняет корзину в сессию."""
    session['cart'] = cart

def calculate_total(cart, products, promo_discount=0):
    """Рассчитывает общую стоимость корзины с учётом скидки."""
    total = 0
    for item in cart:
        product = next((p for p in products if p['id'] == item['product_id']), None)
        if product:
            total += product['price'] * item['quantity']
    if promo_discount:
        total = total * (100 - promo_discount) / 100
    return total

def get_order_comment(cart, products):
    """Формирует комментарий для перевода: список товаров с количеством."""
    items = []
    for item in cart:
        product = next((p for p in products if p['id'] == item['product_id']), None)
        if product:
            items.append(f"{product['name']} x{item['quantity']}")
    return "Заказ: " + ", ".join(items) if items else ""

@app.route('/')
def index():
    data = read_data()
    products = data['products']
    cart = get_cart()
    cart_count = sum(item['quantity'] for item in cart.values())
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>✨ Космо-Магазин ✨</title>
    <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;600;700&display=swap" rel="stylesheet">
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Montserrat', sans-serif;
            background: linear-gradient(135deg, #1e1e2f 0%, #2a2a40 100%);
            min-height: 100vh;
            color: white;
        }}
        .navbar {{
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 1rem 2rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid rgba(255,255,255,0.2);
        }}
        .navbar a {{
            color: white;
            text-decoration: none;
            font-weight: 600;
            margin-left: 1.5rem;
            transition: opacity 0.3s;
        }}
        .navbar a:hover {{
            opacity: 0.8;
        }}
        .cart-icon {{
            background: rgba(255,255,255,0.25);
            padding: 0.5rem 1rem;
            border-radius: 30px;
            border: 1px solid rgba(255,255,255,0.3);
        }}
        .container {{
            max-width: 1200px;
            margin: 2rem auto;
            padding: 0 1rem;
        }}
        .title {{
            font-size: 2.5rem;
            text-align: center;
            margin-bottom: 2rem;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }}
        .products-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 2rem;
        }}
        .product-card {{
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 1.5rem;
            border: 1px solid rgba(255,255,255,0.2);
            transition: transform 0.3s;
        }}
        .product-card:hover {{
            transform: translateY(-5px);
            background: rgba(255, 255, 255, 0.15);
        }}
        .product-image {{
            width: 100%;
            height: 200px;
            object-fit: cover;
            border-radius: 10px;
            margin-bottom: 1rem;
        }}
        .product-name {{
            font-size: 1.3rem;
            font-weight: 600;
            margin-bottom: 0.5rem;
        }}
        .product-price {{
            font-size: 1.5rem;
            font-weight: 700;
            margin: 0.5rem 0;
            color: #ffd700;
        }}
        .product-description {{
            opacity: 0.8;
            margin-bottom: 1rem;
            font-size: 0.9rem;
            white-space: pre-line;
        }}
        .btn {{
            display: inline-block;
            background: white;
            color: #2a2a40;
            padding: 0.8rem 1.5rem;
            border-radius: 30px;
            text-decoration: none;
            font-weight: 600;
            transition: all 0.3s;
            border: none;
            cursor: pointer;
        }}
        .btn:hover {{
            transform: scale(1.05);
            background: #f0f0f0;
        }}
        .alert {{
            padding: 1rem;
            border-radius: 10px;
            margin-bottom: 1rem;
            animation: slideIn 0.3s ease;
        }}
        .alert-success {{
            background: rgba(76, 175, 80, 0.3);
            border: 1px solid #4caf50;
        }}
        .alert-warning {{
            background: rgba(255, 193, 7, 0.3);
            border: 1px solid #ffc107;
        }}
        .alert-danger {{
            background: rgba(244, 67, 54, 0.3);
            border: 1px solid #f44336;
        }}
        @keyframes slideIn {{
            from {{
                transform: translateY(-20px);
                opacity: 0;
            }}
            to {{
                transform: translateY(0);
                opacity: 1;
            }}
        }}
    </style>
</head>
<body>
    <div class="navbar">
        <div style="font-size: 1.5rem; font-weight: 700;">🚀 Космо-Магазин</div>
        <div>
            <a href="/">Главная</a>
            <a href="/cart" class="cart-icon">Корзина ({cart_count})</a>
        </div>
    </div>
    <div class="container">
        {render_flash_messages()}
        <h1 class="title">Легендарные товары</h1>
        <div class="products-grid">
            {''.join(f'''
            <div class="product-card">
                <img src="{p['image_url']}" alt="{p['name']}" class="product-image">
                <div class="product-name">{p['name']}</div>
                <div class="product-price">{p['price']} ₽</div>
                <div class="product-description">{p['description']}</div>
                <a href="/add_to_cart/{p['id']}" class="btn">В корзину</a>
            </div>
            ''' for p in products)}
        </div>
    </div>
</body>
</html>'''

@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):
    data = read_data()
    product = next((p for p in data['products'] if p['id'] == product_id), None)
    if not product:
        flash('Товар не найден.', 'danger')
        return redirect(url_for('index'))
    cart = get_cart()
    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += 1
    else:
        cart[str(product_id)] = {'product_id': product_id, 'quantity': 1}
    save_cart(cart)
    flash(f'{product["name"]} добавлен в корзину!', 'success')
    return redirect(url_for('index'))

@app.route('/cart', methods=['GET', 'POST'])
def cart():
    data = read_data()
    cart = get_cart()
    products = data['products']
    promo_discount = session.get('promo_discount', 0)
    promo_code = session.get('promo_code', '')

    if request.method == 'POST':
        # Применение промокода
        code = request.form.get('promo_code', '').upper().strip()
        if code:
            if code in data['promo_codes']:
                discount = data['promo_codes'][code]
                session['promo_discount'] = discount
                session['promo_code'] = code
                flash(f'Промокод применён: скидка {discount}%!', 'success')
            else:
                flash('Неверный промокод.', 'warning')
        return redirect(url_for('cart'))

    # Подготовка элементов корзины
    cart_items = []
    total = 0
    for key, item in cart.items():
        product = next((p for p in products if p['id'] == item['product_id']), None)
        if product:
            cart_items.append({
                'product': product,
                'quantity': item['quantity'],
                'subtotal': product['price'] * item['quantity']
            })
            total += product['price'] * item['quantity']

    final_total = total
    if promo_discount:
        final_total = total * (100 - promo_discount) / 100

    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Корзина</title>
    <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;600;700&display=swap" rel="stylesheet">
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Montserrat', sans-serif;
            background: linear-gradient(135deg, #1e1e2f 0%, #2a2a40 100%);
            min-height: 100vh;
            color: white;
        }}
        .navbar {{
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 1rem 2rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid rgba(255,255,255,0.2);
        }}
        .navbar a {{
            color: white;
            text-decoration: none;
            font-weight: 600;
            margin-left: 1.5rem;
            transition: opacity 0.3s;
        }}
        .navbar a:hover {{
            opacity: 0.8;
        }}
        .cart-icon {{
            background: rgba(255,255,255,0.25);
            padding: 0.5rem 1rem;
            border-radius: 30px;
            border: 1px solid rgba(255,255,255,0.3);
        }}
        .container {{
            max-width: 900px;
            margin: 2rem auto;
            padding: 0 1rem;
        }}
        .cart-items {{
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 2rem;
            margin-bottom: 2rem;
        }}
        .cart-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 1rem 0;
            border-bottom: 1px solid rgba(255,255,255,0.2);
        }}
        .cart-item:last-child {{
            border-bottom: none;
        }}
        .item-info {{
            flex: 2;
        }}
        .item-name {{
            font-weight: 600;
            font-size: 1.2rem;
        }}
        .item-price {{
            color: #ffd700;
        }}
        .item-quantity {{
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}
        .quantity-btn {{
            background: rgba(255,255,255,0.2);
            border: 1px solid rgba(255,255,255,0.3);
            color: white;
            width: 30px;
            height: 30px;
            border-radius: 50%;
            cursor: pointer;
            font-size: 1.2rem;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            text-decoration: none;
        }}
        .quantity-btn:hover {{
            background: rgba(255,255,255,0.3);
        }}
        .item-subtotal {{
            font-weight: 600;
            min-width: 100px;
            text-align: right;
        }}
        .promo-section {{
            background: rgba(255,255,255,0.05);
            border-radius: 15px;
            padding: 1.5rem;
            margin: 1.5rem 0;
        }}
        .promo-form {{
            display: flex;
            gap: 1rem;
        }}
        .promo-input {{
            flex: 1;
            padding: 0.8rem;
            border: none;
            border-radius: 10px;
            background: rgba(255,255,255,0.2);
            color: white;
            font-size: 1rem;
        }}
        .promo-input::placeholder {{
            color: rgba(255,255,255,0.7);
        }}
        .total {{
            font-size: 1.5rem;
            font-weight: 700;
            text-align: right;
            margin-top: 1rem;
        }}
        .btn {{
            display: inline-block;
            background: white;
            color: #2a2a40;
            padding: 0.8rem 1.5rem;
            border-radius: 30px;
            text-decoration: none;
            font-weight: 600;
            transition: all 0.3s;
            border: none;
            cursor: pointer;
        }}
        .btn:hover {{
            transform: scale(1.05);
            background: #f0f0f0;
        }}
        .btn-block {{
            display: block;
            width: 100%;
            text-align: center;
        }}
        .alert {{
            padding: 1rem;
            border-radius: 10px;
            margin-bottom: 1rem;
            animation: slideIn 0.3s ease;
        }}
        .alert-success {{
            background: rgba(76, 175, 80, 0.3);
            border: 1px solid #4caf50;
        }}
        .alert-warning {{
            background: rgba(255, 193, 7, 0.3);
            border: 1px solid #ffc107;
        }}
        @keyframes slideIn {{
            from {{
                transform: translateY(-20px);
                opacity: 0;
            }}
            to {{
                transform: translateY(0);
                opacity: 1;
            }}
        }}
        .empty-cart {{
            text-align: center;
            padding: 3rem;
        }}
    </style>
</head>
<body>
    <div class="navbar">
        <div style="font-size: 1.5rem; font-weight: 700;">🚀 Космо-Магазин</div>
        <div>
            <a href="/">Главная</a>
            <a href="/cart" class="cart-icon">Корзина ({sum(item['quantity'] for item in cart.values())})</a>
        </div>
    </div>
    <div class="container">
        {render_flash_messages()}
        <h1 class="title">Ваша корзина</h1>
        {f'''
        <div class="cart-items">
            {''.join(f'''
            <div class="cart-item">
                <div class="item-info">
                    <div class="item-name">{item['product']['name']}</div>
                    <div class="item-price">{item['product']['price']} ₽</div>
                </div>
                <div class="item-quantity">
                    <a href="/update_cart/{item['product']['id']}?action=decrease" class="quantity-btn">−</a>
                    <span>{item['quantity']}</span>
                    <a href="/update_cart/{item['product']['id']}?action=increase" class="quantity-btn">+</a>
                </div>
                <div class="item-subtotal">{item['subtotal']} ₽</div>
            </div>
            ''' for item in cart_items)}
            <div class="promo-section">
                <form method="post" class="promo-form">
                    <input type="text" name="promo_code" class="promo-input" placeholder="Введите промокод" value="{promo_code}">
                    <button type="submit" class="btn">Применить</button>
                </form>
                {f'<p style="margin-top: 0.5rem; color: #ffd700;">Промокод {promo_code} активен: скидка {promo_discount}%</p>' if promo_discount else ''}
            </div>
            <div class="total">
                Итого: {final_total:.2f} ₽
            </div>
            <a href="/checkout" class="btn btn-block" style="margin-top: 1rem;">Оформить заказ</a>
        </div>
        ''' if cart_items else '<div class="empty-cart"><p>Корзина пуста</p><a href="/" class="btn">Вернуться к покупкам</a></div>'}
    </div>
</body>
</html>'''

@app.route('/update_cart/<int:product_id>')
def update_cart(product_id):
    action = request.args.get('action')
    cart = get_cart()
    key = str(product_id)
    if key in cart:
        if action == 'increase':
            cart[key]['quantity'] += 1
        elif action == 'decrease':
            cart[key]['quantity'] -= 1
            if cart[key]['quantity'] <= 0:
                del cart[key]
    save_cart(cart)
    return redirect(url_for('cart'))

@app.route('/checkout')
def checkout():
    data = read_data()
    cart = get_cart()
    products = data['products']
    if not cart:
        flash('Корзина пуста.', 'warning')
        return redirect(url_for('index'))
    promo_discount = session.get('promo_discount', 0)
    total = calculate_total(list(cart.values()), products, promo_discount)
    card_number = data['card_number']
    comment = get_order_comment(list(cart.values()), products)
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Оформление заказа</title>
    <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;600;700&display=swap" rel="stylesheet">
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Montserrat', sans-serif;
            background: linear-gradient(135deg, #1e1e2f 0%, #2a2a40 100%);
            min-height: 100vh;
            color: white;
        }}
        .navbar {{
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            padding: 1rem 2rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid rgba(255,255,255,0.2);
        }}
        .navbar a {{
            color: white;
            text-decoration: none;
            font-weight: 600;
            margin-left: 1.5rem;
            transition: opacity 0.3s;
        }}
        .navbar a:hover {{
            opacity: 0.8;
        }}
        .container {{
            max-width: 600px;
            margin: 2rem auto;
            padding: 0 1rem;
        }}
        .checkout-card {{
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 2rem;
            text-align: center;
        }}
        .total-amount {{
            font-size: 2rem;
            font-weight: 700;
            margin: 1rem 0;
            color: #ffd700;
        }}
        .card-number-box {{
            background: rgba(255,255,255,0.2);
            border-radius: 15px;
            padding: 1.5rem;
            margin: 1.5rem 0;
            border: 2px dashed white;
        }}
        .card-number {{
            font-size: 1.8rem;
            font-weight: 700;
            letter-spacing: 3px;
            font-family: monospace;
            word-break: break-word;
        }}
        .comment-box {{
            background: rgba(255,255,255,0.15);
            border-radius: 10px;
            padding: 1rem;
            margin: 1rem 0;
            border: 1px solid rgba(255,255,255,0.3);
            font-size: 1rem;
            word-break: break-word;
        }}
        .copy-btn {{
            background: white;
            color: #2a2a40;
            border: none;
            border-radius: 30px;
            padding: 0.8rem 2rem;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            margin: 0.5rem;
            transition: all 0.3s;
        }}
        .copy-btn:hover {{
            transform: scale(1.05);
            background: #f0f0f0;
        }}
        .btn {{
            display: inline-block;
            background: white;
            color: #2a2a40;
            padding: 0.8rem 1.5rem;
            border-radius: 30px;
            text-decoration: none;
            font-weight: 600;
            transition: all 0.3s;
        }}
        .btn:hover {{
            transform: scale(1.05);
            background: #f0f0f0;
        }}
    </style>
</head>
<body>
    <div class="navbar">
        <div style="font-size: 1.5rem; font-weight: 700;">🚀 Космо-Магазин</div>
        <div>
            <a href="/">Главная</a>
            <a href="/cart">Корзина</a>
        </div>
    </div>
    <div class="container">
        <div class="checkout-card">
            <h1 class="title">Оформление заказа</h1>
            <p>Спасибо за покупку!</p>
            <p class="total-amount">{total:.2f} ₽</p>
            <div class="card-number-box">
                <p style="margin-bottom: 1rem;">Переведите сумму на карту:</p>
                <div class="card-number">{card_number}</div>
                <button class="copy-btn" onclick="copyCardNumber()">📋 Копировать номер</button>
            </div>
            <div class="comment-box">
                <p><strong>Комментарий к переводу:</strong></p>
                <p>{comment}</p>
                <button class="copy-btn" onclick="copyComment()">📋 Копировать комментарий</button>
            </div>
            <a href="/" class="btn">На главную</a>
        </div>
    </div>
    <script>
    function copyCardNumber() {{
        const cardNumber = "{card_number}";
        navigator.clipboard.writeText(cardNumber).then(() => {{
            alert('Номер карты скопирован!');
        }});
    }}
    function copyComment() {{
        const comment = `{comment}`;
        navigator.clipboard.writeText(comment).then(() => {{
            alert('Комментарий скопирован!');
        }});
    }}
    </script>
</body>
</html>'''

@app.route('/clear_cart')
def clear_cart():
    session.pop('cart', None)
    session.pop('promo_discount', None)
    session.pop('promo_code', None)
    flash('Корзина очищена.', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)