import re
import uuid
import json
import datetime
from database import save_order, get_orders_by_email
from logger_config import log_info, log_error

def validate_order_data(name, address, phone, email):
    errors = []
    if not name.strip():
        errors.append("ФИО обязательно")
    if not address.strip():
        errors.append("Адрес обязателен")
    if not phone.strip() or not re.match(r'^\+?\d{10,15}$', phone.strip()):
        errors.append("Телефон должен содержать 10-15 цифр, может начинаться с +")
    if not email.strip() or not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email.strip()):
        errors.append("Некорректный email")
    return errors

def place_order(cart, catalog, name, address, phone, email):
    # проверяем валидацию
    errors = validate_order_data(name, address, phone, email)
    if errors:
        return {'success': False, 'errors': errors}

    # формируем список товаров
    items_list = []
    total = 0.0
    for pid, qty in cart.get_items().items():
        product = catalog.get_product_by_id(pid)
        if product:
            items_list.append({
                'id': pid,
                'name': product['name'],
                'price': product['price'],
                'quantity': qty
            })
            total += product['price'] * qty

    if not items_list:
        return {'success': False, 'errors': ['Корзина пуста']}

    order_id = str(uuid.uuid4())[:8].upper()
    # сохраняем
    try:
        save_order(order_id, name.strip(), address.strip(), phone.strip(), email.strip(),
                   json.dumps(items_list, ensure_ascii=False), total)
        log_info(f"Заказ {order_id} сохранён на сумму {total}")
        cart.clear()
        return {'success': True, 'order_id': order_id, 'total': total, 'items': items_list}
    except Exception as e:
        log_error(f"Ошибка сохранения заказа: {e}", exc_info=True)
        return {'success': False, 'errors': ['Внутренняя ошибка сервера']}

def get_order_history(email):
    return get_orders_by_email(email)