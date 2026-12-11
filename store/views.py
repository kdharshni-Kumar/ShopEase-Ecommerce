
from decimal import Decimal
from datetime import datetime
from io import BytesIO
from xml.sax.saxutils import escape

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Sum, F, Avg, Count, DecimalField
from django.db.models.functions import TruncMonth, TruncDate, TruncYear
from django.utils import timezone
from django.http import HttpResponse

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from .models import Product, Order, OrderItem, Review, Wishlist, Coupon


# ==================================================
# CART HELPER FUNCTIONS
# ==================================================

def get_available_options(product):
    sizes = [
        value.strip()
        for value in product.available_sizes.split(',')
        if value.strip()
    ]

    colors_list = [
        value.strip()
        for value in product.available_colors.split(',')
        if value.strip()
    ]

    return sizes, colors_list


def make_cart_key(product_id, size='', color=''):
    return f"{product_id}|{size}|{color}"


def get_cart_lines(cart_items):
    lines = []

    for key, value in cart_items.items():
        try:
            if isinstance(value, dict):
                quantity = int(value.get('quantity', 0))
                size = value.get('size', '')
                color = value.get('color', '')

                product_id = int(
                    value.get('product_id')
                    or str(key).split('|')[0]
                )
            else:
                quantity = int(value)
                parts = str(key).split('|')

                product_id = int(parts[0])
                size = parts[1] if len(parts) > 1 else ''
                color = parts[2] if len(parts) > 2 else ''

            if quantity > 0:
                lines.append({
                    'key': str(key),
                    'product_id': product_id,
                    'quantity': quantity,
                    'size': size,
                    'color': color,
                })

        except (ValueError, TypeError, IndexError):
            continue

    return lines


def get_cart_total(lines):
    total = Decimal('0.00')

    for line in lines:
        product = line.get('product')

        if product:
            total += product.price * line['quantity']

    return total


def get_valid_coupon(code, total):
    if not code:
        return None, Decimal('0.00')

    coupon = Coupon.objects.filter(
        code__iexact=code,
        active=True
    ).first()

    if not coupon:
        return None, Decimal('0.00')

    now = timezone.now()

    if coupon.valid_from and now < coupon.valid_from:
        return None, Decimal('0.00')

    if coupon.valid_until and now > coupon.valid_until:
        return None, Decimal('0.00')

    if total < coupon.minimum_order_amount:
        return None, Decimal('0.00')

    discount = (
        total * coupon.discount_percentage / Decimal('100')
    ).quantize(Decimal('0.01'))

    return coupon, min(discount, total)


def prepare_order_items(order, checkout_lines, locked_map):
    for line in checkout_lines:
        product = locked_map[line['product_id']]

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=line['quantity'],
            price=product.price,
            selected_size=line['size'],
            selected_color=line['color']
        )


def check_stock(checkout_lines, locked_map):
    for line in checkout_lines:
        product = locked_map.get(line['product_id'])

        if not product:
            raise ValueError(
                'A product in your cart is no longer available.'
            )

        if line['quantity'] > product.stock:
            raise ValueError(
                f'Only {product.stock} items available for {product.name}.'
            )


# ==================================================
# HOME PAGE
# ==================================================

def home(request):
    products = Product.objects.all().order_by('-created_at')

    search_query = request.GET.get('search', '').strip()
    selected_category = request.GET.get('category', '').strip()

    if search_query:
        products = products.filter(name__icontains=search_query)

    if selected_category:
        products = products.filter(category=selected_category)

    products = products.annotate(
        average_rating=Avg('reviews__rating'),
        total_reviews=Count('reviews')
    )

    categories = Product.objects.values_list(
        'category', flat=True
    ).distinct()

    return render(request, 'store/home.html', {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'selected_category': selected_category,
    })


# ==================================================
# PRODUCT DETAILS
# ==================================================

def product_detail(request, product_id):
    product = get_object_or_404(
        Product.objects.annotate(
            average_rating=Avg('reviews__rating'),
            total_reviews=Count('reviews')
        ),
        id=product_id
    )

    reviews = Review.objects.filter(
        product=product
    ).select_related('user').order_by('-created_at')

    average_rating = reviews.aggregate(
        average=Avg('rating')
    )['average']

    user_review = None

    if request.user.is_authenticated:
        user_review = Review.objects.filter(
            product=product,
            user=request.user
        ).first()

    sizes, colors_list = get_available_options(product)

    return render(request, 'store/product_detail.html', {
        'product': product,
        'reviews': reviews,
        'average_rating': average_rating,
        'user_review': user_review,
        'already_reviewed': user_review is not None,
        'available_sizes': sizes,
        'available_colors': colors_list,
    })


