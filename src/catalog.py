import json
import os
from logger_config import log_info, log_error

DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'products.json')

class Catalog:
    def __init__(self):
        self.categories = []
        self.products = []  # плоский список для удобства
        self.load_data()

    def load_data(self):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.categories = data.get('categories', [])
                self.products = []
                for cat in self.categories:
                    for p in cat.get('products', []):
                        p['category'] = cat['name']  # добавим категорию для фильтрации
                        self.products.append(p)
            log_info(f"Загружено {len(self.products)} товаров из {DATA_FILE}")
        except FileNotFoundError:
            log_error(f"Файл {DATA_FILE} не найден")
            self.products = []
        except json.JSONDecodeError as e:
            log_error(f"Ошибка парсинга JSON: {e}")
            self.products = []

    def get_all_products(self):
        return self.products

    def search_by_name(self, query):
        query = query.lower()
        return [p for p in self.products if query in p['name'].lower()]

    def filter_by_category(self, category):
        return [p for p in self.products if p.get('category', '').lower() == category.lower()]

    def filter_by_price(self, min_price, max_price):
        return [p for p in self.products if min_price <= p['price'] <= max_price]

    def get_product_by_id(self, product_id):
        for p in self.products:
            if p['id'] == product_id:
                return p
        return None

    def add_product(self, product):
        # добавление нового товара (используется в админке)
        self.products.append(product)
        # также добавим в соответствующую категорию
        for cat in self.categories:
            if cat['name'] == product.get('category'):
                cat['products'].append(product)
                break
        self._save_to_file()

    def update_product(self, product_id, updated_data):
        for p in self.products:
            if p['id'] == product_id:
                p.update(updated_data)
                # обновим и в категории
                for cat in self.categories:
                    for idx, prod in enumerate(cat['products']):
                        if prod['id'] == product_id:
                            cat['products'][idx].update(updated_data)
                            break
                self._save_to_file()
                return True
        return False

    def delete_product(self, product_id):
        self.products = [p for p in self.products if p['id'] != product_id]
        for cat in self.categories:
            cat['products'] = [p for p in cat['products'] if p['id'] != product_id]
        self._save_to_file()

    def _save_to_file(self):
        data = {
            'storeName': 'Домовёнок',
            'categories': self.categories
        }
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            log_info("Данные каталога сохранены в JSON")
        except Exception as e:
            log_error(f"Ошибка сохранения JSON: {e}")