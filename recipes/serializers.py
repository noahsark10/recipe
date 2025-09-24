from rest_framework import serializers
from .models import Ingredient, Recipe, RecipeIngredient

class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = ['id', 'name', 'description', 'unit']
        
    def validate_name(self, value):
        if self.instance:
            # Update case - exclude current instance
            if Ingredient.objects.exclude(pk=self.instance.pk).filter(name__iexact=value).exists():
                raise serializers.ValidationError("An ingredient with this name already exists.")
        else:
            # Create case
            if Ingredient.objects.filter(name__iexact=value).exists():
                raise serializers.ValidationError("An ingredient with this name already exists.")
        return value

class RecipeIngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecipeIngredient
        fields = ['ingredient', 'quantity', 'unit']

class RecipeSerializer(serializers.ModelSerializer):
    recipe_ingredients = RecipeIngredientSerializer(many=True, write_only=True, required=False)
    
    class Meta:
        model = Recipe
        fields = ['id', 'title', 'description', 'instructions', 'prep_time', 
                 'cook_time', 'servings', 'recipe_ingredients']
    
    def create(self, validated_data):
        recipe_ingredients_data = validated_data.pop('recipe_ingredients', [])
        recipe = Recipe.objects.create(**validated_data)
        
        for ingredient_data in recipe_ingredients_data:
            RecipeIngredient.objects.create(recipe=recipe, **ingredient_data)
        
        return recipe