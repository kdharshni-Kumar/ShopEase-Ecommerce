
from django.contrib import admin
from .models import Product, Order, OrderItem, Review, Wishlist, Coupon


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'category',
        'price',
        'stock',
        'available_sizes',
        'available_colors',
        'created_at'
    )

    search_fields = ('name', 'category')
    list_filter = ('category',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'customer_name',
        'email',
        'total_amount',
        'payment_method',
        'payment_status',
        'status',
        'created_at'
    )

    list_filter = (
        'status',
        'payment_method',
        'payment_status',
        'created_at'
    )

    search_fields = ('customer_name', 'email')

    list_editable = (
        'payment_status',
        'status'
    )

    inlines = [OrderItemInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'product',
        'user',
        'rating',
        'created_at'
    )
    list_filter = ('rating', 'created_at')
    search_fields = ('product__name', 'user__username')


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'product',
        'created_at'
    )
    search_fields = ('user__username', 'product__name')


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = (
        'code',
        'discount_percentage',
        'minimum_order_amount',
        'active',
        'valid_from',
        'valid_until'
    )
    list_filter = ('active',)
    search_fields = ('code',)
