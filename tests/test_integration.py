import unittest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from catalog import Catalog
from cart import Cart
import order as order_module
from admin import Admin
import database

class IntegrationTest(unittest.TestCase):
    def setUp(self):
        self.test_data = {
            "categories": [
                {"id": "cat_test", "name": "Тест", "products": [
                    {"id": "t1", "name": "Тестовый товар", "price": 100, "stock": 10, "description": "desc"}
                ]}
            ]
        }
        self.catalog = Catalog()
        self.catalog.products = self.test_data['categories'][0]['products']
        self.catalog.categories = self.test_data['categories']
        self.cart = Cart()
        self.admin = Admin(self.catalog)
        database.init_db()

    def test_catalog_to_cart(self):
        product = self.catalog.get_product_by_id('t1')
        self.assertIsNotNone(product)
        self.cart.add_item('t1', 2)
        self.assertIn('t1', self.cart.get_items())
        self.assertEqual(self.cart.get_items()['t1'], 2)

    def test_cart_to_order(self):
        self.cart.add_item('t1', 1)
        result = order_module.place_order(self.cart, self.catalog, "Иван", "ул. Ленина", "+79991234567", "test@test.ru")
        self.assertTrue(result['success'])
        self.assertEqual(result['total'], 100)
        orders = database.get_all_orders()
        self.assertTrue(any(o[1] == "Иван" for o in orders))

    def test_admin_updates_catalog(self):
        self.admin.add_product("Тест", "Новый товар", 200, 5, "описание")
        new_prod = None
        for p in self.catalog.get_all_products():
            if p['name'] == "Новый товар":
                new_prod = p
                break
        self.assertIsNotNone(new_prod)

if __name__ == '__main__':
    unittest.main()