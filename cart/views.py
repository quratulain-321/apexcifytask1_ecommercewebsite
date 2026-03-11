from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import Cart, CartItem
from products.models import Product


def _get_cart(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        cart, created = Cart.objects.get_or_create(session_key=session_key)
    return cart


def cart_detail(request):
    cart = _get_cart(request)
    items = cart.items.select_related('product__category').prefetch_related('product__images').all()
    return render(request, 'cart/cart_detail.html', {
        'cart': cart,
        'items': items,
    })


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    cart = _get_cart(request)
    quantity = int(request.POST.get('quantity', 1))

    if quantity > product.stock:
        messages.error(request, f'Only {product.stock} items available.')
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'error': f'Only {product.stock} items available.'}, status=400)
        return redirect('products:product_detail', slug=product.slug)

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart, product=product,
        defaults={'quantity': quantity}
    )
    if not created:
        new_qty = cart_item.quantity + quantity
        if new_qty > product.stock:
            messages.error(request, f'Cannot add more. Only {product.stock} available.')
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'Stock limit reached.'}, status=400)
            return redirect('products:product_detail', slug=product.slug)
        cart_item.quantity = new_qty
        cart_item.save()

    messages.success(request, f'{product.name} added to cart.')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'cart_count': cart.total_items,
            'cart_total': str(cart.total_price),
            'message': f'{product.name} added to cart.',
        })

    return redirect('cart:cart_detail')


@require_POST
def cart_update(request, item_id):
    cart = _get_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    quantity = int(request.POST.get('quantity', 1))

    if quantity <= 0:
        item.delete()
        messages.success(request, 'Item removed from cart.')
    elif quantity > item.product.stock:
        messages.error(request, f'Only {item.product.stock} available.')
    else:
        item.quantity = quantity
        item.save()
        messages.success(request, 'Cart updated.')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'cart_count': cart.total_items,
            'cart_total': str(cart.total_price),
        })

    return redirect('cart:cart_detail')


@require_POST
def cart_remove(request, item_id):
    cart = _get_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    item.delete()
    messages.success(request, 'Item removed from cart.')

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'cart_count': cart.total_items,
            'cart_total': str(cart.total_price),
        })

    return redirect('cart:cart_detail')


@require_POST
def cart_clear(request):
    cart = _get_cart(request)
    cart.items.all().delete()
    messages.success(request, 'Cart cleared.')
    return redirect('cart:cart_detail')
