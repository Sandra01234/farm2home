from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Product, Review, Cart, Order, Category, OrderItem, Profile, OrderTracking, Notification, CustomerProfile, Offer
from .forms import ProductForm, ReviewForm, RegisterForm, OrderForm, ProfileForm, PaymentForm, ReturnOrderForm, CustomerProfileForm, UserUpdateForm, OfferForm
from django.contrib import messages
from django.http import HttpResponse
from datetime import datetime
from decimal import Decimal
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.utils import timezone
from datetime import timedelta
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.db.models import Q
import qrcode

   
    

    
        
    
def home(request):
    categories = Category.objects.all()
    products = Product.objects.all()
    reviews = Review.objects.all()

    context = {
        'categories': categories,
        'products': products,
        'reviews': reviews,
        'user_type': None,
        'profile_exists': False,
        'unread_count': 0,
        'show_add_product': False,
    }
    if request.user.is_authenticated:
        # CUSTOMER
        try:
            customer_profile = CustomerProfile.objects.get(user=request.user)
            context['user_type'] = 'customer'
            context['profile_exists'] = True
            context['unread_count'] = Notification.objects.filter(user=request.user, is_read=False).count()
        except CustomerProfile.DoesNotExist:
            if Profile.objects.filter(user=request.user, user_type='farmer').exists():
                pass
            else:
                context['user_type'] = 'customer'
                context['profile_exists'] = False
                context['unread_count'] = 0

        # SELLER / FARMER
        try:
            seller_profile = Profile.objects.get(user=request.user, user_type='farmer')
            context['user_type'] = 'seller'
            context['profile_exists'] = True  # ✅ Profile exists
            context['unread_count'] = Notification.objects.filter(user=request.user, is_read=False).count()
            context['show_add_product'] = True  # ✅ Always show Add Product
        except Profile.DoesNotExist:
            if context['user_type'] != 'customer':
                context['user_type'] = 'seller'
                context['profile_exists'] = False
                context['show_add_product'] = False
                context['unread_count'] = 0
    return render(request, 'home.html', context)

def offer_page(request):
    # show active offers only (optional: filter by valid_until)
    offers = Offer.objects.all().order_by('-created_at')
    return render(request, 'offer_page.html', {'offers': offers})
@login_required
def add_offer(request):
    # Only allow farmers to add offers
    profile = getattr(request.user, 'profile', None)
    if not profile or profile.user_type != 'farmer':
        messages.error(request, "Only farmers can add offers.")
        return redirect('home')

    if request.method == 'POST':
        form = OfferForm(request.POST, request.FILES)
        if form.is_valid():
            offer = form.save(commit=False)
            offer.seller = request.user
            offer.save()
            messages.success(request, "Offer added successfully!")
            return redirect('my_offers')
    else:
        form = OfferForm()

    return render(request, 'add_offer.html', {'form': form})


@login_required
def my_offers(request):
    # Only show offers belonging to the logged-in farmer
    profile = getattr(request.user, 'profile', None)
    if not profile or profile.user_type != 'farmer':
        messages.error(request, "Only farmers can view their offers.")
        return redirect('home')

    offers = Offer.objects.filter(seller=request.user).order_by('-created_at')
    return render(request, 'my_offers.html', {'offers': offers})
   
def register_user(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        user_type = request.POST.get('user_type')
        image = request.FILES.get('image')  

        if form.is_valid():
            user = form.save()
            Profile.objects.create(
                user=user,
                user_type=user_type,
              
                image=image
            )
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})
@login_required
def create_profile(request):
    """
    Allows a farmer or seller to create their profile.
    Ensures user_type='farmer' is set so home view shows Add Product immediately.
    """
    profile_qs = Profile.objects.filter(user=request.user)
    profile = profile_qs.first() if profile_qs.exists() else None

    # Profile exists and is complete → redirect to view
    if profile and profile.farmer_name:
        return redirect('view_profile')

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.user_type = 'farmer'  # ✅ ensure user_type is set
            profile.save()
            return redirect('home')  # ✅ redirect to home so navbar updates
    else:
        form = ProfileForm(instance=profile)

    return render(request, 'create_profile.html', {'form': form})
