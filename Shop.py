import json
import os
from datetime import datetime
base_dir = os.path.dirname(os.path.abspath(__file__))
admin_path = os.path.join(base_dir, 'admin.json')
users_path = os.path.join(base_dir, 'users.json')
products_path = os.path.join(base_dir, 'products.json')
orders_path = os.path.join(base_dir, 'orders.json')
admin_info = {}
users = []
products = []
orders = []

class Product:

    def __init__(self, id, name, price, quantity):
        self.id = id
        self.name = name
        self.price = price
        self.quantity = quantity

    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'price': self.price, 'quantity': self.quantity}

class Admin:

    def login(self):
        username = input('Enter admin username: ').strip()
        password = input('Enter admin password: ')
        if username != '' and username == admin_info.get('username') and (password == admin_info.get('password')):
            print('Admin login successful')
            return True
        print('Wrong admin username or password')
        return False

    def show_products(self):
        if len(products) == 0:
            print('No products')
        else:
            show_table(False)

    def add_product(self):
        name = input('Enter product name: ').strip()
        if name == '':
            print("Name can't be empty")
            return
        price = to_number(input('Enter product price: '))
        if price is None:
            return
        if price <= 0:
            print('Price must be greater than 0')
            return
        quantity = to_number(input('Enter product quantity: '))
        if quantity is None:
            return
        if quantity < 0:
            print("Quantity can't be negative")
            return
        new_id = 1
        for p in products:
            if p['id'] >= new_id:
                new_id = p['id'] + 1
        products.append(Product(new_id, name, price, quantity).to_dict())
        if save_products():
            print('New product added with id ' + str(new_id))

    def delete_product(self):
        id = to_number(input('Enter product ID: '))
        if id is None:
            return
        p = find_product(id)
        if p is None:
            print("Product doesn't exist")
            return
        products.remove(p)
        if save_products():
            print('Product deleted')

    def update_product(self):
        id = to_number(input('Enter product ID: '))
        if id is None:
            return
        p = find_product(id)
        if p is None:
            print("Product doesn't exist")
            return
        while True:
            print('1. Update Name')
            print('2. Update Price')
            print('3. Update Quantity')
            print('0. Back')
            choice = input('Enter your choice: ').strip()
            if choice == '0':
                return
            elif choice == '1':
                name = input('Enter new name: ').strip()
                if name == '':
                    print("Name can't be empty")
                    continue
                p['name'] = name
            elif choice == '2':
                price = to_number(input('Enter new price: '))
                if price is None:
                    continue
                if price <= 0:
                    print('Price must be greater than 0')
                    continue
                p['price'] = price
            elif choice == '3':
                quantity = to_number(input('Enter new quantity: '))
                if quantity is None:
                    continue
                if quantity < 0:
                    print("Quantity can't be negative")
                    continue
                p['quantity'] = quantity
            else:
                print('Invalid choice')
                continue
            if save_products():
                print('Product updated')

    def show_users(self):
        print_header('Registered Users')
        if len(users) == 0:
            print('No users yet')
        i = 1
        for u in users:
            print(str(i) + '. ' + u['username'])
            i = i + 1

    def show_purchases(self):
        print_header('Purchase History')
        if len(orders) == 0:
            print('No purchases yet')
            return
        for o in orders:
            for item in o.get('products', []):
                print('Username: ' + o['username'])
                print('Product: ' + item['name'])
                print('Quantity: ' + str(item['quantity']))
                print('Total: ' + str(item['price'] * item['quantity']))
                print('------------------------')
        print('========================')

    def run(self):
        while True:
            print_header('Admin Panel')
            print('1. Show Products')
            print('2. Add Product')
            print('3. Delete Product')
            print('4. Update Product')
            print('5. Show Users')
            print('6. Show Purchases')
            print('0. Logout')
            print('========================')
            choice = input('Enter your choice: ').strip()
            if choice == '1':
                self.show_products()
            elif choice == '2':
                self.add_product()
            elif choice == '3':
                self.delete_product()
            elif choice == '4':
                self.update_product()
            elif choice == '5':
                self.show_users()
            elif choice == '6':
                self.show_purchases()
            elif choice == '0':
                return
            else:
                print('Invalid choice')

