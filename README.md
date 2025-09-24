
Open http://127.0.0.1:8000/graphql/
 in your browser to use GraphiQL IDE
or send requests from Postman/cURL.

Headers (always include):

{
  "Authorization": "Token <your-token>",
  "Content-Type": "application/json"
}

Ingredients API :

Create ingredient
mutation {
  createIngredient(input: { name: "Salt", description: "Fine salt", unit: "grams" }) {
    id
    name
    unit
  }
}

List ingredients
query {
  ingredients(page: 1, pageSize: 5) {
    id
    name
    unit
  }
}

Get ingredient by ID
query {
  ingredient(id: 1) {
    id
    name
    description
    unit
  }
}

Update ingredient
mutation {
  updateIngredient(input: { id: 1, name: "Sea Salt", description: "Coarse sea salt" }) {
    id
    name
    description
  }
}

Delete ingredient
mutation {
  deleteIngredient(id: 1)
}

📖 Recipes API
Create recipe
mutation {
  createRecipe(input: {
    title: "Pancakes",
    description: "Fluffy pancakes",
    instructions: "Mix and fry",
    prepTime: 10,
    cookTime: 5,
    servings: 2
  }) {
    id
    title
  }
}

List recipes
query {
  recipes {
    id
    title
    ingredientCount
    ingredients {
      id
      name
      unit
    }
  }
}

Get recipe by ID
query {
  recipe(id: 1) {
    id
    title
    description
    instructions
    ingredients {
      id
      name
      unit
    }
  }
}

Update recipe
mutation {
  updateRecipe(input: {
    id: 1,
    title: "Pancakes - Updated",
    servings: 4
  }) {
    id
    title
    servings
  }
}

Delete recipe
mutation {
  deleteRecipe(id: 1)
}




Recipe ↔ Ingredient Relations :

Add ingredient to recipe
mutation {
  addIngredientToRecipe(recipeId: 1, ingredientId: 2, quantity: 200, unit: "grams") {
    id
    title
    ingredientCount
  }
}

Remove ingredient from recipe
mutation {
  removeIngredientFromRecipe(recipeId: 1, ingredientId: 2) {
    id
    title
    ingredientCount
  }
}








Example Workflow

Create ingredients:

mutation { createIngredient(input: { name: "Salt", description: "Fine salt", unit: "grams" }) { id name } }
mutation { createIngredient(input: { name: "Eggs", description: "Fresh eggs", unit: "pcs" }) { id name } }


Create recipe:

mutation { createRecipe(input: { title: "Pancakes", description: "Fluffy", instructions: "Mix & fry", prepTime: 10, cookTime: 5, servings: 2 }) { id title } }


Link ingredients:

mutation { addIngredientToRecipe(recipeId: 1, ingredientId: 1, quantity: 200, unit: "grams") { id ingredientCount } }
mutation { addIngredientToRecipe(recipeId: 1, ingredientId: 2, quantity: 2, unit: "pcs") { id ingredientCount } }


Query final recipe:

query {
  recipes {
    id
    title
    ingredientCount
    ingredients {
      id
      name
      unit
    }
  }
}