# ==================================================
# ADD TO CART
# ==================================================

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if product.stock <= 0:
        messages.error(request, 'Product is out of stock.')
        return redirect('product_detail', product_id=product.id)

    size = request.POST.get(
        'size', request.GET.get('size', '')
    ).strip()

    color = request.POST.get(
        'color', request.GET.get('color', '')
    ).strip()

    available_sizes, available_colors = get_available_options(product)

    if available_sizes and size not in available_sizes:
        messages.error(request, 'Please select a valid size.')
        return redirect('product_detail', product_id=product.id)

    if available_colors and color not in available_colors:
        messages.error(request, 'Please select a valid colour.')
        return redirect('product_detail', product_id=product.id)

    cart_items = dict(request.session.get('cart', {}))
    existing_lines = get_cart_lines(cart_items)

    updated_cart = {}

    for line in existing_lines:
        updated_cart[line['key']] = {
            'product_id': line['product_id'],
            'quantity': line['quantity'],
            'size': line['size'],
            'color': line['color'],
        }

    cart_key = make_cart_key(product.id, size, color)

    current_quantity = 0

    if cart_key in updated_cart:
        current_quantity = updated_cart[cart_key]['quantity']

    if current_quantity + 1 > product.stock:
        messages.warning(request, 'Available stock limit reached.')
    else:
        updated_cart[cart_key] = {
            'product_id': product.id,
            'quantity': current_quantity + 1,
            'size': size,
            'color': color,
        }

        request.session['cart'] = updated_cart
        request.session.modified = True

        messages.success(
            request,
            f'{product.name} added to cart successfully!'
        )

    return redirect('cart')


# ==================================================
# REMOVE FROM CART
# ==================================================

def remove_from_cart(request, product_id):
    cart_items = dict(request.session.get('cart', {}))
    cart_key = request.GET.get('key', '')

    if cart_key and cart_key in cart_items:
        del cart_items[cart_key]
    else:
        for line in get_cart_lines(cart_items):
            if line['product_id'] == product_id:
                cart_items.pop(line['key'], None)

    request.session['cart'] = cart_items
    request.session.modified = True

    messages.success(request, 'Product removed from cart.')

    return redirect('cart')


# ==================================================
# DECREASE CART QUANTITY
# ==================================================

def decrease_quantity(request, product_id):
    cart_items = dict(request.session.get('cart', {}))
    cart_key = request.GET.get('key', '')

    if cart_key and cart_key in cart_items:
        target_key = cart_key
    else:
        target_key = None

        for line in get_cart_lines(cart_items):
            if line['product_id'] == product_id:
                target_key = line['key']
                break

    if target_key:
        value = cart_items[target_key]

        if isinstance(value, dict):
            quantity = int(value.get('quantity', 0))

            if quantity > 1:
                value['quantity'] = quantity - 1
                cart_items[target_key] = value
            else:
                del cart_items[target_key]
        else:
            quantity = int(value)

            if quantity > 1:
                cart_items[target_key] = quantity - 1
            else:
                del cart_items[target_key]

    request.session['cart'] = cart_items
    request.session.modified = True

    return redirect('cart')


# ==================================================
# CART PAGE
# ==================================================

def cart(request):
    lines = get_cart_lines(request.session.get('cart', {}))

    product_ids = [line['product_id'] for line in lines]

    products = Product.objects.filter(id__in=product_ids)
    product_map = {product.id: product for product in products}

    cart_products = []
    total = Decimal('0.00')

    for line in lines:
        product = product_map.get(line['product_id'])

        if not product:
            continue

        subtotal = product.price * line['quantity']
        total += subtotal

        cart_products.append({
            'product': product,
            'quantity': line['quantity'],
            'subtotal': subtotal,
            'selected_size': line['size'],
            'selected_color': line['color'],
            'cart_key': line['key'],
            'key': line['key'],
        })

    return render(request, 'store/cart.html', {
        'items': cart_products,
        'cart_items': cart_products,
        'total': total,
    })