class User:

    def signup(self):
        username = input('Enter username: ').strip()
        if username == '':
            print("Username can't be empty")
            return
        for u in users:
            if u['username'] == username:
                print('Username already taken')
                return
        password = input('Enter password: ')
        if password == '':
            print("Password can't be empty")
            return
        users.append({'username': username, 'password': password})
        if save_users():
            print('Sign up done, now login')

    def login(self):
        username = input('Enter username: ').strip()
        password = input('Enter password: ')
        for u in users:
            if u['username'] == username and u['password'] == password:
                print('Hi ' + username)
                return username
        print('Wrong username or password')
        return None

class Shop:

    def __init__(self, username):
        self.username = username
        self.cart = []

    def find_in_cart(self, id):
        for item in self.cart:
            if item['id'] == id:
                return item
        return None

    def show_products(self):
        if len(products) == 0:
            print('No products in shop')
        else:
            show_table(True)

    def add_to_cart(self):
        id = to_number(input('Enter product ID: '))
        if id is None:
            return
        p = find_product(id)
        if p is None:
            print("Product doesn't exist")
            return
        qty = to_number(input('Enter quantity: '))
        if qty is None:
            return
        if qty <= 0:
            print('Quantity must be greater than 0')
            return
        item = self.find_in_cart(id)
        have = 0
        if item is not None:
            have = item['qty']
        if have + qty > p['quantity']:
            print('Not enough stock, only ' + str(p['quantity']) + ' available (you have ' + str(have) + ' in cart)')
            return
        if item is None:
            self.cart.append({'id': id, 'qty': qty})
        else:
            item['qty'] = have + qty
        print('Added ' + str(qty) + ' x ' + p['name'] + ' to cart')

    def show_cart(self):
        print_header('Shopping Cart')
        if len(self.cart) == 0:
            print('Cart is empty')
            print('========================')
            return
        print('Name'.ljust(11) + 'Qty'.ljust(7) + 'Total')
        print('------------------------')
        total = 0
        for item in self.cart:
            p = find_product(item['id'])
            if p is None:
                continue
            line_total = p['price'] * item['qty']
            total = total + line_total
            print(p['name'].ljust(11) + str(item['qty']).ljust(7) + str(line_total))
        print('------------------------')
        print('Total:'.ljust(18) + str(total))
        print('========================')

    def remove_from_cart(self):
        id = to_number(input('Enter product ID: '))
        if id is None:
            return
        item = self.find_in_cart(id)
        if item is None:
            print("This product isn't in your cart")
            return
        self.cart.remove(item)
        print('Removed from cart')

    def cart_total(self):
        total = 0
        for item in self.cart:
            p = find_product(item['id'])
            if p is None:
                print('Product ' + str(item['id']) + " doesn't exist anymore")
                return None
            if item['qty'] > p['quantity']:
                print('Not enough ' + p['name'] + ', only ' + str(p['quantity']) + ' left')
                return None
            total = total + p['price'] * item['qty']
        return total

    def checkout(self):
        if len(self.cart) == 0:
            print('Your cart is empty')
            return
        total = self.cart_total()
        if total is None:
            return
        print_header('Checkout')
        print('Total Price: ' + str(total))
        print()
        if input('Confirm purchase? (y/n): ').strip().lower() != 'y':
            print('Purchase canceled')
            return
        total = self.cart_total()
        if total is None:
            return
        bought = []
        for item in self.cart:
            p = find_product(item['id'])
            p['quantity'] = p['quantity'] - item['qty']
            bought.append({'product_id': p['id'], 'name': p['name'], 'quantity': item['qty'], 'price': p['price']})
        if not save_products():
            for item in self.cart:
                p = find_product(item['id'])
                p['quantity'] = p['quantity'] + item['qty']
            print('Purchase failed, nothing changed')
            return
        orders.append({'username': self.username, 'products': bought, 'total': total, 'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')})
        save_orders()
        self.cart = []
        print('Purchase completed!')

    def purchase_history(self):
        print_header('My Purchase History')
        found = False
        for o in orders:
            if o.get('username') != self.username:
                continue
            found = True
            print('Date: ' + o.get('date', '-'))
            for item in o.get('products', []):
                print('Product: ' + item['name'])
                print('Quantity: ' + str(item['quantity']))
                print('Total: ' + str(item['price'] * item['quantity']))
                print('------------------------')
        if not found:
            print('No purchases yet')
        print('========================')

    def run(self):
        while True:
            print_header('Shop Menu')
            print('1. Show Products')
            print('2. Add to Cart')
            print('3. Show Cart')
            print('4. Remove from Cart')
            print('5. Checkout')
            print('6. Purchase History')
            print('0. Logout')
            print('========================')
            choice = input('Enter your choice: ').strip()
            if choice == '1':
                self.show_products()
            elif choice == '2':
                self.add_to_cart()
            elif choice == '3':
                self.show_cart()
            elif choice == '4':
                self.remove_from_cart()
            elif choice == '5':
                self.checkout()
            elif choice == '6':
                self.purchase_history()
            elif choice == '0':
                return
            else:
                print('Invalid choice')

