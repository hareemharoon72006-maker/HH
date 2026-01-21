from collections import deque
import time

# ----------------------------
# DATA STRUCTURES
# ----------------------------
users = []                # array of User
restaurants = []          # array of Restaurant
orders_queue = deque()    # queue for pending orders
cancelled_orders_stack = []  # stack for cancelled orders

# ----------------------------
# CLASSES
# ----------------------------
class User:
    def __init__(self, user_id, name, email, password):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.password = password
        self.order_history = []  # array
        self.cart = []           # array for (restaurant, item, quantity)

class FoodItem:
    def __init__(self, item_id, name, price, description):
        self.item_id = item_id
        self.name = name
        self.price = price
        self.description = description
        self.total_ordered = 0   # track popularity

class Restaurant:
    def __init__(self, rest_id, name, rating=0.0):
        self.rest_id = rest_id
        self.name = name
        self.rating = rating
        self.menu = []  # array of FoodItem
        self.orders = deque()  # queue for orders
        self.total_sales = 0.0

class Order:
    def __init__(self, order_id, user, restaurant, items):
        self.order_id = order_id
        self.user = user
        self.restaurant = restaurant
        self.items = items  # list of (FoodItem, quantity)
        self.total_price = sum(item.price*qty for item, qty in items)
        self.status = "Pending"

# ----------------------------
# USER FUNCTIONS
# ----------------------------
def signup():
    user = User(len(users)+1, input("Enter Name: "), input("Enter Email: "), input("Enter Password: "))
    users.append(user)
    print(f"Account created! Your User ID: {user.user_id}")

def login():
    email = input("Email: ")
    password = input("Password: ")
    for u in users:
        if u.email == email and u.password == password:
            print(f"Welcome {u.name}!")
            return u
    print("Invalid credentials!")
    return None

def browse_restaurants():
    if not restaurants:
        print("No restaurants available!")
        return None
    print("\nRestaurants:")
    for r in restaurants:
        print(f"{r.rest_id}. {r.name} | Rating: {r.rating:.1f}")
    try:
        r_id = int(input("Select restaurant ID to view menu: "))
    except:
        print("Invalid input!")
        return None
    for r in restaurants:
        if r.rest_id == r_id:
            print(f"\nMenu for {r.name}:")
            for item in r.menu:
                print(f"{item.item_id}. {item.name} - ${item.price} | {item.description}")
            return r
    print("Invalid selection!")
    return None

def add_to_cart(user):
    restaurant = browse_restaurants()
    if not restaurant: return
    item_ids = input("Enter item IDs to add to cart (comma separated): ")
    try:
        item_ids = [int(i.strip()) for i in item_ids.split(",")]
    except:
        print("Invalid input!")
        return
    for i in item_ids:
        for item in restaurant.menu:
            if item.item_id == i:
                try:
                    qty = int(input(f"Enter quantity for {item.name}: "))
                except:
                    qty = 1
                user.cart.append((restaurant, item, qty))
                print(f"Added {qty} x {item.name} from {restaurant.name} to cart.")
    if user.cart:
        total = sum(item.price*qty for r, item, qty in user.cart)
        print(f"Cart total: ${total:.2f}")

def view_cart(user):
    if not user.cart:
        print("Your cart is empty!")
        return
    print("\n--- Your Cart ---")
    for idx, (r, item, qty) in enumerate(user.cart, 1):
        print(f"{idx}. {item.name} from {r.name} | Qty: {qty} | Price: ${item.price*qty:.2f}")
    total = sum(item.price*qty for r, item, qty in user.cart)
    print(f"Total Price: ${total:.2f}")

def place_order(user):
    if not user.cart:
        print("Your cart is empty!")
        return
    view_cart(user)
    confirm = input("Confirm order? (y/n): ").lower()
    if confirm != "y":
        print("Order cancelled.")
        return

    orders_by_restaurant = {}
    for r, item, qty in user.cart:
        if r not in orders_by_restaurant:
            orders_by_restaurant[r] = []
        orders_by_restaurant[r].append((item, qty))

    for r, items in orders_by_restaurant.items():
        order_id = len(orders_queue)+1
        order = Order(order_id, user, r, items)
        orders_queue.append(order)
        r.orders.append(order)
        user.order_history.append(order)
        r.total_sales += order.total_price
        for item, qty in items:
            item.total_ordered += qty
        print(f"Order {order_id} placed at {r.name}! Total: ${order.total_price:.2f}")
    user.cart.clear()

def cancel_order(user):
    if not user.order_history:
        print("No orders to cancel!")
        return
    print("Your Orders:")
    for o in user.order_history:
        print(f"{o.order_id}. {o.restaurant.name} - {o.status}")
    try:
        o_id = int(input("Enter Order ID to cancel: "))
    except:
        print("Invalid input!")
        return
    for o in user.order_history:
        if o.order_id == o_id and o.status == "Pending":
            o.status = "Cancelled"
            cancelled_orders_stack.append(o)
            if o in orders_queue: orders_queue.remove(o)
            print(f"Order {o_id} cancelled.")
            return
    print("Cannot cancel!")

def track_orders(user):
    if not user.order_history:
        print("No orders yet!")
        return
    print("Your Orders:")
    for o in user.order_history:
        items = ', '.join([f"{i.name} x{qty}" for i, qty in o.items])
        print(f"{o.order_id}. {o.restaurant.name} | Items: {items} | Status: {o.status} | Total: ${o.total_price:.2f}")