# ==================================================
# CHECKOUT - CASH ON DELIVERY ONLY
# ==================================================

@login_required(login_url='login')
def checkout(request):
    cart_items = request.session.get('cart', {})
    lines = get_cart_lines(cart_items)

    if not lines:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')

    product_ids = [line['product_id'] for line in lines]

    products = Product.objects.filter(id__in=product_ids)
    product_map = {product.id: product for product in products}

    checkout_lines = []
    total = Decimal('0.00')

    for line in lines:
        product = product_map.get(line['product_id'])

        if not product:
            continue

        line['product'] = product
        line['subtotal'] = product.price * line['quantity']

        total += line['subtotal']
        checkout_lines.append(line)

    if not checkout_lines:
        messages.error(request, 'No valid products found in your cart.')
        return redirect('cart')

    applied_coupon = request.session.get('applied_coupon', '')
    coupon, discount = get_valid_coupon(applied_coupon, total)

    if applied_coupon and not coupon:
        request.session.pop('applied_coupon', None)
        applied_coupon = ''
        messages.warning(request, 'Your applied coupon is no longer valid.')

    final_total = total - discount

    if request.method == 'POST':
        action = request.POST.get('action', '')

        if action == 'apply_coupon':
            code = request.POST.get('coupon_code', '').strip()

            valid_coupon, coupon_discount = get_valid_coupon(
                code, total
            )

            if not valid_coupon:
                messages.error(
                    request,
                    'Invalid, expired, or ineligible coupon code.'
                )
            else:
                request.session['applied_coupon'] = valid_coupon.code
                messages.success(
                    request,
                    f'{valid_coupon.code} applied successfully!'
                )

            return redirect('checkout')

        elif action == 'remove_coupon':
            request.session.pop('applied_coupon', None)
            messages.info(request, 'Coupon removed.')
            return redirect('checkout')

        elif action == 'place_order':
            customer_name = request.POST.get(
                'customer_name', ''
            ).strip()

            email = request.POST.get('email', '').strip()
            address = request.POST.get('address', '').strip()

            if not customer_name or not email or not address:
                messages.error(
                    request,
                    'Please fill all customer details.'
                )
                return redirect('checkout')

            try:
                with transaction.atomic():
                    locked_products = Product.objects.select_for_update().filter(
                        id__in=product_ids
                    )

                    locked_map = {
                        product.id: product
                        for product in locked_products
                    }

                    check_stock(checkout_lines, locked_map)

                    current_coupon = None
                    current_discount = Decimal('0.00')

                    if applied_coupon:
                        current_coupon, current_discount = get_valid_coupon(
                            applied_coupon, total
                        )

                        if not current_coupon:
                            raise ValueError(
                                'Coupon is no longer valid. Apply it again.'
                            )

                    current_total = total - current_discount

                    if current_total <= 0:
                        raise ValueError('Invalid order amount.')

                    order = Order.objects.create(
                        user=request.user,
                        customer_name=customer_name,
                        email=email,
                        address=address,
                        total_amount=current_total,
                        payment_method='COD',
                        payment_status='Pending',
                        status='Pending'
                    )

                    prepare_order_items(
                        order, checkout_lines, locked_map
                    )

                    # Reduce stock for COD order.
                    for line in checkout_lines:
                        product = locked_map[line['product_id']]
                        product.stock -= line['quantity']
                        product.save(update_fields=['stock'])

                # Clear cart after successful order.
                request.session['customer_email'] = email
                request.session['cart'] = {}
                request.session.pop('applied_coupon', None)
                request.session['last_order_id'] = order.id

                messages.success(
                    request,
                    'Your order has been placed successfully with Cash on Delivery!'
                )

                return render(
                    request,
                    'store/order_success.html',
                    {'order': order}
                )

            except Exception as error:
                messages.error(
                    request,
                    f'Order could not be placed: {error}'
                )
                return redirect('checkout')

        messages.error(request, 'Invalid checkout action.')
        return redirect('checkout')

    return render(request, 'store/checkout.html', {
        'items': checkout_lines,
        'total': total,
        'discount': discount,
        'final_total': final_total,
        'applied_coupon': applied_coupon,
        'coupon': coupon,
    })


# ==================================================
# MY ORDERS
# ==================================================

