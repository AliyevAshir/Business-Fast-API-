# FastAPI CRUD API

This project is a comprehensive RESTful API built with **FastAPI** for managing users, customers, categories, products, todos, orders, messages, sales, and reviews. It features **API key-based admin authentication** and secure password hashing for enhanced security.

## 🚀 Features

* **User Management:** Secure password hashing using Bcrypt.
* **Comprehensive CRUD:** Full Create, Read, Update, and Delete operations for 9 different modules.
* **Security:** API key-based authentication for administrative access.
* **CORS Support:** Configured for cross-origin requests.
* **Database Integration:** Seamless PostgreSQL integration.
* **Automatic Documentation:** Interactive API documentation via Swagger UI and ReDoc.

## 🛠 Technologies Used

* **Python 3.10+**
* **FastAPI** (Web Framework)
* **PostgreSQL** (Database)
* **psycopg2-binary** (Database Driver)
* **Pydantic** (Data Validation)
* **Bcrypt** (Password Hashing)

## 📦 Setup Instructions

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd <repository_folder>
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    # For Linux/macOS:
    python3 -m venv venv
    source venv/bin/activate

    # For Windows:
    python -m venv venv
    venv\Scripts\activate
    ```

3.  **Install dependencies:**
    ```bash
    pip install fastapi uvicorn psycopg2-binary pydantic bcrypt
    ```

4.  **Configure PostgreSQL:**
    Update the database connection settings in `main.py` with your local credentials:
    ```python
    conn = psycopg2.connect(
        host="localhost",
        database="your_db_name",
        user="your_username",
        password="your_password",
        cursor_factory=RealDictCursor
    )
    ```

5.  **Run the FastAPI server:**
    ```bash
    uvicorn main:app --reload
    ```

The API will be available at: `http://127.0.0.1:8000`

## 📖 API Documentation

Once the server is running, you can access the automatic documentation here:
* **Swagger UI:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* **ReDoc:** [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## 🔐 Authentication

All administrative endpoints require an API Key passed in the request header:

* **Header Key:** `Authorization`
* **Header Value:** `your_api_token_here`

*Note: If the API key is missing or incorrect, the API will return a `401 Unauthorized` error.*

---

## 🛣 API Endpoints Overview

### 👥 User Management
* `GET /api/users/` – List all users
* `POST /api/users/` – Create a new user (passwords are automatically hashed)
* `PUT /api/users/{id}` – Update user details
* `DELETE /api/users/{id}` – Remove a user

### 🛍 Products & Categories
* `GET /api/products/` – List all products
* `POST /api/products/` – Create a new product
* `GET /api/products/category/{category_id}` – Filter products by category
* `GET /api/products/search/?q=` – Search products by name
* `GET /api/categories/` – List all categories

### 🛒 Orders & Sales
* `GET /api/orders/` – List all orders
* `POST /api/orders/` – Create a new order
* `GET /api/sales/` – View sales records

### 📝 Other Modules
* **Customers:** CRUD operations for client data.
* **Todos:** Manage tasks and to-do lists.
* **Messages:** Send and manage system messages.
* **Reviews:** Handle product ratings and feedback.