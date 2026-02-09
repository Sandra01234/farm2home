from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.urls import reverse

class Profile(models.Model):
    USER_TYPES = (
        ('farmer','Farmer'),
        ('customer','Customer'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    user_type = models.CharField(max_length=10, choices=USER_TYPES, default='customer')
    image = models.ImageField(upload_to='profile_photos/', null=True, blank=True)
    farmer_name = models.CharField(max_length=100, null=True, blank=True)
    farm_name = models.CharField(max_length=100, null=True, blank=True)
    location = models.CharField(max_length=200,blank=True, null=True)
    organic_certified = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username

class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_image = models.ImageField(upload_to='customer_profiles/',blank=True, null=True)
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, null=True)

    address = models.TextField()
    pin_code = models.CharField(max_length=10)

    STATE_CHOICES = [
        ('Andhra Pradesh','Andhra Pradesh'),
        ('Arunachal Pradesh','Arunachal Pradesh'),
        ('Assam','Assam'),
        ('Bihar','Bihar'),
        ('Chhattisgarh','Chhattisgarh'),
        ('Goa','Goa'),
        ('Gujarat','Gujarat'),
        ('Haryana','Haryana'),
        ('Himachal Pradesh','Himachal Pradesh'),
        ('Jharkhand','Jharkhand'),
        ('Karnataka','Karnataka'),
        ('Kerala','Kerala'),
        ('Madhya Pradesh','Madhya Pradesh'),
        ('Maharashtra','Maharashtra'),
        ('Manipur','Manipur'),
        ('Meghalaya','Meghalaya'),
        ('Mizoram','Mizoram'),
        ('Nagaland','Nagaland'),
        ('Odisha','Odisha'),
        ('Punjab','Punjab'),
        ('Rajasthan','Rajasthan'),
        ('Sikkim','Sikkim'),
        ('Tamil Nadu','Tamil Nadu'),
        ('Telangana','Telangana'),
        ('Tripura','Tripura'),
        ('Uttar Pradesh','Uttar Pradesh'),
        ('Uttarakhand','Uttarakhand'),
        ('West Bengal','West Bengal'),
    ]
    state = models.CharField(max_length=50, choices=STATE_CHOICES)
    
    def str(self):
        return self.full_name


class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name
    

class Product(models.Model):
    image = models.ImageField(upload_to='product_images/', blank=True, null=True)
    name = models.CharField(max_length=100)
    quantity = models.PositiveBigIntegerField(default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    category = models.ForeignKey('Category', on_delete=models.CASCADE, null=True)
    is_bestseller = models.BooleanField(default=False)
    
    def __str__(self):
        return self.name

class Order(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),         
        ('Delivered', 'Delivered'),      
        ('Cancelled', 'Cancelled'),      
        ('Processing Refund', 'Processing Refund'),  
    ]

    REFUND_METHOD_CHOICES = [
        ('Card', 'Card'),
        ('UPI', 'UPI'),
        ('NetBanking', 'Net Banking'),
        ('Wallet', 'Wallet Payment'),
        ('None', 'None')  
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100, null=True)
    address = models.TextField(max_length=255, null=True, blank=True)
    ordered_date = models.DateTimeField(auto_now_add=True)
    delivery_date = models.DateTimeField(blank=True, null=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    payment_method = models.CharField(
        max_length=20,
        choices=[
            ('COD', 'Cash on Delivery'),
            ('Online', 'Online Payment'),
            ('UPI', 'UPI Payment'),
            ('NetBanking', 'Net Banking'),
            ('Wallet', 'Wallet Payment'),
        ],
        default='COD'
    )
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    delivery_fee = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)

    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    refund_method = models.CharField(max_length=20, choices=REFUND_METHOD_CHOICES, default='None')
    refund_details = models.TextField(null=True, blank=True) 

    def save(self, *args, **kwargs):
        
        if self.payment_method == 'COD' and self.total_price < 500:
            self.delivery_fee = 40.00
        else:
            self.delivery_fee = 0.00
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.quantity} x {self.product.name} for Order #{self.order.id}"
class OrderTracking(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Processing', 'Processing'),
        ('Shipped', 'Shipped'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
        ('Returned', 'Returned'),
        ('Rejected', 'Rejected'),
    ]

    REFUND_METHOD_CHOICES = [
        ('Original', 'Original Payment Method'),
        ('Wallet', 'Wallet Refund'),
        ('Bank', 'Bank Transfer'),
    ]

    order = models.OneToOneField('Order', on_delete=models.CASCADE, related_name='tracking')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

    delivery_date = models.DateField(null=True, blank=True)

    cancelled_at = models.DateTimeField(null=True, blank=True)
    returned_at = models.DateTimeField(null=True, blank=True)
    return_reason = models.TextField(null=True, blank=True)
    return_requested_at = models.DateTimeField(null=True, blank=True)
    expected_pickup_date = models.DateField(null=True, blank=True)
    pickup_done_at = models.DateTimeField(null=True, blank=True)
    refund_method = models.CharField(max_length=20, choices=REFUND_METHOD_CHOICES, null=True, blank=True)
    refund_details = models.TextField(null=True, blank=True)  
    expected_refund_date = models.DateField(null=True, blank=True)
    refund_done_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        verbose_name = "Order Tracking"
        verbose_name_plural = "Order Trackings"
    def __str__(self):
        return f"Tracking for Order #{self.order.id}" 
    
class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.user.username} - {self.product.name} ({self.quantity})"
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         
class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('order', 'Order Placed'),
        ('cancel', 'Order Cancelled'),
        ('delivery', 'Delivery Reminder'),
        ('new_product', 'New Product Added'),
        ('payment', 'Payment Update'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications', null=True, blank=True)
    sender = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='sent_notifications')
    product = models.ForeignKey('Product', on_delete=models.CASCADE, null=True, blank=True)
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES, null=True, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification for {self.user.username}: {self.notification_type}"

class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.TextField()
    rating = models.IntegerField(choices=[(1,"1"),(2,"2"),(3,"3"),(4,"4"),(5,"5")], default=5)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Review by {self.reviewer.username} for {self.product.name}"

class Offer(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='offers')
    # product is optional (for general offers)
    product = models.ForeignKey('Product', on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True )
    discount_percent = models.PositiveIntegerField(default=0)  # 0–100
    image = models.ImageField(upload_to='offer_images/', blank=True, null=True)
    valid_until = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
  
    def discounted_price(self):
        """Return discounted price using product or manual price."""
        base_price = None
        if self.product:
            base_price = self.product.price
        elif self.price:
            base_price = self.price

        if base_price is not None:
            discount = (base_price * self.discount_percent) / 100
            return base_price - discount
        return None

    def str(self):
        if self.product:
            return f"{self.title} — {self.product.name}"
        return f"{self.title} (General Offer)"



    

    
            