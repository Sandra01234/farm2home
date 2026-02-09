from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Product, Review, Cart, Order, Profile, CustomerProfile, Offer


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    USER_TYPE = [
        ('farmer', 'Farmer'),
        ('customer', 'Customer'),

    ]
    user_type = forms.ChoiceField(choices=USER_TYPE, required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'user_type']
       

class ProfileForm(forms.ModelForm):
     class Meta:
         model = Profile
         fields = [  'farmer_name','image', 'farm_name', 'location', 'organic_certified']
         labels = {
            'image': 'Profile Picture', 
            'farmer_name': 'Farmer Name',
            'farm_name': 'Farm Name',
            'location': 'Location',
            'organic_certified': 'Organic Certified',
          }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        exclude = ['farmer']

class CustomerProfileForm(forms.ModelForm):
    class Meta:
        model = CustomerProfile
        fields = [
            'profile_image',
            'full_name',
            'email',
            'phone',
            'gender',
            'address',
            'pin_code',
            'state',
        ]

        widgets = {
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'state': forms.Select(attrs={'class': 'form-select'}),
            'address': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }

class CartForm(forms.ModelForm): 
    class Meta:
        model = Cart
        fields = ['quantity']


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['name','address' ,'phone', 'payment_method']


class OrderForm(forms.Form):
    card_number = forms.CharField(max_length=16, min_length=16, label= "Card Number")
    expiry_date = forms.CharField(max_length=5,label="Expiry Date (MM/YY)")
    cvv = forms.CharField(max_length=3,min_length=3, label="CVV")

class PaymentForm(forms.Form):
    card_number = forms.CharField(max_length=16, min_length=16,required=True)
    expiry_date = forms.CharField(max_length=5,required=True)
    cvv = forms.CharField(max_length=3,required=True)



class ReturnOrderForm(forms.Form):
    REASON_CHOICES = [
        ('Damaged', 'Product Damaged'),
        ('Wrong Item', 'Wrong Item Delivered'),
        ('Not Needed', 'No Longer Needed'),
        ('Other', 'Other'),
    ]
    REFUND_METHOD_CHOICES = [
        ('Original', 'Original Payment Method'),
        ('Wallet', 'Wallet Refund'),
        ('Bank', 'Bank Transfer'),
    ]

    return_reason = forms.ChoiceField(choices=REASON_CHOICES, label="Return Reason", widget=forms.Select(attrs={'class':'form-control'}))
    refund_method = forms.ChoiceField(choices=REFUND_METHOD_CHOICES, label="Refund Method", widget=forms.Select(attrs={'class':'form-control'}))

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['comment', 'rating']
        widgets = {'rating':forms.NumberInput(attrs={'min': 1, 'max': 5}) }
      

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email']
     
class OfferForm(forms.ModelForm):
    class Meta:
        model = Offer
        fields = ['product', 'title', 'description', 'price', 'discount_percent', 'image', 'valid_until']
        widgets = {
            'valid_until': forms.DateInput(attrs={'type': 'date'}),
            'price': forms.NumberInput(attrs={'placeholder': 'Enter offer price', 'step': '0.01'}),
            'discount_percent': forms.NumberInput(attrs={'min': 0, 'max': 100}),
        }

