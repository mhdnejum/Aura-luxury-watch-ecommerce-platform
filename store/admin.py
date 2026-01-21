from django.contrib import admin
from .models import Brand, Category, Product, Cart, Order


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'for_men', 'for_women']
    list_filter = ['for_men', 'for_women']
    search_fields = ['name']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'brand', 'category', 'show_price', 'created_date']
    list_filter = ['brand', 'category', 'created_date']
    search_fields = ['name', 'brand__name', 'description']

    def show_price(self, obj):
        if obj.sale_price:
            return f"₹{obj.sale_price}  (was ₹{obj.price})"
        return f"₹{obj.price}"
    show_price.short_description = "Price"


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'quantity', 'total_price']
    search_fields = ['user__username', 'product__name']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'product', 'quantity', 'total_amount', 'status', 'ordered_date']
    list_filter = ['status', 'ordered_date']
    search_fields = ['user__username', 'product__name']
    list_editable = ['status']
    ordering = ['-ordered_date']
