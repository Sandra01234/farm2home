from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
from .views import order_details, cancel_order, return_order


    
    

   
urlpatterns = [
    path('', views.home, name='home'),
    path('offers/',views.offer_page,name='offer_page'),
    path('add-offer/', views.add_offer, name='add_offer'),  
    path('my_offers/',views.my_offers, name='my_offers'),
    path('register/', views.register_user, name='register'),
    path('profile/', views.view_profile, name='view_profile'),  # view own profile
    path('profile/create/', views.create_profile, name='create_profile'),  # first-time creation
    path('profile/edit/<int:id>/', views.edit_profile, name='edit_profile'),  # edit existing profile
    path('profile/delete/<int:id>/', views.delete_profile, name='delete_profile'),  # delete profile
    path('profile/<int:user_id>/', views.view_profile_by_id, name='view_profile_by_id'),  # view seller profile 
    path('buy/<int:product_id>/',views.buy_now, name='buy_now'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('category/<str:category>/', views.category_products, name='category_products'),
    path('add_product/', views.add_product, name='add_product'),
    path('products/', views.product_list, name='product_list'), 
    path('product/<int:product_id>/reviews/add/',views.add_review, name='add_review'),
    path('review/<int:review_id>/delete/',views.delete_review, name='delete_review'),
    path('review/<int:review_id>/edit/',views.edit_review, name='edit_review'),
    path('product/<int:product_id>/',views.product_detail, name='product_detail'),
    path('add_to_cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),  
    path('order/confirm/', views.confirm_order, name='confirm_order'),
    path('cart/update/<int:item_id>/', views.update_cart, name='update_cart'),
    path('place_order/', views.place_order, name='place_order'),
    path('payment_form/', views.payment_form,name='payment_form'),
    path('view_cart/', views.view_cart, name='view_cart'),
    path('confirm_order/',views.confirm_order, name='confirm_order'),
    path('order_success/', views.order_success, name='order_success'),
    path('order_success/', views.order_success, name='order_success'),
    path('buy/<int:product_id>/', views.place_order, name='buy_now'),
    path('orders/<int:order_id>/', order_details, name='order_details'),
    path('orders/<int:order_id>/cancel/', cancel_order, name='cancel_order'),
    path('orders/<int:order_id>/return/', return_order, name='return_order'),
    path('return-orders/<int:order_id>/',views.return_order, name='return_order'),
    path('my-order/', views.my_orders, name='my_orders'), 
    path('orders/<int:order_id>/return/summary', views.return_order_summary, name='return_order_summary'),
    path('order/<int:order_id>/cancel-success/', views.order_cancel_success, name='order_cancel_success'), 
    path('seller/notifications/', views.seller_notifications, name='seller_notifications'),
    path('customer-notifications/',views.customer_notifications, name='customer_notifications'),
    path('mark-notification-read/<int:notification_id>/',views.mark_notification_read,name='mark_notification_read'),
    path('customer/profile/create/', views.create_or_update_customer_profile, name='create_customer_profile'),
    path('custumer/view/',views.view_customer_profile,name='view_customer_profile'),
    path('customer/profile/delete/',views.delete_customer_profile,name='delete_customer_profile'),
    path('customer/profile/',views.create_or_update_customer_profile,name='create_customer_profile'),
    path('my-products/', views.my_products, name='my_products'),
    path('edit-product/<int:product_id>/', views.edit_product, name='edit_product'),
    path('delete-product/<int:product_id>/', views.delete_product, name='delete_product'),
    path('customer/dashboard/', views.customer_dashboard, name='customer_dashboard'),
    path('customer/order/cancel/<int:order_id>/', views.cancel_order, name='cancel_order'),
    path('customer/notification/read/<int:notification_id>/',views.mark_notification_read,name='mark_notification_read'),
    # Seller Dashboard
    # path('seller/dashboard/', views.seller_dashboard, name='seller_dashboard'),
    # Seller Dashboard
    path('dashboard/', views.seller_dashboard, name='seller_dashboard'),

    # Profile URLs
    path('profile/create/', views.create_profile, name='create_profile'),
    path('profile/edit/<int:id>/', views.edit_profile, name='edit_profile'),
    path('profile/delete/<int:id>/', views.delete_profile, name='delete_profile'),

    # Product URLs
    path('product/edit/<int:product_id>/', views.edit_product, name='edit_product'),
    path('product/delete/<int:product_id>/', views.delete_product, name='delete_product'),
    path('product/<int:id>/', views.product_detail, name='product_detail'),

    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/buy/<int:product_id>/', views.buy_now, name='buy_now'),

    # Orders URLs
    path('order/<int:order_id>/', views.order_details, name='order_details'),

    # Notifications
    path('notification/read/<int:notification_id>/', views.mark_notification_read, name='mark_notification_read'),
   
    

   
 
    
]
   
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