@login_required
def view_profile(request):
    """
    Show the user's profile if it exists and has been created.
    If not, redirect to create_profile to fill in the details.
    """
    profile_qs = Profile.objects.filter(user=request.user)
    
    if not profile_qs.exists():
        # No profile at all → create one
        return redirect('create_profile')

    profile = profile_qs.first()

    # If profile exists but farmer_name is empty → user needs to complete profile
    if not profile.farmer_name:
        return redirect('create_profile')
    return render(request, 'view_profile.html', {'profile': profile})
    

@login_required
def edit_profile(request, id):
    profile = get_object_or_404(Profile, id=id, user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('view_profile')
    else:
        form = ProfileForm(instance=profile)
    return render(request, 'create_profile.html', {'form': form, 'is_edit': True})
@login_required
def delete_profile(request, id):
    profile = get_object_or_404(Profile, id=id, user=request.user)
    if request.method == 'POST':
        profile.delete()
        return redirect('create_profile')
    return render(request, 'confirm_delete_profile.html', {'profile': profile})
def view_profile_by_id(request, user_id):
    user_obj = get_object_or_404(User, id=user_id)
    profile = get_object_or_404(Profile, user=user_obj)
    products = Product.objects.filter(farmer=user_obj)
    return render(request, 'seller_profile.html', {'profile': profile, 'products': products})
def login_user(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home') 
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

@login_required
def create_or_update_customer_profile(request):
    try:
        profile = CustomerProfile.objects.get(user=request.user)
    except CustomerProfile.DoesNotExist:
        profile = None

    if request.method == 'POST':
        form = CustomerProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            customer_profile = form.save(commit=False)
            customer_profile.user = request.user
            customer_profile.save()
            return redirect('view_customer_profile')  # redirect to view profile page after saving
    else:
        form = CustomerProfileForm(instance=profile)

    return render(request, 'customer_profile_form.html', {'form': form})


@login_required
def view_customer_profile(request):
    try:
        profile = CustomerProfile.objects.get(user=request.user)
    except CustomerProfile.DoesNotExist:
        return redirect('create_customer_profile')  # If profile not exists, redirect to create page

    return render(request, 'view_customer_profile.html', {'profile': profile})

@login_required
def delete_customer_profile(request):
    profile = get_object_or_404(CustomerProfile, user=request.user)

    if request.method == 'POST':
        profile.delete()
        messages.success(request, "Your profile has been deleted.")
        return redirect('home')  # or redirect somewhere else

    return render(request, 'confirm_customer_delete_profile.html', {'profile': profile})

def logout_user(request):
    logout(request)
    return redirect('login')

@login_required
def product_list(request):
    query = request.GET.get('query', '')  
    if query:
        products = Product.objects.filter(name__icontains=query)  
    else:
        products = Product.objects.all()
    return render(request, 'productlist.html', {'products': products})
                              
@login_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)  
            product.farmer = request.user    
            product.save()                   
            return redirect('product_list')   
    else:
        form = ProductForm()
    return render(request, 'addproducts.html', {'form': form})
      
@login_required
def my_products(request):
    products = Product.objects.filter(farmer=request.user)
    return render(request, 'my_products.html', {'products': products})

@login_required
def edit_product(request, product_id):
    product = Product.objects.get(id=product_id, farmer=request.user)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('my_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'edit_product.html', {'form': form})


@login_required
def delete_product(request, product_id):
    product = Product.objects.get(id=product_id, farmer=request.user)
    product.delete()
    return redirect('my_products')
@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        if quantity > product.quantity:
            messages.error(request, "Not enough stock available.")
            return redirect('product_list') 

        cart_item, created = Cart.objects.get_or_create(
            user=request.user,
            product=product
        ) 
        if not created:
            new_quantity = cart_item.quantity + quantity
            if new_quantity > product.quantity:
                messages.error(request, "Not enough stock available.")
                return redirect('view_cart')
            cart_item.quantity = new_quantity
        else:
            cart_item.quantity = quantity
        cart_item.save()
        messages.success(request, f"Added {quantity} x {product.name} to your cart.")
    return redirect('view_cart')

@login_required
def view_cart(request):
    cart_items = Cart.objects.filter(user=request.user)
    for item in cart_items:
        item.total_price = item.product.price * item.quantity
    total_price = sum(item.total_price for item in cart_items)
    return render(request, 'view_cart.html', {
        'cart_items': cart_items,
        'total_price': total_price,
    })
@login_required
def update_cart(request, item_id):
    if request.method == 'POST':
        cart_item = Cart.objects.get(id=item_id, user=request.user)
        quantity = int(request.POST.get('quantity', 1))
        if quantity > cart_item.product.quantity:
            quantity = cart_item.product.quantity
        cart_item.quantity = quantity
        cart_item.save()
    return redirect('view_cart')
  
@login_required
def confirm_order(request):
    if request.method == 'POST':
        selected_ids = request.POST.getlist('selected_items')
        if not selected_ids:
            messages.error(request, "No items selected.")
            return redirect('view_cart')

        cart_items = Cart.objects.filter(user=request.user, id__in=selected_ids)
        total_price = sum(item.product.price * item.quantity for item in cart_items)

        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.total_price = total_price
            order.save()

            for item in cart_items:
                OrderItem.objects.create(order=order, product=item.product, quantity=item.quantity)
                item.product.quantity -= item.quantity
                item.product.save()
            cart_items.delete()

            messages.success(request, "Order placed successfully!")
            return redirect('order_success')
        else:
            return render(request, 'confirm_order.html', {
                'cart_items': cart_items,
                'total_price': total_price,
                'form': form,
            })
    else:
        return redirect('view_cart')


              
            
@login_required
def place_order(request):
    selected_ids = request.POST.getlist('selected_items') if request.method == 'POST' else []
    buy_now_item = request.session.get('buy_now_item')
    cart_items = []

    # Handle Buy Now product
    if buy_now_item:
        try:
            product = Product.objects.get(id=buy_now_item['product_id'])
        except Product.DoesNotExist:
            product = None

        if product:
            class TempItem:
                def __init__(self, product, quantity):
                    self.product = product
                    self.quantity = quantity
                    self.total_price = product.price * quantity

            cart_items = [TempItem(product, buy_now_item['quantity'])]
    else:
        all_items = Cart.objects.filter(user=request.user)
        if selected_ids:
            all_items = all_items.filter(id__in=selected_ids)
        for item in all_items:
            item.total_price = item.product.price * item.quantity
            cart_items.append(item)

    total_price = sum(item.total_price for item in cart_items)
    delivery_fee = 0  # Initialize delivery fee

    if request.method == 'POST' and 'name' in request.POST:
        # Update quantities
        for idx, item in enumerate(cart_items, start=1):
            qty = int(request.POST.get(f'quantity_{idx}', item.quantity))
            if qty > item.product.quantity:
                return render(request, 'place_order.html', {
                    'cart_items': cart_items,
                    'total_price': total_price,
                    'error': f"Quantity for {item.product.name} exceeds available stock ({item.product.quantity})"
                })
            item.quantity = qty
            item.total_price = item.product.price * qty
        total_price = sum(item.total_price for item in cart_items)

        name = request.POST.get('name')
        address = request.POST.get('address')
        phone = request.POST.get('phone')
        payment_method = request.POST.get('payment_method')

        if payment_method not in ['COD', 'Card', 'UPI', 'NetBanking', 'Wallet']:
            return render(request, 'place_order.html', {
                'cart_items': cart_items,
                'total_price': total_price,
                'error': 'Invalid payment method selected.'
            })

        # COD delivery fee logic
        if payment_method == 'COD' and total_price < 500:
            delivery_fee = 40
            total_price += delivery_fee

        # Create order
        order = Order.objects.create(
            user=request.user,
            name=name,
            address=address,
            phone=phone,
            payment_method=payment_method,
            total_price=total_price,
            delivery_fee=delivery_fee
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity
            )
            item.product.quantity -= item.quantity
            item.product.save()
           
            # Notify seller that customer placed order
            Notification.objects.create(
                user=item.product.farmer,  # seller
                sender=request.user,       # customer
                product=item.product,
                notification_type='order',
                message=(
                   f"📦 New Order Placed - "
                   f"Customer: {request.user.username},  "
                
                   f"Phone: {phone},  "
                   f"Address: {address},  "
                   f"Payment: {payment_method}, "
                   f"Product: {item.product.name},  "
                   f"Quantity: {item.quantity},  "
                   f"Total Price: ₹{order.total_price},  "
                   f"(Delivery Fee: ₹{order.delivery_fee},  ) "
                )
            )
            
            # Notify customer that order placed successfully
            Notification.objects.create(
                user=request.user,
                sender=item.product.farmer,
                product=item.product,
                notification_type='order',
                message=f"Your order for {item.quantity} x {item.product.name} has been placed successfully"
            )

        if buy_now_item:
            del request.session['buy_now_item']
        else:
            Cart.objects.filter(idin=[i.id for i in cart_items]).delete()           
        return redirect('order_success')

    return render(request, 'place_order.html', {
        'cart_items': cart_items,
        'total_price': total_price,
        'delivery_fee': delivery_fee
    })


@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    tracking, _ = OrderTracking.objects.get_or_create(order=order)

    # If order already cancelled or delivered, do nothing
    if tracking.status in ['Cancelled', 'Delivered']:
        return redirect('order_details', order_id=order.id)

    # COD: cancel immediately
    if order.payment_method == 'COD':
        tracking.status = 'Cancelled'
        tracking.cancelled_at = timezone.now()
        tracking.save(update_fields=['status', 'cancelled_at'])

        # Notify customer
        Notification.objects.create(
            user=request.user,
            message=f"Your order #{order.id} has been cancelled successfully."
        )

        # Notify seller for each product in the order with full customer details
        for order_item in order.orderitem_set.all():
            Notification.objects.create(
                user=order_item.product.farmer,  # seller
                sender=request.user,  # customer
                product=order_item.product,
                notification_type='cancel',
                message=(
                    f"Order Cancelled: {order_item.product.name}\n"
                    f"Customer Details: Name: {order.name}, Phone: {order.phone}, Address: {order.address}\n"
                    f"Payment Method: {order.payment_method}\n"
                    f"Quantity: {order_item.quantity}\n"
                    f"Total Price: {order.total_price + (order.delivery_fee or 0)}"
                )
            )

        return redirect('order_details', order_id=order.id)

    # Refund flow for other payment methods
    if request.method == 'POST':
        refund_method = request.POST.get('refund_method')
        refund_details = None

        if refund_method == "Card":
            card_number = request.POST.get("card_number")
            expiry = request.POST.get("expiry_date")
            cvv = request.POST.get("cvv")
            if card_number:
                refund_details = f"Card: {card_number}, Exp: {expiry}, CVV: {cvv}"
        elif refund_method == "UPI":
            upi_id = request.POST.get("upi_id")
            upi_txn = request.POST.get("upi_txn")
            if upi_id:
                refund_details = f"UPI: {upi_id}, Txn: {upi_txn}"
        elif refund_method == "NetBanking":
            bank_account = request.POST.get("bank_account")
            ifsc = request.POST.get("ifsc")
            bank = request.POST.get("bank")
            if bank_account:
                refund_details = f"Bank: {bank}, A/C: {bank_account}, IFSC: {ifsc}"
        elif refund_method == "Wallet":
            wallet_number = request.POST.get("wallet_number")
            wallet_type = request.POST.get("wallet_type")
            if wallet_number:
                refund_details = f"Wallet: {wallet_type}, Number: {wallet_number}"

        if not refund_method or not refund_details:
            return render(request, 'cancel_order.html', {
                'order': order,
                'tracking': tracking,
                'error': 'Please provide all required refund details.'
            })

        # Save in tracking
        tracking.refund_method = refund_method
        tracking.refund_details = refund_details
        tracking.status = 'Cancelled'
        tracking.cancelled_at = timezone.now()
        tracking.save(update_fields=['refund_method', 'refund_details', 'status', 'cancelled_at'])

        # Notify customer
        Notification.objects.create(
            user=request.user,
            message=f"Your order #{order.id} has been cancelled successfully."
        )

        # Notify seller for each product in the order with full customer details
        for order_item in order.orderitem_set.all():
            Notification.objects.create(
                user=order_item.product.farmer,  # seller
                sender=request.user,  # customer
                product=order_item.product,
                notification_type='cancel',
                message=(
                    f"Order Cancelled: {order_item.product.name}\n"
                    f"Customer Details: Name: {order.name}, Phone: {order.phone}, Address: {order.address}\n"
                    f"Payment Method: {order.payment_method}\n"
                    f"Quantity: {order_item.quantity}\n"
                    f"Total Price: {order.total_price + (order.delivery_fee or 0)}"
                )
            )

        return redirect('order_cancel_success', order_id=order.id)

    # GET → show form
    return render(request, 'cancel_order.html', {
        'order': order,
        'tracking': tracking
    })

        

    
def order_details(request, order_id):
    order = Order.objects.get(id=order_id)

    if not order.delivery_date:
        order.delivery_date = order.ordered_date + timedelta(days=3)
        order.save()

    tracking, created = OrderTracking.objects.get_or_create(order=order)

    if timezone.now() > timezone.make_aware(datetime.combine(order.delivery_date, datetime.min.time())):
        tracking.status = 'Delivered'
        tracking.save()

    return render(request, 'order_details.html', {
        'order': order,
        'delivery_date': order.delivery_date,
        'tracking': tracking
    })


    
    
@login_required
def order_cancel_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'cancel_success.html', {'order': order})


@login_required
def return_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    tracking, created = OrderTracking.objects.get_or_create(order=order)

    if tracking.status != 'Delivered' and not created:
        return redirect('order_details', order_id=order.id)

    if request.method == 'POST':
        form = ReturnOrderForm(request.POST)
        if form.is_valid():
            tracking.status = 'Returned'
            tracking.return_reason = form.cleaned_data['return_reason']
            tracking.refund_method = form.cleaned_data['refund_method']
            tracking.return_requested_at = timezone.now()
            
            if not tracking.expected_pickup_date:
                tracking.expected_pickup_date = timezone.now().date() + timedelta(days=2)  # 2 days later
            
            if not tracking.expected_refund_date:
                tracking.expected_refund_date = tracking.expected_pickup_date + timedelta(days=3)  # 3 days after pickup

            tracking.save(update_fields=[
                'status', 'return_reason', 'refund_method',
                'return_requested_at', 'expected_pickup_date', 'expected_refund_date'
            ])

            # --------------------- Notifications --------------------- #
            # Notify seller for each product
            for order_item in order.orderitem_set.all():
                Notification.objects.create(
                    user=order_item.product.farmer,  # seller
                    sender=request.user,  # customer
                    product=order_item.product,
                    notification_type='return',
                    message=(
                        f"Return requested for Order #{order.id} - {order_item.product.name} x {order_item.quantity}\n"
                        f"Customer Details:\n"
                        f"Name: {order.name}\n"
                        f"Phone: {order.phone}\n"
                        f"Address: {order.address}\n"
                        f"Payment Method: {order.payment_method}\n"
                        f"Total Price: {order.total_price}\n"
                        f"Return Reason: {tracking.return_reason}\n"
                        f"Expected Pickup: {tracking.expected_pickup_date}\n"
                        f"Expected Refund: {tracking.expected_refund_date}"
                    )
                )

            # Notify customer
            customer_message = "Your return request has been submitted successfully for the following products:\n"
            for order_item in order.orderitem_set.all():
                customer_message += f"- {order_item.product.name} x {order_item.quantity}\n"
            customer_message += (
                f"Return Reason: {tracking.return_reason}\n"
                f"Expected Pickup: {tracking.expected_pickup_date}\n"
                f"Expected Refund: {tracking.expected_refund_date}"
            )

            Notification.objects.create(
                user=request.user,
                sender=None,
                product=None,
                notification_type='return',
                message=customer_message
            )
            # -------------------------------------------------------- #

            return render(request, 'return_order_summary.html', {
                'order': order,
                'tracking': tracking
            })
    else:
        form = ReturnOrderForm()

    return render(request, 'return_order.html', {
        'order': order,
        'form': form
    })

@login_required
def return_order_summary(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    tracking = get_object_or_404(OrderTracking, order=order)

    if tracking.status != 'Returned':
        return redirect('order_details', order_id=order.id)

    return render(request, 'return_order_summary.html', {
        'order': order,
        'tracking': tracking
    })

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-ordered_date')
    return render(request, 'my_orders.html', {'orders': orders})

    


    
    
@login_required
def customer_notifications(request):
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    unread_count = notifications.filter(is_read=False).count()
    return render(request, 'customer_notifications.html', {
        'notifications': notifications,
        'unread_count': unread_count
    })

@login_required
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(Notification, id=notification_id, user=request.user)
    notification.is_read = True
    notification.save()
    return redirect('customer_notifications')


@login_required
def seller_notifications(request):
    """ Show all notifications for the logged-in seller/farmer """
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'seller_notifications.html', {'notifications': notifications})

@login_required
def mark_notification_read(request, notification_id):
    """ Mark a notification as read """
    notification = Notification.objects.get(id=notification_id, user=request.user)
    notification.is_read = True
    notification.save()
    return redirect(request.META.get('HTTP_REFERER', 'home'))
  
@receiver(post_save, sender=Order)
def create_order_tracking(sender, instance, created, **kwargs):
    if created:
        OrderTracking.objects.get_or_create(order=instance)

@login_required
def order_success(request):
    order = Order.objects.filter(user=request.user).order_by('-ordered_date').first()


    return render(request, 'order_success.html',{
        'order': order,
    })
    
@login_required
def payment_form(request):
    pending_order = request.session.get('pending_order')
    if not pending_order:
        return redirect('place_order')

    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            card_number = form.cleaned_data['card_number']
            expiry_date = form.cleaned_data['expiry_date']
            cvv = form.cleaned_data['cvv']

            if len(card_number) == 16 and len(cvv) == 3:
                if pending_order.get('buy_now'):
                    product_id = pending_order['product_id']
                    product = Product.objects.get(id=product_id)
                    order = Order.objects.create(
                        user=request.user,
                        name=pending_order['name'],
                        address=pending_order['address'],
                        phone=pending_order['phone'],
                        payment_method=pending_order['payment_method'],
                        total_price=Decimal(pending_order['total_price'])
                    )
                    OrderItem.objects.create(order=order, product=product, quantity=1)
                else:
                    cart_items = Cart.objects.filter(user=request.user)
                    order = Order.objects.create(
                        user=request.user,
                        name=pending_order['name'],
                        address=pending_order['address'],
                        phone=pending_order['phone'],
                        payment_method=pending_order['payment_method'],
                        total_price=Decimal(pending_order['total_price'])
                    )
                    for item in cart_items:
                        OrderItem.objects.create(order=order, product=item.product, quantity=item.quantity)
                    cart_items.delete()

                del request.session['pending_order']
                return redirect('order_success')
            else:
                form.add_error(None, "Invalid card details. Please try again.")
    else:
        form = PaymentForm()

    return render(request, 'payment_form.html', {'form': form})
       
@login_required
def update_cart_and_confirm(request):
    if request.method == 'POST':
        selected_ids = request.POST.getlist('selected_items')
        if not selected_ids:
            messages.error(request, "No items selected.")
            return redirect('view_cart')

        cart_items = Cart.objects.filter(user=request.user)

        for item in cart_items:
            qty_key = f'quantity_{item.id}'
            if qty_key in request.POST:
                try:
                    new_qty = int(request.POST[qty_key])
                    if new_qty < 1:
                        new_qty = 1
                    if new_qty > item.product.quantity:
                        new_qty = item.product.quantity
                    item.quantity = new_qty
                    item.save()
                except ValueError:
                    pass  

        selected_cart_items = cart_items.filter(id__in=selected_ids)

        total_price = 0
        for item in selected_cart_items:
            item.total = item.product.price * item.quantity
            total_price += item.total

        request.session['selected_cart_ids'] = selected_ids

        return render(request, 'confirm_order.html', {
            'cart_items': selected_cart_items,
            'total_price': total_price,
            'form': OrderForm(),
        })

    return redirect('view_cart')

@login_required
def buy_now(request, product_id):
    product = Product.objects.get(id=product_id)
    quantity = int(request.POST.get('quantity', 1)) if request.method == 'POST' else 1

    cart_item = {'product': product, 'quantity': quantity, 'total_price': product.price * quantity}

    if request.method == 'POST':
        request.session['buy_now_item'] = {
            'product_id': product.id,
            'quantity': quantity
        }
        return redirect('place_order') 

    return render(request, 'place_order.html', {
        'cart_items': [cart_item],
        'total_price': cart_item['total_price']
    })        

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    reviews = Review.objects.filter(product=product)

    can_review = False
    if request.user.is_authenticated:
        purchased_orders = Order.objects.filter(user=request.user, orderitem__product=product)
        if purchased_orders.exists():
            can_review = True

    form = ReviewForm()

    context = {
        'product': product,
        'reviews': reviews,
        'form': form,
        'can_review': can_review,
    }
    return render(request, 'product_detail.html', context)

@login_required
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    purchased = Order.objects.filter(user=request.user, orderitem__product=product).exists()

    if not purchased:
        messages.error(request, "You must purchase this product to leave a review.")
        return redirect('product_detail', product_id=product.id)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.reviewer = request.user
            review.save()
            messages.success(request, "Review added successfully!")

    return redirect('product_detail', product_id=product.id) 
    
@login_required
def edit_review(request, review_id):
    review = Review.objects.get(id=review_id)
    if review.reviewer != request.user:
        messages.error(request, "You cannot edit this review.")
        return redirect('product_detail', product_id=review.product.id)

    if request.method == 'POST':
        form = ReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, "Review updated successfully!")
            return redirect('product_detail', product_id=review.product.id)
    else:
        form = ReviewForm(instance=review)

    return render(request, 'edit_review.html', {'form': form, 'review': review})

