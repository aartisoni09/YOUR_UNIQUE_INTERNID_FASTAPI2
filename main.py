from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

# ---------------- PRODUCTS ----------------

products = {
    1: {"name": "Wireless Mouse", "price": 499, "stock": True},
    2: {"name": "Notebook", "price": 99, "stock": True},
    3: {"name": "USB Hub", "price": 299, "stock": False},
    4: {"name": "Pen Set", "price": 49, "stock": True}
}

# ---------------- STORAGE ----------------

cart = {}
orders = []
order_id_counter = 1

# ---------------- MODELS ----------------

class OrderRequest(BaseModel):
    customer_name: str
    delivery_address: str


# ---------------- ADD TO CART ----------------

@app.post("/cart/add")
def add_to_cart(product_id: int, quantity: int = 1):

    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")

    product = products[product_id]

    if not product["stock"]:
        raise HTTPException(status_code=400, detail=f"{product['name']} is out of stock")

    if product_id in cart:

        cart[product_id]["quantity"] += quantity
        cart[product_id]["subtotal"] = cart[product_id]["quantity"] * product["price"]

        return {
            "message": "Cart updated",
            "cart_item": cart[product_id]
        }

    subtotal = quantity * product["price"]

    cart[product_id] = {
        "product_id": product_id,
        "product_name": product["name"],
        "quantity": quantity,
        "unit_price": product["price"],
        "subtotal": subtotal
    }

    return {
        "message": "Added to cart",
        "cart_item": cart[product_id]
    }


# ---------------- VIEW CART ----------------

@app.get("/cart")
def view_cart():

    if not cart:
        return {"message": "Cart is empty"}

    items = list(cart.values())

    grand_total = sum(item["subtotal"] for item in items)

    return {
        "items": items,
        "item_count": len(items),
        "grand_total": grand_total
    }


# ---------------- REMOVE ITEM ----------------

@app.delete("/cart/{product_id}")
def remove_item(product_id: int):

    if product_id not in cart:
        raise HTTPException(status_code=404, detail="Item not in cart")

    removed = cart.pop(product_id)

    return {
        "message": f"{removed['product_name']} removed"
    }


# ---------------- CHECKOUT ----------------

@app.post("/cart/checkout")
def checkout(order: OrderRequest):

    global order_id_counter

    if not cart:
        raise HTTPException(status_code=400, detail="CART_EMPTY")

    placed_orders = []

    for item in cart.values():

        new_order = {
            "order_id": order_id_counter,
            "customer_name": order.customer_name,
            "delivery_address": order.delivery_address,
            "product": item["product_name"],
            "quantity": item["quantity"],
            "subtotal": item["subtotal"]
        }

        orders.append(new_order)
        placed_orders.append(new_order)

        order_id_counter += 1

    cart.clear()

    return {
        "orders_placed": placed_orders,
        "grand_total": sum(o["subtotal"] for o in placed_orders)
    }


# ---------------- VIEW ORDERS ----------------

@app.get("/orders")
def get_orders():

    return {
        "orders": orders,
        "total_orders": len(orders)
    }
