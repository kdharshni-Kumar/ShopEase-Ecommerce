# 🛍️ ShopEase – E-Commerce Web Application

<p align="center">

**A Django-Powered Online Shopping Platform**

A modern e-commerce web application designed to provide a smooth and user-friendly online shopping experience.

</p>

---

## 📌 Project Overview

ShopEase is a full-stack E-Commerce Web Application developed using Python and Django. It provides a complete online shopping experience where customers can explore products, manage their shopping carts, place orders, track purchases, and manage their profiles.

The application also includes an administration system and a Sales Analytics Dashboard to monitor business performance.

## ✨ Key Features

### 👤 User Management
- User Registration and Login
- User Authentication
- Profile Management
- Personal Information Updates

### 🛒 Shopping Experience
- Product Browsing
- Product Search and Category Filtering
- Product Details
- Shopping Cart Management
- Wishlist Management
- Product Reviews and Ratings

### 📦 Order Management
- Secure Checkout
- Cash on Delivery (COD)
- Order Placement and Tracking
- Order History
- PDF Invoice Generation

### 🎟️ Offers and Discounts
- Coupon Code Application
- Discount Calculation

### 📊 Admin and Business Analytics
- Product Management
- Order Management
- Customer Management
- Sales Analytics Dashboard
- Revenue Reports
- Top-Selling Products Analysis

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | Django |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| PDF Generation | ReportLab |
| Image Processing | Pillow |
| Development Environment | Visual Studio Code |

## ⚙️ Installation and Setup

Follow these steps to run the project locally.

**1. Clone the Repository**

```bash
git clone https://github.com/kdharshni-Kumar/ShopEase-Ecommerce.git
```

**2. Navigate to the Project Directory**

```bash
cd ShopEase-Ecommerce
```

**3. Install Dependencies**

```bash
pip install django pillow reportlab
```

**4. Apply Database Migrations**

```bash
python manage.py migrate
```

**5. Create an Admin Account (Optional)**

```bash
python manage.py createsuperuser
```

**6. Start the Development Server**

```bash
python manage.py runserver
```

**7. Open the Application**

Visit the following URL in your browser:

http://127.0.0.1:8000/

## 💳 Payment Integration

- Cash on Delivery (COD)

## 📂 Project Structure

```text
ShopEase-Ecommerce/
│
├── accounts/
│   ├── migrations/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   └── urls.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── main.py
│
├── store/
│   ├── migrations/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   └── urls.py
│
├── media/
├── manage.py
├── README.md
└── .gitignore
```

## 🎯 Project Objectives

- Develop a real-world e-commerce application.
- Implement Django-based web development concepts.
- Manage products, customers, and orders.
- Generate PDF invoices.
- Analyze sales and revenue performance.
- Build a user-friendly shopping interface.

## 👩‍💻 Developer

**Priyadharshini K**

GitHub: [kdharshni-Kumar](https://github.com/kdharshni-Kumar)

## 🔗 Project Repository

[ShopEase – GitHub Repository](https://github.com/kdharshni-Kumar/ShopEase-Ecommerce)

---

<p align="center">

**⭐ ShopEase – Making Online Shopping Simple and Convenient!**

</p>