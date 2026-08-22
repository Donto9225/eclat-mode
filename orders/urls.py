from django.urls import path
from . import views

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('success/<int:order_id>/', views.order_success, name='order_success'),
    path('cancel/<int:order_id>/', views.order_cancel, name='order_cancel'),    
    path(
        'webhook/', views.stripe_webhook, name='stripe_webhook'
    ),
    path('dashboard/', views.dashboard, name='dashboard'),
    ]