@login_required
def delete_review(request, review_id):
    review = Review.objects.get(id=review_id)
    product_id = review.product.id
    if review.reviewer == request.user:
        review.delete()
        messages.success(request, "Review deleted successfully!")
    else:
        messages.error(request, "You cannot delete this review.")
    return redirect('product_detail', product_id=product_id)

def category_products(request, category):
    category_obj = Category.objects.filter(name=category).first()
    products = Product.objects.filter(category=category_obj) if category_obj else Product.objects.none()
    return render(request, 'productlist.html', {'products': products, 'category': category_obj})






@login_required
def customer_dashboard(request):
    # Get profile, orders, cart, notifications, categories
    profile = CustomerProfile.objects.filter(user=request.user).first()
    orders = Order.objects.filter(user=request.user).order_by('-ordered_date')
    cart_items = Cart.objects.filter(user=request.user)
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    categories = Category.objects.all()

    # Get product search query
    product_query = request.GET.get('query', '').strip()  # Product search bar inside categories

    # Initialize
    search_products = None

    # Product search (category section)
    if product_query:
        search_products = Product.objects.filter(name__icontains=product_query)

    context = {
        'profile': profile,
        'orders': orders,
        'cart_items': cart_items,
        'notifications': notifications,
        'categories': categories,
        'search_products': search_products,
        'query': product_query,
    }
    return render(request, 'customer_dashboard.html', context)


