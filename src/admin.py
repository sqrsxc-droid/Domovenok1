from database import get_all_orders, update_order_status
from catalog import Catalog
from logger_config import log_info, log_error
import uuid

class Admin:
    def __init__(self, catalog):
        self.catalog = catalog

    def view_all_orders(self):
        return get_all_orders()

    def change_order_status(self, order_id, new_status):
        allowed = ['новый', 'в обработке', 'доставлен', 'отменён']
        if new_status not in allowed:
            return False, "Недопустимый статус"
        try:
            update_order_status(order_id, new_status)
            log_info(f"Статус заказа {order_id} изменён на {new_status}")
            return True, "Статус обновлён"
        except Exception as e:
            log_error(f"Ошибка обновления статуса: {e}", exc_info=True)
            return False, "Ошибка БД"

    def add_product(self, category_name, name, price, stock, description):
        product_id = 'pr_' + str(uuid.uuid4())[:6]
        new_product = {
            'id': product_id,
            'name': name,
            'price': float(price),
            'stock': int(stock),
            'description': description,
            'category': category_name
        }
        self.catalog.add_product(new_product)
        log_info(f"Добавлен товар {product_id}")
        return True

    def edit_product(self, product_id, **kwargs):
        return self.catalog.update_product(product_id, kwargs)

    def delete_product(self, product_id):
        self.catalog.delete_product(product_id)
        log_info(f"Удалён товар {product_id}")
        return True