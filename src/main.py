import sys
import os
# Добавляем путь для импорта
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from catalog import Catalog
from cart import Cart
import order as order_module
from admin import Admin
from logger_config import setup_logger, log_info, log_error
from database import init_db

def display_catalog(catalog):
    print("\n=== Каталог товаров ===")
    for idx, p in enumerate(catalog.get_all_products(), 1):
        print(f"{idx}. {p['name']} - {p['price']} руб. (Категория: {p.get('category', '')})")
        print(f"   Описание: {p['description']}, Остаток: {p['stock']}")

def display_cart(cart, catalog):
    if not cart.get_items():
        print("Корзина пуста.")
        return
    print("\n=== Ваша корзина ===")
    total = 0
    for pid, qty in cart.get_items().items():
        prod = catalog.get_product_by_id(pid)
        if prod:
            subtotal = prod['price'] * qty
            print(f"{prod['name']} x {qty} = {subtotal} руб.")
            total += subtotal
    print(f"Итого: {total} руб.")

def main():
    setup_logger()
    init_db()
    log_info("Программа запущена")

    catalog = Catalog()
    cart = Cart()
    admin = Admin(catalog)

    while True:
        print("\n" + "="*50)
        print("ГЛАВНОЕ МЕНЮ")
        print("1. Просмотр каталога")
        print("2. Поиск по названию")
        print("3. Фильтр по категории")
        print("4. Фильтр по цене")
        print("5. Добавить товар в корзину")
        print("6. Просмотр корзины")
        print("7. Изменить количество товара в корзине")
        print("8. Удалить товар из корзины")
        print("9. Оформить заказ")
        print("10. История заказов (по email)")
        print("11. Админ-панель")
        print("0. Выход")
        choice = input("Выберите действие: ")

        if choice == '0':
            log_info("Выход из программы")
            break

        elif choice == '1':
            display_catalog(catalog)

        elif choice == '2':
            query = input("Введите название для поиска: ")
            results = catalog.search_by_name(query)
            if results:
                for p in results:
                    print(f"{p['name']} - {p['price']} руб.")
            else:
                print("Ничего не найдено.")

        elif choice == '3':
            cat_name = input("Введите категорию (Мебель, Текстиль, Посуда, Декор): ")
            results = catalog.filter_by_category(cat_name)
            if results:
                for p in results:
                    print(f"{p['name']} - {p['price']} руб.")
            else:
                print("Нет товаров в этой категории.")

        elif choice == '4':
            try:
                min_p = float(input("Минимальная цена: "))
                max_p = float(input("Максимальная цена: "))
                results = catalog.filter_by_price(min_p, max_p)
                for p in results:
                    print(f"{p['name']} - {p['price']} руб.")
            except ValueError:
                print("Введите числа.")

        elif choice == '5':
            display_catalog(catalog)
            prod_id = input("Введите ID товара для добавления (например pr_001): ")
            try:
                qty = int(input("Количество: "))
            except ValueError:
                qty = 1
            prod = catalog.get_product_by_id(prod_id)
            if prod and prod['stock'] >= qty:
                cart.add_item(prod_id, qty)
                print("Товар добавлен.")
            else:
                print("Недостаточно товара или неверный ID.")

        elif choice == '6':
            display_cart(cart, catalog)

        elif choice == '7':
            display_cart(cart, catalog)
            prod_id = input("Введите ID товара: ")
            try:
                new_qty = int(input("Новое количество: "))
            except ValueError:
                print("Введите число.")
                continue
            cart.change_quantity(prod_id, new_qty)

        elif choice == '8':
            display_cart(cart, catalog)
            prod_id = input("Введите ID товара для удаления: ")
            cart.remove_item(prod_id)

        elif choice == '9':
            if not cart.get_items():
                print("Корзина пуста. Сначала добавьте товары.")
                continue
            print("Оформление заказа")
            name = input("ФИО: ")
            address = input("Адрес доставки: ")
            phone = input("Телефон: ")
            email = input("Email: ")
            result = order_module.place_order(cart, catalog, name, address, phone, email)
            if result['success']:
                print(f"Заказ №{result['order_id']} оформлен! Сумма: {result['total']} руб.")
            else:
                print("Ошибка:", ", ".join(result['errors']))

        elif choice == '10':
            email = input("Введите ваш email: ")
            orders = order_module.get_order_history(email)
            if orders:
                for ord in orders:
                    print(f"№{ord[0]} - Статус: {ord[7]} - Сумма: {ord[6]} - Дата: {ord[8]}")
            else:
                print("Заказов не найдено.")

        elif choice == '11':
            admin_menu(admin, catalog)

        else:
            print("Неверный выбор.")

def admin_menu(admin, catalog):
    while True:
        print("\n--- Админ-панель ---")
        print("1. Просмотр всех заказов")
        print("2. Изменить статус заказа")
        print("3. Добавить товар")
        print("4. Редактировать товар")
        print("5. Удалить товар")
        print("0. Назад")
        ch = input("Выберите: ")
        if ch == '0':
            break
        elif ch == '1':
            orders = admin.view_all_orders()
            for o in orders:
                print(f"№{o[0]} | {o[1]} | {o[7]} | {o[6]} руб.")
        elif ch == '2':
            order_id = input("ID заказа: ")
            status = input("Новый статус (новый/в обработке/доставлен/отменён): ")
            ok, msg = admin.change_order_status(order_id, status)
            print(msg)
        elif ch == '3':
            cat = input("Категория (Мебель, Текстиль, Посуда, Декор): ")
            name = input("Название: ")
            price = float(input("Цена: "))
            stock = int(input("Остаток: "))
            desc = input("Описание: ")
            admin.add_product(cat, name, price, stock, desc)
            print("Товар добавлен.")
        elif ch == '4':
            prod_id = input("ID товара: ")
            name = input("Новое название (пусто - оставить): ")
            price = input("Новая цена (пусто - оставить): ")
            stock = input("Новый остаток (пусто - оставить): ")
            desc = input("Новое описание (пусто - оставить): ")
            updates = {}
            if name: updates['name'] = name
            if price: updates['price'] = float(price)
            if stock: updates['stock'] = int(stock)
            if desc: updates['description'] = desc
            if admin.edit_product(prod_id, **updates):
                print("Обновлено.")
            else:
                print("Товар не найден.")
        elif ch == '5':
            prod_id = input("ID товара для удаления: ")
            admin.delete_product(prod_id)
            print("Удалено.")

if __name__ == '__main__':
    main()