@login_required
def mark_notification_read(request, notification_id):
    notif = Notification.objects.filter(id=notification_id, user=request.user).first()
    if notif:
        notif.is_read = True
        notif.save()
    return redirect('customer_dashboard')




@login_required
def seller_dashboard(request):
    user = request.user

    # ---------- Profile ----------
    try:
        profile = Profile.objects.get(user=user)
    except Profile.DoesNotExist:
        profile = None

    # ---------- Notifications ----------
    notifications = Notification.objects.filter(user=user).order_by('-created_at')

    # ---------- Add Product ----------
    product_form = ProductForm()
    if request.method == "POST" and "add_product" in request.POST:
        product_form = ProductForm(request.POST, request.FILES)
        if product_form.is_valid():
            product = product_form.save(commit=False)
            product.farmer = user
            product.save()
            return redirect('seller_dashboard')

    # ---------- My Products ----------
    my_products = Product.objects.filter(farmer=user)

    # ---------- Products by Category & Search ----------
    query = request.GET.get('query', '')
    if query:
        search_products = Product.objects.filter(nameicontains=query, farmer=user)
    else:
        search_products = None

    categories = Product.objects.values_list('category_id', 'category__name').distinct()

    # ---------- My Cart ----------
    cart_items = []  # You already handle this elsewhere

    
    context = {
        'profile': profile,
        'notifications': notifications,
        'product_form': product_form,
        'my_products': my_products,
        'categories': categories,
        'query': query,
        'search_products': search_products,
        'cart_items': cart_items,
    }

    return render(request, 'seller_dashboard.html', context)

@login_required
def mark_notification_read(request, notification_id):
    notif = Notification.objects.filter(id=notification_id, user=request.user).first()
    if notif:
        notif.is_read = True
        notif.save()
    # Redirect to same page using next parameter
    next_url = request.GET.get('next', 'seller_dashboard')
    return redirect(next_url)