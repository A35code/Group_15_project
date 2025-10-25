import csv, re, os, tempfile
import uuid


class NegativeQuantityError(Exception):
    pass

class InvalidSKUError(Exception):
    pass

SKU_REGEX = re.compile(r'^[A-Z]{3,7}-[0-9]{5}$')

class Product:
    def __init__(self, product_id, name, price, sku, stock, reorder_level=0):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.sku = str(sku)
        self.stock = int(stock)
        self.reorder_level = int(reorder_level)

    def __repr__(self):
        return f"Product({self.product_id}, {self.name}, {self.price}, {self.sku}, {self.stock}, {self.reorder_level})"

class Supplier:
    def __init__(self, supplier_id, name, ):
        self.supplier_id = supplier_id
        self.name = name

    def __repr__(self):
        return f"Supplier({self.supplier_id}, {self.name})"

class InventorySystem:
    def __init__(self):
        self.products = {}
        self.suppliers = {}

    def validate_sku(self, sku: str):
        if not SKU_REGEX.match(sku):
            raise InvalidSKUError(f"SKU '{sku}' does not match pattern. Use format 'ABC-12345'.")

    def add_product(self, name, sku, supplier, reorder_level, stock=0):
        self.validate_sku(sku)
        pid = str(uuid.uuid4())
        self.products[pid] = Product(pid, name, sku, supplier, int(stock), int(reorder_level))
        return pid

    def add_supplier(self, name):
        sid = str(uuid.uuid4())
        self.suppliers[sid] = Supplier(sid, name)
        return sid

    def delete_product(self, pid: str):
        self.products.pop(pid, None)
        self.inventory.pop(pid, None)


    def adjust_stock(self, product_id, delta):
        if product_id not in self.products:
            raise KeyError(f"Product ID '{product_id}' not found.")
        new_quantity = self.products[product_id].quantity + delta
        if new_quantity < 0:
            raise NegativeQuantityError("Stock cannot go negative.")
        self.products[product_id].quantity = new_quantity

    def low_stock(self, threshold):
        return [p for p in self.products.values() if p.quantity <= threshold]

    def export_csv(self, filepath="inventory.csv"):
        tmp_fd, tmp_path = tempfile.mkstemp()
        with os.fdopen(tmp_fd, 'w', newline='') as csvfile:
            fieldnames = ['product_id', 'name', 'price', 'quantity']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for product in self.products.values():
                writer.writerow({
                    'product_id': product.product_id,
                    'name': product.name,
                    'price': product.price,
                    'sku': product.sku,
                    'stock': product.stock,
                    'reorder_level': product.reorder_level
                })
        os.replace(tmp_path, filepath)

    def import_csv(self, filepath="inventory.csv"):
        if not os.path.exists(filepath):
            return
        with open(filepath, newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                product = Product(
                    id=row['product_id'],
                    name=row['name'],
                    price=float(row['price']),
                    quantity=int(row['quantity'])
                )
                self.products[product.product_id] = product
    