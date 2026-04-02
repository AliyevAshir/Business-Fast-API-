from fastapi import FastAPI, HTTPException, Form, Depends, Security
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import APIKeyHeader
import psycopg2
from psycopg2.extras import RealDictCursor
from pydantic import BaseModel
from typing import Optional
from bcrypt import hashpw, gensalt, checkpw
app = FastAPI()

# ================= SECURITY =================
API_KEY = "your_token_here"  # Hardcoded token
api_key_header = APIKeyHeader(name="Authorization")

def get_current_admin(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Token is incorrect")
    return {"username": "admin", "is_admin": True}

# ================= CORS =================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ================= DB =================
conn = psycopg2.connect(
    host="localhost",
    database="database_name",
    user="username",
    password="password",
    cursor_factory=RealDictCursor
)
cursor = conn.cursor()

# ================= MODELS =================
class UserModel(BaseModel):
    username: str
    email: str
    password: str
    is_admin: Optional[bool] = False

class CustomerModel(BaseModel):
    name: str
    country: str
    status: str

class CategoryModel(BaseModel):
    name: str

class ProductModel(BaseModel):
    name: str
    category_id: int
    price: Optional[float] = None

class TodoModel(BaseModel):
    task: str
    status: str

class OrderModel(BaseModel):
    customer_id: int
    product_id: int
    quantity: int

class MessageModel(BaseModel):
    sender: str
    content: str

class SalesModel(BaseModel):
    product_id: int
    quantity: int
    total_price: float

class ReviewModel(BaseModel):
    product_id: int
    rating: int
    comment: Optional[str] = None

# ================= USERS =================
@app.get("/api/users/")
def get_users(admin=Depends(get_current_admin)):
    cursor.execute("SELECT * FROM users")
    return cursor.fetchall()

# encryption
@app.post("/api/users/")
def create_user(user: UserModel, admin=Depends(get_current_admin)):
    hashed_password = hashpw(user.password.encode('utf-8'), gensalt())
    cursor.execute(
        "INSERT INTO users (username, email, password, is_admin) VALUES (%s, %s, %s, %s) RETURNING *",
        (user.username, user.email, hashed_password.decode('utf-8'), user.is_admin)
    )
    conn.commit()
    return cursor.fetchone()

@app.delete("/api/users/{user_id}")
def delete_user(user_id: int, admin=Depends(get_current_admin)):
    cursor.execute("DELETE FROM users WHERE id=%s RETURNING *", (user_id,))
    deleted = cursor.fetchone()
    conn.commit()
    if not deleted:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted", "data": deleted}


@app.put("/api/users/{user_id}")
def update_user(user_id: int, user: UserModel, admin=Depends(get_current_admin)):
    hashed_password = hashpw(user.password.encode('utf-8'), gensalt())
    cursor.execute(
        "UPDATE users SET username=%s, email=%s, password=%s, is_admin=%s WHERE id=%s RETURNING *",
        (user.username, user.email, hashed_password.decode('utf-8'), user.is_admin, user_id)
    )
    updated = cursor.fetchone()
    conn.commit()
    if not updated:
        raise HTTPException(status_code=404, detail="User not found")
    return updated

# ================= CUSTOMERS =================
@app.get("/api/customers/")
def get_customers(admin=Depends(get_current_admin)):
    cursor.execute("SELECT * FROM customer")
    return cursor.fetchall()

@app.post("/api/customers/")
def create_customer(customer: CustomerModel, admin=Depends(get_current_admin)):
    cursor.execute(
        "INSERT INTO customer (name, country, status) VALUES (%s, %s, %s) RETURNING *",
        (customer.name, customer.country, customer.status)
    )
    conn.commit()
    return cursor.fetchone()

@app.delete("/api/customers/{customer_id}")
def delete_customer(customer_id: int, admin=Depends(get_current_admin)):
    cursor.execute("DELETE FROM customer WHERE id=%s RETURNING *", (customer_id,))
    deleted = cursor.fetchone()
    conn.commit()
    if not deleted:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"message": "Customer deleted"}

@app.put("/api/customers/{customer_id}")
def update_customer(customer_id: int, customer: CustomerModel, admin=Depends(get_current_admin
)):
    cursor.execute(
        "UPDATE customer SET name=%s, country=%s, status=%s WHERE id=%s RETURNING *",
        (customer.name, customer.country, customer.status, customer_id)
    )
    updated = cursor.fetchone()
    conn.commit()
    if not updated:
        raise HTTPException(status_code=404, detail="Customer not found")
    return updated

