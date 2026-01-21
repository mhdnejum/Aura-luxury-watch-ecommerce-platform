from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from .models import Product, Cart, Order


def home(request):
    products = Product.objects.all()
    query = request.GET.get('q')
    category_filter = request.GET.get('category')

    if query:
        products = products.filter(name__icontains=query)

    if category_filter and category_filter.lower() in ['men', 'women']:
        products = products.filter(category__name__iexact=category_filter)

    return render(request, 'home.html', {
        'products': products,
    })

def user_reg(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = request.POST.get('email')  # Save email
            user.save()
            messages.success(request, "Successfully registered! Please log in.")
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})


def user_log(request):
    if request.method == 'POST':
        email = request.POST['username']
        password = request.POST['password']
        try:
            user = User.objects.get(email=email)
            user = authenticate(request, username=user.username, password=password)
            if user:
                login(request, user)
                messages.success(request, f"Welcome back, {user.username}!")
                return redirect('home')
            else:
                messages.error(request, "Invalid email or password.")
        except User.DoesNotExist:
            messages.error(request, "Invalid email or password.")
    return render(request, 'login.html')

def user_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


@login_required
def add_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': 1}
    )
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    messages.success(request, f'"{product.name}" added to cart!')
    return redirect('home')


@login_required
def view_cart(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.total_price() for item in cart_items)
    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total
    })


@login_required
def remove_cart(request, item_id):
    cart_item = get_object_or_404(Cart, id=item_id, user=request.user)
    product_name = cart_item.product.name
    cart_item.delete()
    messages.info(request, f'"{product_name}" removed from cart.')
    return redirect('view_cart')


@login_required
def clear_cart(request):
    Cart.objects.filter(user=request.user).delete()
    messages.info(request, 'Your cart has been cleared.')
    return redirect('view_cart')


@login_required
def place_order(request):
    cart_items = Cart.objects.filter(user=request.user)

    if not cart_items.exists():
        messages.warning(request, "Your cart is empty!")
        return redirect('view_cart')

    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city')
        pincode = request.POST.get('pincode')
        landmark = request.POST.get('landmark', '')

        for item in cart_items:
            Order.objects.create(
                user=request.user,
                product=item.product,
                quantity=item.quantity,
                total_amount=item.total_price(),
                full_name=full_name,
                phone=phone,
                address=address,
                city=city,
                pincode=pincode,
                landmark=landmark,
            )

        cart_items.delete()
        messages.success(request, "Order placed successfully! Thank you for shopping with us.")
        return redirect('my_orders')

    total = sum(item.total_price() for item in cart_items)
    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'total': total
    })


@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-ordered_date')
    return render(request, 'orders.html', {'orders': orders})


@login_required
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'product_details.html', {'product': product})



def forgot_password(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(email__iexact=email)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            return redirect('reset_password', uidb64=uid, token=token)
        except User.DoesNotExist:
            messages.error(request, 'No user found with this email address.')
    return render(request, 'forgot_password.html')


def reset_password(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            password1 = request.POST.get('password1')
            password2 = request.POST.get('password2')
            if password1 and password2 and password1 == password2:
                user.set_password(password1)
                user.save()
                messages.success(request, 'Password reset successfully! You can now log in.')
                return redirect('login')
            else:
                messages.error(request, 'Passwords do not match or are empty.')
        return render(request, 'reset_password.html')
    else:
        messages.error(request, 'Invalid or expired reset link.')
        return redirect('login')