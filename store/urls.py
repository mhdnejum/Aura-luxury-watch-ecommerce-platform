# store/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.user_reg, name='register'),
    path('login/', views.user_log, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('add-cart/<int:product_id>/', views.add_cart, name='add_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('remove/<int:item_id>/', views.remove_cart, name='remove_cart'),
    path('clear-cart/', views.clear_cart, name='clear_cart'),
    path('place-order/', views.place_order, name='place_order'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),


    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('reset-password/<str:uidb64>/<str:token>/', views.reset_password, name='reset_password'),
]