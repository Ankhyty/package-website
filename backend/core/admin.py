from django.contrib import admin
from .models import Category, Manufacturer, Food, Review, ManufacturerEdit, FoodEdit, UserProfile

# 简单的注册模型到admin站点

@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'manufacturer', 'average_price', 'average_score', 'favorite_count','submitter', 'judger', 'submit_time', 'status')
    search_fields = ('name', 'barcode')
    list_filter = ('status', 'category', 'manufacturer')

@admin.register(Manufacturer)
class ManufacturerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'another_name', 'submitter', 'judger', 'submit_time', 'status')
    search_fields = ('name', 'another_name')
    list_filter = ('status',)

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'food', 'user__profile__nickname', 'score', 'submit_time')
    search_fields = ('food__name', 'user__profile__nickname')
    list_filter = ('score',)

@admin.register(ManufacturerEdit)
class ManufacturerEditAdmin(admin.ModelAdmin):
    list_display = ('id', 'manufacturer', 'new_name', 'new_another_name', 'submitter', 'judger', 'submit_time', 'status')
    search_fields = ('manufacturer__name', 'new_name', 'new_another_name')
    list_filter = ('status',)

@admin.register(FoodEdit)
class FoodEditAdmin(admin.ModelAdmin):
    list_display = ('id', 'food', 'new_name', 'submitter', 'judger', 'submit_time', 'status')
    search_fields = ('food__name', 'new_name')
    list_filter = ('status',)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('id','nickname')
    search_fields = ('id', 'nickname')