# ================= CATEGORIES =================
@app.get("/api/categories/")
def get_categories(admin=Depends(get_current_admin)):
    cursor.execute("SELECT * FROM category")
    return cursor.fetchall()

@app.get("/api/categories/{category_id}")
def get_category(category_id: int, admin=Depends(get_current_admin)):
    cursor.execute("SELECT * FROM category WHERE id=%s", (category_id,))
    category = cursor.fetchone()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

@app.delete("/api/categories/{category_id}")
def delete_category(category_id: int, admin=Depends(get_current_admin)):
    cursor.execute("DELETE FROM category WHERE id=%s RETURNING *", (category_id,))
    deleted = cursor.fetchone()
    conn.commit()
    if not deleted:
        raise HTTPException(status_code=404, detail="Category not found")
    return {"message": "Category deleted"}

@app.post("/api/categories/")
def create_category(category: CategoryModel, admin=Depends(get_current_admin)):
    cursor.execute(
        "INSERT INTO category (name) VALUES (%s) RETURNING *",
        (category.name,)
    )
    conn.commit()
    return cursor.fetchone()

# ================= PRODUCTS =================
@app.get("/api/products/")
def get_products(admin=Depends(get_current_admin)):
    cursor.execute("SELECT * FROM product")
    return cursor.fetchall()

@app.post("/api/products/")
def create_product(product: ProductModel, admin=Depends(get_current_admin)):
    cursor.execute(
        "INSERT INTO product (name, category_id, price) VALUES (%s, %s, %s) RETURNING *",
        (product.name, product.category_id, product.price)
    )
    conn.commit()
    return cursor.fetchone()

@app.delete("/api/products/{product_id}")
def delete_product(product_id: int, admin=Depends(get_current_admin)):
    cursor.execute("DELETE FROM product WHERE id=%s RETURNING *", (product_id,))
    deleted = cursor.fetchone()
    conn.commit()
    if not deleted:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted"}


@app.put("/api/products/{product_id}")
def update_product(product_id: int, product: ProductModel, admin=Depends(get_current_admin)):
    cursor.execute(
        "UPDATE product SET name=%s, category_id=%s, price=%s WHERE id=%s RETURNING *",
        (product.name, product.category_id, product.price, product_id)
    )
    updated = cursor.fetchone()
    conn.commit()
    if not updated:
        raise HTTPException(status_code=404, detail="Product not found")
    return updated


@app.get("/api/products/category/{category_id}")
def get_products_by_category(category_id: int, admin=Depends(get_current_admin)):
    cursor.execute("SELECT * FROM product WHERE category_id=%s", (category_id,))
    return cursor.fetchall()

@app.get("/api/products/search/")
def search_products(q: str, admin=Depends(get_current_admin)):
    cursor.execute("SELECT * FROM product WHERE name ILIKE %s", (f"%{q}%",))
    return cursor.fetchall()

@app.head("/api/products/")
def check_products(admin=Depends(get_current_admin)):
    cursor.execute("SELECT COUNT(*) FROM product")
    count = cursor.fetchone()['count']
    if count == 0:
        raise HTTPException(status_code=204, detail="No products found")
    return {"X-Total-Count": count}

@app.options("/api/products/")
def options_products():
    return {"Allow": "GET, POST, PUT, DELETE, OPTIONS, HEAD"}
# ================= TODOS =================
@app.get("/api/todos/")
def get_todos(admin=Depends(get_current_admin)):
    cursor.execute("SELECT * FROM todo")
    return cursor.fetchall()

@app.post("/api/todos/")
def create_todo(todo: TodoModel, admin=Depends(get_current_admin)):
    cursor.execute(
        "INSERT INTO todo (task, status) VALUES (%s, %s) RETURNING *",
        (todo.task, todo.status)
    )
    conn.commit()
    return cursor.fetchone()

@app.delete("/api/todos/{todo_id}")
def delete_todo(todo_id: int, admin=Depends(get_current_admin)):
    cursor.execute("DELETE FROM todo WHERE id=%s RETURNING *", (todo_id,))
    deleted = cursor.fetchone()
    conn.commit()
    if not deleted:
        raise HTTPException(status_code=404, detail="Todo not found")
    return {"message": "Todo deleted"}


