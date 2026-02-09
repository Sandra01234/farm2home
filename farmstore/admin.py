from django.contrib import admin
from .models import Category, Product, Order, Review, OrderTracking, Offer
# Register your models here.
admin.site.register(Product)
admin.site.register(Review)
admin.site.register(Order)
admin.site.register(Category)
admin.site.register(OrderTracking)
admin.site.register(Offer)