@login_required(login_url='login')
def order_history(request):
    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related(
        'items__product'
    ).order_by('-created_at')

    return render(request, 'store/order_history.html', {
        'orders': orders,
    })


# ==================================================
# DOWNLOAD PDF INVOICE
# ==================================================

@login_required(login_url='login')
def download_invoice(request, order_id):
    order = get_object_or_404(
        Order.objects.prefetch_related('items__product'),
        id=order_id,
        user=request.user
    )

    buffer = BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()
    elements = []

    title_style = ParagraphStyle(
        'InvoiceTitle',
        parent=styles['Title'],
        fontSize=24,
        textColor=colors.HexColor('#172554'),
        alignment=1,
        spaceAfter=15
    )

    elements.append(
        Paragraph('ShopEase - INVOICE', title_style)
    )
    elements.append(Spacer(1, 15))

    elements.append(Paragraph(
        f'<b>Invoice Number:</b> INV-{order.id:05d}',
        styles['Normal']
    ))

    elements.append(Paragraph(
        f'<b>Order ID:</b> #{order.id}',
        styles['Normal']
    ))

    elements.append(Paragraph(
        f'<b>Order Date:</b> {order.created_at.strftime("%d-%m-%Y %I:%M %p")}',
        styles['Normal']
    ))

    elements.append(Paragraph(
        f'<b>Order Status:</b> {escape(order.status)}',
        styles['Normal']
    ))

    elements.append(Paragraph(
        f'<b>Payment Method:</b> {escape(order.get_payment_method_display())}',
        styles['Normal']
    ))

    elements.append(Paragraph(
        f'<b>Payment Status:</b> {escape(order.payment_status)}',
        styles['Normal']
    ))

    elements.append(Spacer(1, 15))

    elements.append(Paragraph(
        '<b>Customer Details</b>',
        styles['Heading2']
    ))

    elements.append(Paragraph(
        f'<b>Name:</b> {escape(order.customer_name)}',
        styles['Normal']
    ))

    elements.append(Paragraph(
        f'<b>Email:</b> {escape(order.email)}',
        styles['Normal']
    ))

    elements.append(Paragraph(
        f'<b>Address:</b> {escape(order.address)}',
        styles['Normal']
    ))

    elements.append(Spacer(1, 20))

    elements.append(Paragraph(
        '<b>Order Items</b>',
        styles['Heading2']
    ))

    table_data = [[
        'Product', 'Size', 'Colour', 'Qty', 'Unit Price', 'Subtotal'
    ]]

    for item in order.items.all():
        subtotal = item.price * item.quantity

        table_data.append([
            escape(item.product.name),
            escape(item.selected_size or '-'),
            escape(item.selected_color or '-'),
            str(item.quantity),
            f'Rs. {item.price:.2f}',
            f'Rs. {subtotal:.2f}'
        ])

    product_table = Table(
        table_data,
        colWidths=[
            42 * mm, 18 * mm, 22 * mm,
            12 * mm, 30 * mm, 30 * mm
        ],
        repeatRows=1
    )

    product_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#172554')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
        ('PADDING', (0, 0), (-1, -1), 7),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    elements.append(product_table)
    elements.append(Spacer(1, 20))

    elements.append(Paragraph(
        f'<b>Grand Total: Rs. {order.total_amount:.2f}</b>',
        ParagraphStyle(
            'InvoiceTotal',
            parent=styles['Normal'],
            fontSize=16,
            textColor=colors.HexColor('#15803d'),
            alignment=2
        )
    ))

    elements.append(Spacer(1, 30))

    elements.append(Paragraph(
        'Thank you for shopping with ShopEase!',
        ParagraphStyle(
            'InvoiceFooter',
            parent=styles['Normal'],
            alignment=1,
            textColor=colors.grey
        )
    ))

    pdf.build(elements)
    buffer.seek(0)

    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="ShopEase_Invoice_{order.id}.pdf"'
    )

    return response


# ==================================================
# ADD PRODUCT REVIEW
# ==================================================

@login_required(login_url='login')
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '').strip()

        try:
            rating = int(rating)
        except (TypeError, ValueError):
            rating = 0

        if rating < 1 or rating > 5:
            messages.error(
                request,
                'Please select a rating between 1 and 5.'
            )
        elif not comment:
            messages.error(
                request,
                'Please enter your review comment.'
            )
        else:
            Review.objects.update_or_create(
                product=product,
                user=request.user,
                defaults={
                    'rating': rating,
                    'comment': comment,
                }
            )

            messages.success(
                request,
                'Review submitted successfully!'
            )

    return redirect('product_detail', product_id=product.id)