@app.put("/api/todos/{todo_id}")
def update_todo(todo_id: int, todo: TodoModel, admin=Depends(get_current_admin)):
    cursor.execute(
        "UPDATE todo SET task=%s, status=%s WHERE id=%s RETURNING *",
        (todo.task, todo.status, todo_id)
    )
    updated = cursor.fetchone()
    conn.commit()
    if not updated:
        raise HTTPException(status_code=404, detail="Todo not found")
    return updated

# ================= ORDERS =================
@app.get("/api/orders/")
def get_orders(admin=Depends(get_current_admin)):
    cursor.execute("SELECT * FROM orders")
    return cursor.fetchall()

@app.post("/api/orders/")
def create_order(order: OrderModel, admin=Depends(get_current_admin)):
    cursor.execute(
        "INSERT INTO orders (customer_id, product_id, quantity) VALUES (%s, %s, %s) RETURNING *",
        (order.customer_id, order.product_id, order.quantity)
    )
    conn.commit()
    return cursor.fetchone()

@app.delete("/api/orders/{order_id}")
def delete_order(order_id: int, admin=Depends(get_current_admin)):
    cursor.execute("DELETE FROM orders WHERE id=%s RETURNING *", (order_id,))
    deleted = cursor.fetchone()
    conn.commit()
    if not deleted:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"message": "Order deleted"}

# ================= MESSAGES =================
@app.get("/api/messages/")
def get_messages(admin=Depends(get_current_admin)):
    cursor.execute("SELECT * FROM messages")
    return cursor.fetchall()

@app.post("/api/messages/")
def create_message(message: MessageModel, admin=Depends(get_current_admin)):
    cursor.execute(
        "INSERT INTO messages (sender, content) VALUES (%s, %s) RETURNING *",
        (message.sender, message.content)
    )
    conn.commit()
    return cursor.fetchone()

@app.delete("/api/messages/{message_id}")
def delete_message(message_id: int, admin=Depends(get_current_admin)):
    cursor.execute("DELETE FROM messages WHERE id=%s RETURNING *", (message_id,))
    deleted = cursor.fetchone()
    conn.commit()
    if not deleted:
        raise HTTPException(status_code=404, detail="Message not found")
    return {"message": "Message deleted"}

# ================= SALES =================
@app.get("/api/sales/")
def get_sales(admin=Depends(get_current_admin)):
    cursor.execute("SELECT * FROM sales")
    return cursor.fetchall()

@app.post("/api/sales/")
def create_sale(sale: SalesModel, admin=Depends(get_current_admin)):
    cursor.execute(
        "INSERT INTO sales (product_id, quantity, total_price) VALUES (%s, %s, %s) RETURNING *",
        (sale.product_id, sale.quantity, sale.total_price)
    )
    conn.commit()
    return cursor.fetchone()

@app.delete("/api/sales/{sale_id}")
def delete_sale(sale_id: int, admin=Depends(get_current_admin)):
    cursor.execute("DELETE FROM sales WHERE id=%s RETURNING *", (sale_id,))
    deleted = cursor.fetchone()
    conn.commit()
    if not deleted:
        raise HTTPException(status_code=404, detail="Sale not found")
    return {"message": "Sale deleted"}


@app.put("/api/sales/{sale_id}")
def update_sale(sale_id: int, sale: SalesModel, admin=Depends(get_current_admin)):
    cursor.execute(
        "UPDATE sales SET product_id=%s, quantity=%s, total_price=%s WHERE id=%s RETURNING *",
        (sale.product_id, sale.quantity, sale.total_price, sale_id)
    )
    updated = cursor.fetchone()
    conn.commit()
    if not updated:
        raise HTTPException(status_code=404, detail="Sale not found")
    return updated

# ================= REVIEWS =================
@app.get("/api/reviews/")
def get_reviews(admin=Depends(get_current_admin)):
    cursor.execute("SELECT * FROM reviews")
    return cursor.fetchall()

@app.post("/api/reviews/")
def create_review(review: ReviewModel, admin=Depends(get_current_admin)):
    cursor.execute(
        "INSERT INTO reviews (product_id, rating, comment) VALUES (%s, %s, %s) RETURNING *",
        (review.product_id, review.rating, review.comment)
    )
    conn.commit()
    return cursor.fetchone()

@app.delete("/api/reviews/{review_id}")
def delete_review(review_id: int, admin=Depends(get_current_admin)):
    cursor.execute("DELETE FROM reviews WHERE id=%s RETURNING *", (review_id,))
    deleted = cursor.fetchone()
    conn.commit()
    if not deleted:
        raise HTTPException(status_code=404, detail="Review not found")
    return {"message": "Review deleted"}