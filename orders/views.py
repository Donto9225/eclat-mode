import stripe
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from datetime import date
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.db.models import Sum, F
from products.models import Product
from cart.cart import Cart
from .models import Order, OrderItem

stripe.api_key = settings.STRIPE_SECRET_KEY


def send_order_confirmation(order):
    send_mail(
        subject=f'Confirmation de commande #{order.id}',
        message=(
            f"Bonjour {order.full_name},\n\n"
            f"Ta commande #{order.id} a bien été enregistrée.\n"
            f"Total : {order.total} FCFA\n\n"
            f"Merci pour ton achat !"
        ),
        from_email=None,
        recipient_list=[order.email],
        fail_silently=True,
    )


def decrement_stock(order):
    with transaction.atomic():
        for item in order.items.select_related('product'):
            if item.product:
                product = item.product.__class__.objects.select_for_update().get(id=item.product.id)
                product.stock = max(0, product.stock - item.quantity)
                product.save()


@login_required
def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        return redirect('cart_detail')

    if request.method == 'POST':
        order = Order.objects.create(
            user=request.user,
            full_name=request.POST.get('full_name'),
            email=request.POST.get('email'),
            address=request.POST.get('address'),
            city=request.POST.get('city'),
            phone=request.POST.get('phone', ''),
        )

        line_items = []
        for item in cart:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                product_name=item['product'].name,
                price=item['price'],
                quantity=item['quantity'],
            )
            line_items.append({
                'price_data': {
                    'currency': 'xof',
                    'product_data': {'name': item['product'].name},
                    'unit_amount': int(item['price']),
                },
                'quantity': item['quantity'],
            })

        checkout_session = stripe.checkout.Session.create(
            mode='payment',
            payment_method_types=['card'],
            line_items=line_items,
            customer_email=order.email,
            success_url=request.build_absolute_uri(f'/orders/success/{order.id}/') + '?session_id={CHECKOUT_SESSION_ID}',
            cancel_url=request.build_absolute_uri(f'/orders/cancel/{order.id}/'),
            metadata={'order_id': str(order.id)},
        )

        order.stripe_checkout_session_id = checkout_session.id
        order.save()

        return redirect(checkout_session.url)

    return render(request, 'orders/checkout.html', {'cart': cart})


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    session_id = request.GET.get('session_id')

    if session_id and order.status != Order.STATUS_PAID:
        session = stripe.checkout.Session.retrieve(session_id)
        if session.payment_status == 'paid':
            order.status = Order.STATUS_PAID
            order.save()
            Cart(request).clear()
            send_order_confirmation(order)
            decrement_stock(order)

    return render(request, 'orders/order_success.html', {'order': order})


@login_required
def order_cancel(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/order_cancel.html', {'order': order})


@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except (ValueError, stripe.error.SignatureVerificationError):
        return HttpResponse(status=400)

    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        order_id = session.get('metadata', {}).get('order_id')
        if order_id:
            try:
                order = Order.objects.get(id=order_id)
                if order.status != Order.STATUS_PAID:
                    order.status = Order.STATUS_PAID
                    order.save()
                    send_order_confirmation(order)
                    decrement_stock(order)
            except Order.DoesNotExist:
                pass

    return HttpResponse(status=200)

@staff_member_required
def dashboard(request):
    today = date.today()

    orders_today = Order.objects.filter(created_at__date=today, status=Order.STATUS_PAID)
    sales_today = sum(order.total for order in orders_today)

    total_orders = Order.objects.filter(status=Order.STATUS_PAID).count()
    total_products = Product.objects.count()
    total_customers = User.objects.filter(is_staff=False).count()

    low_stock_products = Product.objects.filter(stock__lte=5, stock__gt=0).order_by('stock')[:10]
    out_of_stock_products = Product.objects.filter(stock=0)

    recent_orders = Order.objects.all().order_by('-created_at')[:10]

    return render(request, 'orders/dashboard.html', {
        'sales_today': sales_today,
        'orders_today_count': orders_today.count(),
        'total_orders': total_orders,
        'total_products': total_products,
        'total_customers': total_customers,
        'low_stock_products': low_stock_products,
        'out_of_stock_count': out_of_stock_products.count(),
        'recent_orders': recent_orders,
    })