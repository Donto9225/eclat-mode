from django.contrib import admin
from .models import Category, Product
from .models import Review, Wishlist
admin.site.register(Review)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'stock', 'created_at' if hasattr(Product, 'created_at') else 'id')
    list_filter = ('category',)
    list_editable = ('price', 'stock')
    search_fields = ('name', 'description')