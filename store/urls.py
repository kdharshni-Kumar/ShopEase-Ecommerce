
from django.urls import path
from . import views

urlpatterns = [
    # HOME
    path('', views.home, name='home'),

    # PRODUCTS
    path(
        'product/<int:product_id>/',
        views.product_detail,
        name='product_detail'
    ),

    # CART
    path('cart/', views.cart, name='cart'),

    path(
        'add-to-cart/<int:product_id>/',
        views.add_to_cart,
        name='add_to_cart'
    ),

    path(
        'remove-from-cart/<int:product_id>/',
        views.remove_from_cart,
        name='remove_from_cart'
    ),

    path(
        'decrease-quantity/<int:product_id>/',
        views.decrease_quantity,
        name='decrease_quantity'
    ),

    # CHECKOUT - COD ONLY
    path(
        'checkout/',
        views.checkout,
        name='checkout'
    ),

    # MY ORDERS
    path(
        'my-orders/',
        views.order_history,
        name='order_history'
    ),

    # PDF INVOICE
    path(
        'download-invoice/<int:order_id>/',
        views.download_invoice,
        name='download_invoice'
    ),

    # SALES DASHBOARD
    path(
        'sales-dashboard/',
        views.sales_dashboard,
        name='sales_dashboard'
    ),

    # REVIEWS
    path(
        'add-review/<int:product_id>/',
        views.add_review,
        name='add_review'
    ),

    # WISHLIST
    path(
        'add-to-wishlist/<int:product_id>/',
        views.add_to_wishlist,
        name='add_to_wishlist'
    ),

    path(
        'wishlist/',
        views.wishlist,
        name='wishlist'
    ),

    path(
        'remove-from-wishlist/<int:product_id>/',
        views.remove_from_wishlist,
        name='remove_from_wishlist'
    ),
]
