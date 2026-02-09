from django.core.management.base import BaseCommand
from django.utils import timezone
from farmstore.models import Order, OrderItem, Notification
from django.core.mail import send_mail

class Command(BaseCommand):
    help = 'Send delivery reminders to customers and notify sellers'

    def handle(self, *args, **kwargs):
        today = timezone.localdate()  # current date
        orders = Order.objects.filter(delivery_date=today)

        for order in orders:
            # Message for customer with emoji
            customer_message = f"🚚 Hi {order.user.username}, your order #{order.id} will be delivered today. Please be available. 🎉"

            # In-app notification for customer
            Notification.objects.create(
                user=order.user,
                product=None,
                notification_type='delivery',
                message=customer_message
            )

            # Send email to customer
            send_mail(
                subject="Delivery Reminder 🚚",
                message=customer_message,
                from_email='zandrazanil@gmail.com',  # Replace with your email
                recipient_list=[order.user.email],
                fail_silently=False,
            )

            # Notify seller(s) for each product in the order
            for item in order.orderitem_set.all():
                seller_message = f"📦 Hi {item.product.farmer.username}, product {item.product.name} from order #{order.id} will be delivered to {order.user.username} today. ✅"
                
                # In-app notification for seller
                Notification.objects.create(
                    user=item.product.farmer,
                    product=item.product,
                    notification_type='delivery',
                    message=seller_message
                )

                # Optionally, send email to seller
                send_mail(
                    subject="Delivery Reminder for Your Product 📦",
                    message=seller_message,
                    from_email='zandrazanil@gmail.com',
                    recipient_list=[item.product.farmer.email],
                    fail_silently=False,
                )

            self.stdout.write(self.style.SUCCESS(f"Delivery reminders sent for Order #{order.id}"))                     

    
        
        
# class Command(BaseCommand):
#     help = 'Send delivery reminders to customers and notify sellers'

#     def handle(self, *args, **kwargs):
#         today = timezone.localdate()  # current date
#         orders = Order.objects.filter(delivery_date=today)
        
#         for order in orders:  
#             customer_message = f"Hi {order.user.username}, your order #{order.id} will be delivered today. Please be available."

#             # In-app notification for customer
#             Notification.objects.create(
#                 user=order.user,
#                 product=None,
#                 notification_type='delivery',
#                 message=customer_message
#             )
#             # Send email to customer
#             send_mail(
#                 subject="Delivery Reminder",
#                 message=customer_message,
#                 from_email='zandrazanil@gmail.com',  # Replace with your email
#                 recipient_list=[order.user.email],
#                 fail_silently=False,
#             )

#             # Notify seller(s) for each product in the order
#             for item in order.orderitem_set.all():
#                 seller_message = f"Hi {item.product.farmer.username}, product {item.product.name} from order #{order.id} will be delivered to {order.user.username} today."
                
#                 # In-app notification for seller
#                 Notification.objects.create(
#                     user=item.product.farmer,
#                     product=item.product,
#                     notification_type='delivery',
#                     message=seller_message
#                 )

#                 # Optionally, send email to seller
#                 send_mail(
#                     subject="Delivery Reminder for Your Product",
#                     message=seller_message,
#                     from_email='zandrazanil@gmail.com',
#                     recipient_list=[item.product.farmer.email],
#                     fail_silently=False,
#                 )

#             self.stdout.write(self.style.SUCCESS(f"Delivery reminders sent for Order #{order.id}"))
                         
                
                
                
                
            

           