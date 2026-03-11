from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import F

from .models import Order, OrderItem, OrderStatusHistory
from .forms import CheckoutForm, OrderStatusForm
from cart.models import Cart
from products.models import Product
from notifications.utils import send_order_confirmation_email, send_status_update_email


@login_required
def checkout(request):
    try:
        cart = Cart.objects.get(user=request.user)
    except Cart.DoesNotExist:
        messages.error(request, 'Your cart is empty.')
        return redirect('cart:cart_detail')

    items = cart.items.select_related('product').all()
    if not items.exists():
        messages.error(request, 'Your cart is empty.')
        return redirect('cart:cart_detail')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    subtotal = cart.total_price
                    shipping = 0
                    total = subtotal + shipping

                    order = Order.objects.create(
                        user=request.user,
                        full_name=form.cleaned_data['full_name'],
                        email=form.cleaned_data['email'],
                        phone=form.cleaned_data['phone'],
                        address_line1=form.cleaned_data['address_line1'],
                        address_line2=form.cleaned_data.get('address_line2', ''),
                        city=form.cleaned_data['city'],
                        state=form.cleaned_data['state'],
                        zip_code=form.cleaned_data['zip_code'],
                        subtotal=subtotal,
                        shipping_cost=shipping,
                        total=total,
                        notes=form.cleaned_data.get('notes', ''),
                    )

                    for cart_item in items:
                        product = Product.objects.select_for_update().get(pk=cart_item.product.pk)
                        if cart_item.quantity > product.stock:
                            raise ValueError(f'Insufficient stock for {product.name}')

                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            vendor=product.vendor,
                            product_name=product.name,
                            product_price=product.price,
                            quantity=cart_item.quantity,
                        )

                        product.stock = F('stock') - cart_item.quantity
                        product.save(update_fields=['stock'])

                    OrderStatusHistory.objects.create(
                        order=order,
                        status='pending',
                        note='Order placed.',
                        changed_by=request.user,
                    )

                    cart.items.all().delete()

                send_order_confirmation_email(order)
                messages.success(request, 'Order placed successfully!')
                return redirect('orders:order_confirmation', order_number=order.order_number)

            except ValueError as e:
                messages.error(request, str(e))
    else:
        initial = {
            'full_name': f'{request.user.first_name} {request.user.last_name}'.strip(),
            'email': request.user.email,
            'phone': request.user.phone_number,
            'address_line1': request.user.address,
            'city': request.user.city,
            'state': request.user.state,
            'zip_code': request.user.zip_code,
        }
        form = CheckoutForm(initial=initial)

    return render(request, 'orders/checkout.html', {
        'form': form,
        'cart': cart,
        'items': items,
    })


@login_required
def order_confirmation(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_confirmation.html', {'order': order})


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items')
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_detail(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})


@login_required
def order_tracking(request, order_number):
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    history = order.status_history.all()
    return render(request, 'orders/order_tracking.html', {
        'order': order,
        'history': history,
    })


@login_required
def vendor_order_list(request):
    if not request.user.is_vendor:
        messages.error(request, 'Access denied.')
        return redirect('products:home')

    orders = Order.objects.filter(
        items__vendor=request.user
    ).distinct().prefetch_related('items')
    return render(request, 'orders/vendor_order_list.html', {'orders': orders})


@login_required
def vendor_order_status_update(request, order_number):
    if not request.user.is_vendor:
        messages.error(request, 'Access denied.')
        return redirect('products:home')

    order = get_object_or_404(Order, order_number=order_number)

    if not order.items.filter(vendor=request.user).exists():
        messages.error(request, 'Access denied.')
        return redirect('orders:vendor_order_list')

    if request.method == 'POST':
        form = OrderStatusForm(request.POST)
        if form.is_valid():
            old_status = order.status
            order.status = form.cleaned_data['status']
            order.save(update_fields=['status'])

            OrderStatusHistory.objects.create(
                order=order,
                status=order.status,
                note=form.cleaned_data.get('note', ''),
                changed_by=request.user,
            )

            send_status_update_email(order, old_status, order.status)
            messages.success(request, f'Order status updated to {order.get_status_display()}.')
            return redirect('orders:vendor_order_list')
    else:
        form = OrderStatusForm(initial={'status': order.status})

    return render(request, 'orders/vendor_order_update.html', {
        'order': order,
        'form': form,
    })
