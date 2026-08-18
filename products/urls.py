from django.urls import path
from . import views


urlpatterns = [
    path('', views.product_list, name='product_list'),
    
    path('signup/', views.signup, name='signup'),
    path(
        '<int:product_id>/',
        views.product_detail,
        name='product_detail'
    ),

    path(
        'category/<int:category_id>/',
        views.product_by_category,
        name='product_by_category'
        
    ),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/toggle/<int:product_id>/', views.wishlist_toggle, name='wishlist_toggle'),
    path('<int:product_id>/review/', views.add_review, name='add_review'),
]