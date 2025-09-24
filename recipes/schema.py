import strawberry
from strawberry import auto
from strawberry.types import Info
from strawberry.permission import BasePermission
from typing import List, Optional
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.models import Q
from .models import Ingredient, Recipe, RecipeIngredient
from .serializers import IngredientSerializer, RecipeSerializer

from strawberry.permission import BasePermission
from strawberry.types import Info
from rest_framework.authtoken.models import Token

class IsAuthenticated(BasePermission):
    message = "Authentication required"

    def has_permission(self, source, info: Info, **kwargs) -> bool:
        request = getattr(info.context, "request", None)
        if request is None:
            return False

        # 1) If session auth already populated user, accept it
        user = getattr(request, "user", None)
        if user and getattr(user, "is_authenticated", False):
            return True

        # 2) Look for "Authorization" header: "Token <key>"
        auth = request.META.get("HTTP_AUTHORIZATION", "")
        if not auth:
            return False

        parts = auth.split()
        if len(parts) != 2:
            return False

        scheme, key = parts
        if scheme.lower() != "token":
            return False

        try:
            token = Token.objects.select_related("user").get(key=key)
        except Token.DoesNotExist:
            return False

        if not token.user.is_active:
            return False

        # attach user on request so resolvers can use it
        request.user = token.user
        request.auth = token
        return True


@strawberry.django.type(Ingredient)
class IngredientType:
    id: auto
    name: auto
    description: auto
    unit: auto
    created_at: auto
    updated_at: auto


@strawberry.django.type(Recipe)
class RecipeType:
    id: auto
    title: auto
    description: auto
    instructions: auto
    prep_time: auto
    cook_time: auto
    servings: auto
    created_at: auto
    updated_at: auto

    @strawberry.field
    def ingredients(self) -> List[IngredientType]:
        # Note: this relies on the Django related_name for recipe ingredients
        return self.ingredients.all()

    @strawberry.field
    def ingredient_count(self) -> int:
        return self.ingredients.count()


@strawberry.input
class IngredientInput:
    name: str
    description: Optional[str] = ""
    unit: Optional[str] = "piece"


@strawberry.input
class IngredientUpdateInput:
    id: int
    name: Optional[str] = None
    description: Optional[str] = None
    unit: Optional[str] = None


@strawberry.input
class RecipeIngredientInput:
    ingredient_id: int
    quantity: float
    unit: Optional[str] = ""


@strawberry.input
class RecipeInput:
    title: str
    description: str
    instructions: str
    prep_time: int
    cook_time: int
    servings: Optional[int] = 1
    ingredients: Optional[List[RecipeIngredientInput]] = None


@strawberry.input
class RecipeUpdateInput:
    id: int
    title: Optional[str] = None
    description: Optional[str] = None
    instructions: Optional[str] = None
    prep_time: Optional[int] = None
    cook_time: Optional[int] = None
    servings: Optional[int] = None


@strawberry.type
class Query:
    @strawberry.field(permission_classes=[IsAuthenticated])
    def ingredients(
        self,
        info: Info,
        page: Optional[int] = 1,
        page_size: Optional[int] = 10,
        search: Optional[str] = None,
        unit_filter: Optional[str] = None,
    ) -> List[IngredientType]:
        queryset = Ingredient.objects.filter(created_by=info.context.request.user)

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(description__icontains=search)
            )

        if unit_filter:
            queryset = queryset.filter(unit=unit_filter)

        start = (page - 1) * page_size
        end = start + page_size

        return list(queryset[start:end])

    @strawberry.field(permission_classes=[IsAuthenticated])
    def ingredient(self, info: Info, id: int) -> Optional[IngredientType]:
        try:
            return Ingredient.objects.get(id=id, created_by=info.context.request.user)
        except Ingredient.DoesNotExist:
            return None

    @strawberry.field(permission_classes=[IsAuthenticated])
    def recipes(self, info: Info) -> List[RecipeType]:
        return list(Recipe.objects.filter(created_by=info.context.request.user))

    @strawberry.field(permission_classes=[IsAuthenticated])
    def recipe(self, info: Info, id: int) -> Optional[RecipeType]:
        try:
            return Recipe.objects.get(id=id, created_by=info.context.request.user)
        except Recipe.DoesNotExist:
            return None