def search():
    key = input("Enter restaurant name to search: ").lower()
    found = False
    for r in restaurants:
        if key in r.name.lower():
            print(f"Restaurant found: {r.name} | Rating: {r.rating:.1f}")
            found = True
    if not found: print("No matching restaurant found.")

# ----------------------------
# ADMIN FUNCTIONS
# ----------------------------
def add_restaurant():
    r = Restaurant(len(restaurants)+1, input("Restaurant Name: "), float(input("Rating 0-5: ")))
    restaurants.append(r)
    print(f"Restaurant '{r.name}' added!")
    return r

def add_menu_item(r):
    item = FoodItem(len(r.menu)+1, input("Item Name: "), float(input("Price: ")), input("Description: "))
    r.menu.append(item)
    print(f"Item '{item.name}' added to {r.name}")

def update_order_status():
    if not orders_queue:
        print("No orders in queue!")
        return
    o = orders_queue[0]
    print(f"Order {o.order_id} from {o.restaurant.name}: {o.status}")
    o.status = input("New status (Preparing / Out / Delivered): ")
    if o.status == "Delivered":
        orders_queue.popleft()
    print("Order status updated!")

def admin_reports():
    print("\n--- Admin Reports ---")
    for r in restaurants:
        print(f"{r.name} | Total Sales: ${r.total_sales:.2f}")
        popular = sorted(r.menu, key=lambda x: x.total_ordered, reverse=True)
        if popular and popular[0].total_ordered > 0:
            print(f"Most ordered item: {popular[0].name} ({popular[0].total_ordered} orders)")

# ----------------------------
# SIMULATE DELIVERY (for demo)
# ----------------------------
def auto_deliver_orders():
    for o in list(orders_queue):
        if o.status == "Pending":
            o.status = "Out for Delivery"
        elif o.status == "Out for Delivery":
            o.status = "Delivered"
            if o in orders_queue: orders_queue.remove(o)

# ----------------------------
# MAIN PROGRAM
# ----------------------------
def main():
    # Example restaurants
    r1 = Restaurant(1, "Pizza Palace", 4.5)
    r1.menu.append(FoodItem(1, "Margherita Pizza", 5.99, "Classic cheese pizza"))
    r1.menu.append(FoodItem(2, "Pepperoni Pizza", 6.99, "Pepperoni & cheese"))
    r1.menu.append(FoodItem(3, "BBQ Chicken Pizza", 7.99, "Chicken with BBQ sauce"))
    restaurants.append(r1)

    r2 = Restaurant(2, "Burger Hub", 4.2)
    r2.menu.append(FoodItem(1, "Cheese Burger", 4.99, "Beef patty with cheese"))
    r2.menu.append(FoodItem(2, "Veggie Burger", 4.49, "Veggie patty with sauce"))
    r2.menu.append(FoodItem(3, "Double Burger", 5.99, "Double beef patty with cheese"))
    restaurants.append(r2)

    r3 = Restaurant(3, "Sushi World", 4.7)
    r3.menu.append(FoodItem(1, "California Roll", 7.99, "Crab, avocado & cucumber"))
    r3.menu.append(FoodItem(2, "Salmon Nigiri", 8.99, "Fresh salmon over rice"))
    r3.menu.append(FoodItem(3, "Tuna Sashimi", 9.49, "Fresh tuna slices"))
    restaurants.append(r3)

    r4 = Restaurant(4, "Taco Town", 4.3)
    r4.menu.append(FoodItem(1, "Beef Taco", 3.99, "Spicy beef with lettuce & cheese"))
    r4.menu.append(FoodItem(2, "Chicken Taco", 3.79, "Grilled chicken with salsa"))
    r4.menu.append(FoodItem(3, "Veggie Taco", 3.49, "Vegetables with cheese"))
    restaurants.append(r4)

    while True:
        auto_deliver_orders()  # simulate order delivery automatically for demo

        print("\n--- Online Food Delivery ---")
        print("1. Sign Up  2. Login  3. Admin  4. Exit")
        choice = input("Choice: ")

        if choice == "1": signup()
        elif choice == "2":
            u = login()
            if u:
                while True:
                    print("\n--- User Menu ---")
                    print("1. Browse & Add to Cart  2. View Cart  3. Place Order  4. Cancel Order  5. Track Orders  6. Search Restaurants  7. Logout")
                    ch = input("Choice: ")
                    if ch=="1": add_to_cart(u)
                    elif ch=="2": view_cart(u)
                    elif ch=="3": place_order(u)
                    elif ch=="4": cancel_order(u)
                    elif ch=="5": track_orders(u)
                    elif ch=="6": search()
                    elif ch=="7": break
                    else: print("Invalid choice!")
        elif choice == "3":
            while True:
                print("\n--- Admin Menu ---")
                print("1. Add Restaurant  2. Add Menu Item  3. Update Order Status  4. Reports  5. Back")
                c = input("Choice: ")
                if c=="1": add_restaurant()
                elif c=="2":
                    if not restaurants: print("No restaurants to add items."); continue
                    for r in restaurants: print(f"{r.rest_id}. {r.name}")
                    try: rid=int(input("Select restaurant ID: "))
                    except: print("Invalid input!"); continue
                    for r in restaurants:
                        if r.rest_id==rid: add_menu_item(r)
                elif c=="3": update_order_status()
                elif c=="4": admin_reports()
                elif c=="5": break
                else: print("Invalid choice!")
        elif choice == "4": break
        else: print("Invalid choice!")

if __name__=="__main__":
    main()