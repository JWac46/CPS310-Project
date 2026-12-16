"""Utility functions for the Recipe & Meal Planner."""

import json
import math


def load_config(filename):
    """Load application configuration from a JSON file."""
    with open(filename, encoding="utf-8") as file:
        return json.load(file)


def load_recipes(filename):
    """Load recipe data from a JSON file."""
    with open(filename, encoding="utf-8") as file:
        return json.load(file)


def search_by_name(recipes, search_term):
    """Return recipes whose names contain the search term."""
    search_term = search_term.lower()
    return [
        recipe
        for recipe in recipes
        if search_term in recipe["name"].lower()
    ]


def filter_by_category(recipes, category):
    """Return recipes that match the requested category."""
    category = category.lower()
    return [
        recipe
        for recipe in recipes
        if recipe["category"].lower() == category
    ]

def favorite_recipe(recipes, filename="recipes.json"):
    """Mark a recipe as favorite based on user selection."""
    try:
        selection = int(input("\nWould you like to add or remove a favorite recipe? Enter 1 for add, 2 for remove: "))
    except ValueError:
        print("Invalid selection.")
        return
    if selection not in [1, 2]:
        print("Invalid selection.")
        return

    number = int(input("Enter recipe number to add/remove from favorites: "))
    if number < 1 or number > len(recipes):
        print("Invalid selection.")
        return
    recipe = recipes[number - 1]
    recipe['favorite'] = (selection == 1)

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(recipes, file, indent=4)


def seven_day_meal_plan(recipes, filename="meal_plan.json"):
    """Create, save, and return a plan with one recipe for each day."""
    days = ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
    if not recipes:
        print("\nNo recipes available to add to a meal plan.")
        return {}

    print("\nRecipes")
    print("-------")
    for index, recipe in enumerate(recipes, start=1):
        print(f"{index}. {recipe['name']}")

    meal_plan = {}
    for day in days:
        while True:
            try:
                selection = int(input(f"Choose a recipe number for {day}: "))
            except ValueError:
                print("Invalid selection. Enter a recipe number.")
                continue

            if 1 <= selection <= len(recipes):
                meal_plan[day] = recipes[selection - 1]
                break

            print(f"Invalid selection. Choose a number from 1 to {len(recipes)}.")

    print("\n7 Day Meal Plan")
    print("---------------")
    for day, recipe in meal_plan.items():
        print(f"{day}: {recipe['name']}")

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(meal_plan, file, indent=4)
    print(f"\nMeal plan saved to {filename}.")

    return meal_plan


def grocery_list(meal_plan_file="meal_plan.json", output_file="grocery_list.txt"):
    """Create an alphabetized grocery list from a saved meal plan."""
    try:
        with open(meal_plan_file, encoding="utf-8") as file:
            meal_plan = json.load(file)
    except FileNotFoundError:
        print(f"Error: Meal plan file '{meal_plan_file}' was not found.")
        return None
    except json.JSONDecodeError as error:
        print(f"Error: Meal plan file '{meal_plan_file}' contains invalid JSON: {error}")
        return None
    except UnicodeDecodeError as error:
        print(f"Error: Meal plan file '{meal_plan_file}' could not be decoded: {error}")
        return None
    except OSError as error:
        print(f"Error: Could not read meal plan file '{meal_plan_file}': {error}")
        return None

    if not isinstance(meal_plan, dict):
        print("Error: Meal plan must be a JSON object of recipes.")
        return None

    ingredients_by_key = {}
    for day, recipe in meal_plan.items():
        if not isinstance(recipe, dict):
            print(f"Error: Recipe for {day} must be a JSON object.")
            return None

        ingredients = recipe.get("ingredients")
        if not isinstance(ingredients, list):
            print(f"Error: Recipe for {day} must contain an ingredients list.")
            return None

        for index, ingredient in enumerate(ingredients, start=1):
            if not isinstance(ingredient, dict):
                print(f"Error: Ingredient {index} for {day} must be a JSON object.")
                return None

            name = ingredient.get("name")
            unit = ingredient.get("unit")
            quantity = ingredient.get("quantity")
            if not isinstance(name, str) or not name.strip():
                print(f"Error: Ingredient {index} for {day} has an invalid name.")
                return None
            if not isinstance(unit, str) or not unit.strip():
                print(f"Error: Ingredient '{name}' for {day} has an invalid unit.")
                return None
            if (
                isinstance(quantity, bool)
                or not isinstance(quantity, (int, float))
                or not math.isfinite(quantity)
                or quantity < 0
            ):
                print(f"Error: Ingredient '{name}' for {day} has an invalid quantity.")
                return None

            key = (name.strip().casefold(), unit.strip().casefold())
            if key not in ingredients_by_key:
                ingredients_by_key[key] = [name.strip(), unit.strip(), quantity]
            else:
                ingredients_by_key[key][2] += quantity

    rows = sorted(
        ingredients_by_key.values(),
        key=lambda item: (item[0].casefold(), item[1].casefold()),
    )
    lines = ["Grocery List", "============"]
    lines.extend(
        f"- {name}: {quantity:g} {unit}"
        for name, unit, quantity in rows
    )

    try:
        with open(output_file, "w", encoding="utf-8") as file:
            file.write("\n".join(lines) + "\n")
    except OSError as error:
        print(f"Error: Could not write grocery list to '{output_file}': {error}")
        return None

    print(f"Grocery list saved to {output_file}.")
    return rows



