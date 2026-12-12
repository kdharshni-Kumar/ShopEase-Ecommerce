# 🛍️ ShopEase – E-Commerce Web Application

<p align="center">
  <strong>A Django-Powered Online Shopping Platform</strong>
  <br>
  A modern, full-stack e-commerce application built using Python and Django.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.15-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/Django-6.1-darkgreen?logo=django" alt="Django">
  <img src="https://img.shields.io/badge/Database-SQLite-blue" alt="SQLite">
  <img src="https://img.shields.io/badge/Status-Completed-success" alt="Status">
</p>

---

## 📌 Project Overview

ShopEase is a full-stack E-Commerce Web Application developed using Python and Django.

It provides customers with a convenient online shopping experience, including product browsing, searching, shopping cart management, wishlist, checkout, order tracking, and customer profile management.

The application also includes an administration system and a Sales Analytics Dashboard to monitor business performance, revenue, orders, and top-selling products.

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
- Product Size and Color Selection
- Wishlist Management
- Product Reviews and Ratings

### 📦 Order Management
- Customer Checkout
- Cash on Delivery (COD)
- Order Placement and Status Tracking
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
- Daily, Monthly, and Yearly Sales Analysis

## 🖥️ Project Screenshots

### 🏠 1. Home Page

<p align="center">
  <img src="screenshots/home.png" width="100%" alt="ShopEase Home Page">
</p>

### 📱 2. Product Details

<p align="center">
  <img src="screenshots/product-details.png" width="100%" alt="Product Details">
</p>

### 🛒 3. Shopping Cart

<p align="center">
  <img src="screenshots/cart.png" width="100%" alt="Shopping Cart">
</p>

### 💳 4. Checkout Page

<p align="center">
  <img src="screenshots/checkout.png" width="100%" alt="Checkout Page">
</p>

### 📊 5. Sales Analytics Dashboard

<p align="center">
  <img src="screenshots/sales-dashboard.png" width="100%" alt="Sales Dashboard">
</p>

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | Django |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Data Management | Django ORM |
| PDF Generation | ReportLab |
| Image Processing | Pillow |
| Version Control | Git and GitHub |
| IDE | Visual Studio Code |

## ⚙️ Installation and Setup

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/kdharshni-Kumar/ShopEase-Ecommerce.git
```

### 2. Navigate to the Project Directory

```bash
cd ShopEase-Ecommerce
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply Database Migrations

```bash
python manage.py migrate
```

### 5. Create an Admin Account (Optional)

```bash
python manage.py createsuperuser
```

### 6. Start the Development Server

```bash
python manage.py runserver
```

### 7. Open the Application

Visit:

http://127.0.0.1:8000/

## 💳 Payment Method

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
│   └── urls.py
│
├── store/
│   ├── migrations/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   └── urls.py
│
├── screenshots/
│   ├── home.png
│   ├── product-details.png
│   ├── cart.png
│   ├── checkout.png
│   └── sales-dashboard.png
│
├── media/
├── main.py
├── manage.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 🎯 Project Objectives

- Develop a real-world e-commerce application.
- Implement Django-based web development concepts.
- Build user authentication and profile management.
- Manage products, customers, and orders.
- Implement shopping cart and wishlist functionality.
- Generate PDF invoices.
- Analyze sales and revenue performance.
- Create a user-friendly shopping interface.

## 🚀 Future Enhancements

- Online Payment Gateway Integration
- Email Notifications
- Advanced Sales Analytics
- Product Recommendation System
- Cloud Deployment

## 👩‍💻 Developer

**Priyadharshini K**

GitHub: [kdharshni-Kumar](https://github.com/kdharshni-Kumar)

## 🔗 Project Repository

[ShopEase – E-Commerce Web Application](https://github.com/kdharshni-Kumar/ShopEase-Ecommerce)

---

<p align="center">
  <strong>⭐ ShopEase – Making Online Shopping Simple and Convenient!</strong>
</p>
