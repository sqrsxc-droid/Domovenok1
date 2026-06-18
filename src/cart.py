from logger_config import log_info, log_warning

class Cart:
    def __init__(self):
        self.items = {}  # {product_id: quantity}

    def add_item(self, product_id, quantity=1):
        if product_id in self.items:
            self.items[product_id] += quantity
        else:
            self.items[product_id] = quantity
        log_info(f"Добавлен товар {product_id} в количестве {quantity}")

    def remove_item(self, product_id):
        if product_id in self.items:
            del self.items[product_id]
            log_info(f"Товар {product_id} удалён из корзины")
        else:
            log_warning(f"Попытка удалить отсутствующий товар {product_id}")

    def change_quantity(self, product_id, new_quantity):
        if new_quantity <= 0:
            self.remove_item(product_id)
        else:
            if product_id in self.items:
                self.items[product_id] = new_quantity
                log_info(f"Количество товара {product_id} изменено на {new_quantity}")
            else:
                log_warning(f"Попытка изменить количество отсутствующего товара {product_id}")

    def get_items(self):
        return self.items

    def get_total(self, catalog):
        total = 0.0
        for pid, qty in self.items.items():
            product = catalog.get_product_by_id(pid)
            if product:
                total += product['price'] * qty
        return total

    def clear(self):
        self.items.clear()
        log_info("Корзина очищена")