# recipes/admin_custom.py
from django.contrib import admin
from .models import Ingredient, Recipe, RecipeIngredient

class IngredientAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "unit", "created_at")
    search_fields = ("name",)

class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    extra = 0

class RecipeAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "created_at")
    inlines = [RecipeIngredientInline]