# ==================================================
# ADD TO WISHLIST
# ==================================================

@login_required(login_url='login')
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    Wishlist.objects.get_or_create(
        user=request.user,
        product=product
    )

    messages.success(request, 'Product added to wishlist.')

    return redirect('wishlist')


# ==================================================
# WISHLIST PAGE
# ==================================================

@login_required(login_url='login')
def wishlist(request):
    wishlist_items = Wishlist.objects.filter(
        user=request.user
    ).select_related('product')

    return render(request, 'store/wishlist.html', {
        'wishlist_items': wishlist_items,
    })


# ==================================================
# REMOVE FROM WISHLIST
# ==================================================

@login_required(login_url='login')
def remove_from_wishlist(request, product_id):
    Wishlist.objects.filter(
        user=request.user,
        product_id=product_id
    ).delete()

    messages.success(request, 'Product removed from wishlist.')

    return redirect('wishlist')


# ==================================================
# SALES DASHBOARD
# ==================================================

@login_required(login_url='login')
def sales_dashboard(request):
    start_date = request.GET.get('start_date', '').strip()
    end_date = request.GET.get('end_date', '').strip()

    valid_dates = True
    parsed_start = None
    parsed_end = None

    try:
        if start_date:
            parsed_start = datetime.strptime(
                start_date, '%Y-%m-%d'
            ).date()

        if end_date:
            parsed_end = datetime.strptime(
                end_date, '%Y-%m-%d'
            ).date()

        if parsed_start and parsed_end:
            if parsed_end < parsed_start:
                valid_dates = False

    except ValueError:
        valid_dates = False

    # COD orders only.
    orders = Order.objects.filter(
        payment_method='COD'
    )

    if valid_dates:
        if parsed_start:
            orders = orders.filter(
                created_at__date__gte=parsed_start
            )

        if parsed_end:
            orders = orders.filter(
                created_at__date__lte=parsed_end
            )
    else:
        messages.error(
            request,
            'Please select a valid date range.'
        )
        start_date = ''
        end_date = ''

    total_revenue = orders.aggregate(
        total=Sum('total_amount')
    )['total'] or Decimal('0.00')

    total_orders = orders.count()

    order_items = OrderItem.objects.filter(
        order__in=orders
    )

    total_products_sold = order_items.aggregate(
        total=Sum('quantity')
    )['total'] or 0

    total_products = Product.objects.count()

    top_products = order_items.values(
        'product__name'
    ).annotate(
        total_sold=Sum('quantity'),
        total_sales=Sum(
            F('quantity') * F('price'),
            output_field=DecimalField(
                max_digits=12,
                decimal_places=2
            )
        )
    ).order_by('-total_sold')[:5]

    product_sales = order_items.values(
        'product__name'
    ).annotate(
        total_sold=Sum('quantity'),
        total_sales=Sum(
            F('quantity') * F('price'),
            output_field=DecimalField(
                max_digits=12,
                decimal_places=2
            )
        )
    ).order_by('-total_sales')

    daily_sales = orders.annotate(
        day=TruncDate('created_at')
    ).values(
        'day'
    ).annotate(
        revenue=Sum('total_amount')
    ).order_by('-day')

    monthly_sales = orders.annotate(
        month=TruncMonth('created_at')
    ).values(
        'month'
    ).annotate(
        revenue=Sum('total_amount')
    ).order_by('-month')

    yearly_sales = orders.annotate(
        year=TruncYear('created_at')
    ).values(
        'year'
    ).annotate(
        revenue=Sum('total_amount')
    ).order_by('-year')

    context = {
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'total_products_sold': total_products_sold,
        'total_products': total_products,
        'top_products': top_products,
        'product_sales': product_sales,
        'daily_sales': daily_sales,
        'monthly_sales': monthly_sales,
        'yearly_sales': yearly_sales,
        'start_date': start_date,
        'end_date': end_date,
        'valid_dates': valid_dates,
    }

    return render(
        request,
        'store/sales_dashboard.html',
        context
    )