@strawberry.type
class Mutation:
    @strawberry.mutation(permission_classes=[IsAuthenticated])
    def create_ingredient(self, info: Info, input: IngredientInput) -> IngredientType:
        serializer = IngredientSerializer(data=strawberry.asdict(input))
        if serializer.is_valid():
            ingredient = serializer.save(created_by=info.context.request.user)
            return ingredient
        else:
            raise Exception(f"Validation error: {serializer.errors}")

    @strawberry.mutation(permission_classes=[IsAuthenticated])
    def update_ingredient(self, info: Info, input: IngredientUpdateInput) -> Optional[IngredientType]:
        try:
            ingredient = Ingredient.objects.get(id=input.id, created_by=info.context.request.user)
            data = {k: v for k, v in strawberry.asdict(input).items() if v is not None and k != "id"}
            serializer = IngredientSerializer(ingredient, data=data, partial=True)
            if serializer.is_valid():
                ingredient = serializer.save()
                return ingredient
            else:
                raise Exception(f"Validation error: {serializer.errors}")
        except Ingredient.DoesNotExist:
            raise Exception("Ingredient not found")

    @strawberry.mutation(permission_classes=[IsAuthenticated])
    def delete_ingredient(self, info: Info, id: int) -> bool:
        try:
            ingredient = Ingredient.objects.get(id=id, created_by=info.context.request.user)
            ingredient.delete()
            return True
        except Ingredient.DoesNotExist:
            return False

    @strawberry.mutation(permission_classes=[IsAuthenticated])
    def create_recipe(self, info: Info, input: RecipeInput) -> RecipeType:
        data = strawberry.asdict(input)
        ingredients_data = data.pop("ingredients", [])

        # Convert ingredients data for serializer
        recipe_ingredients = []
        for ing_data in ingredients_data or []:
            recipe_ingredients.append(
                {
                    "ingredient": ing_data["ingredient_id"],
                    "quantity": ing_data["quantity"],
                    "unit": ing_data.get("unit", ""),
                }
            )

        data["recipe_ingredients"] = recipe_ingredients
        serializer = RecipeSerializer(data=data)

        if serializer.is_valid():
            recipe = serializer.save(created_by=info.context.request.user)
            return recipe
        else:
            raise Exception(f"Validation error: {serializer.errors}")

    @strawberry.mutation(permission_classes=[IsAuthenticated])
    def add_ingredient_to_recipe(
        self, info: Info, recipe_id: int, ingredient_id: int, quantity: float, unit: Optional[str] = ""
    ) -> Optional[RecipeType]:
        try:
            recipe = Recipe.objects.get(id=recipe_id, created_by=info.context.request.user)
            ingredient = Ingredient.objects.get(id=ingredient_id, created_by=info.context.request.user)

            recipe_ingredient, created = RecipeIngredient.objects.get_or_create(
                recipe=recipe, ingredient=ingredient, defaults={"quantity": quantity, "unit": unit}
            )

            if not created:
                recipe_ingredient.quantity = quantity
                recipe_ingredient.unit = unit
                recipe_ingredient.save()

            return recipe
        except (Recipe.DoesNotExist, Ingredient.DoesNotExist):
            return None

    @strawberry.mutation(permission_classes=[IsAuthenticated])
    def remove_ingredient_from_recipe(self, info: Info, recipe_id: int, ingredient_id: int) -> Optional[RecipeType]:
        try:
            recipe = Recipe.objects.get(id=recipe_id, created_by=info.context.request.user)
            RecipeIngredient.objects.filter(recipe=recipe, ingredient_id=ingredient_id).delete()
            return recipe
        except Recipe.DoesNotExist:
            return None


schema = strawberry.Schema(query=Query, mutation=Mutation)