def read_file(path, default):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        save_file(path, default)
        return default
    except json.JSONDecodeError:
        print(os.path.basename(path) + ' is corrupted, starting with empty data')
        return default

def save_file(path, data):
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return True
    except OSError as e:
        print('Could not save ' + os.path.basename(path) + ': ' + str(e))
        return False

def load_all():
    global adminInfo, users, products, orders
    admin_info = read_file(admin_path, {'username': 'admin', 'password': '1234'})
    users = read_file(users_path, [])
    products = read_file(products_path, [{'id': 1, 'name': 'Headphone', 'price': 3200000, 'quantity': 12}, {'id': 2, 'name': 'Monitor', 'price': 14500000, 'quantity': 6}, {'id': 3, 'name': 'Webcam', 'price': 2800000, 'quantity': 15}, {'id': 4, 'name': 'USB Flash', 'price': 450000, 'quantity': 40}, {'id': 5, 'name': 'Powerbank', 'price': 1900000, 'quantity': 20}])
    orders = read_file(orders_path, [])

def save_products():
    return save_file(products_path, products)

def save_users():
    return save_file(users_path, users)

def save_orders():
    return save_file(orders_path, orders)

def to_number(text):
    try:
        return int(text.strip())
    except ValueError:
        print('Invalid number, try again')
        return None

def find_product(id):
    for p in products:
        if p['id'] == id:
            return p
    return None

def print_header(text):
    print('========================')
    print(text.center(24))
    print('========================')

def show_table(markEmpty):
    print('ID'.ljust(6) + 'Name'.ljust(12) + 'Price'.ljust(13) + 'Quantity')
    print('---------------------------------------')
    for p in products:
        qty = str(p['quantity'])
        if markEmpty and p['quantity'] == 0:
            qty = 'Out of Stock'
        print(str(p['id']).ljust(6) + p['name'].ljust(12) + str(p['price']).ljust(13) + qty)

def user_area():
    user = User()
    while True:
        print_header('User Menu')
        print('1. Login')
        print('2. Sign Up')
        print('0. Back')
        print('========================')
        choice = input('Enter your choice: ').strip()
        if choice == '1':
            name = user.login()
            if name:
                Shop(name).run()
        elif choice == '2':
            user.signup()
        elif choice == '0':
            return
        else:
            print('Invalid choice')

def main():
    load_all()
    while True:
        print_header('Online Shop')
        print('1. Admin')
        print('2. User')
        print('0. Exit')
        print('========================')
        choice = input('Enter your choice: ').strip()
        if choice == '1':
            admin = Admin()
            if admin.login():
                admin.run()
        elif choice == '2':
            user_area()
        elif choice == '0':
            print('Bye')
            return
        else:
            print('Invalid choice')
if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print('\nBye')
