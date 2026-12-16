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


def grocery_list(meal_plan_filename="meal_plan.json", output_filename="grocery_list.txt"):
    """Create an alphabetical text grocery list from a saved meal plan."""
    try:
        with open(meal_plan_filename, encoding="utf-8") as file:
            meal_plan = json.load(file)
    except FileNotFoundError:
        print(f"Error: meal plan file '{meal_plan_filename}' was not found.")
        return False

    totals = {}
    for day, recipe in meal_plan.items():
        if not isinstance(recipe, dict):
            print(f"Error: meal plan entry for {day} must be a recipe object.")
            return False

        ingredients = recipe.get("ingredients")
        if not isinstance(ingredients, list):
            print(f"Error: meal plan entry for {day} must contain an ingredients list.")
            return False

        for index, ingredient in enumerate(ingredients, start=1):
            if not isinstance(ingredient, dict):
                print(f"Error: ingredient {index} for {day} must be an object.")
                return False

            name = ingredient.get("name")
            unit = ingredient.get("unit")
            quantity = ingredient.get("quantity")
            if not isinstance(name, str) or not name.strip():
                print(f"Error: ingredient {index} for {day} must have a name.")
                return False
            if not isinstance(unit, str) or not unit.strip():
                print(f"Error: ingredient '{name}' for {day} must have a unit.")
                return False
            if (
                isinstance(quantity, bool)
                or not isinstance(quantity, (int, float))
                or (isinstance(quantity, float) and not math.isfinite(quantity))
            ):
                print(f"Error: ingredient '{name}' for {day} must have a finite numeric quantity.")
                return False

            normalized_name = name.strip()
            normalized_unit = unit.strip()
            key = (normalized_name.casefold(), normalized_unit.casefold())
            if key in totals:
                try:
                    total = totals[key]["quantity"] + quantity
                except OverflowError:
                    print(f"Error: total quantity for '{normalized_name}' is too large.")
                    return False
                if isinstance(total, float) and not math.isfinite(total):
                    print(f"Error: total quantity for '{normalized_name}' is too large.")
                    return False
                totals[key]["quantity"] = total
            else:
                totals[key] = {
                    "name": normalized_name,
                    "unit": normalized_unit,
                    "quantity": quantity,
                }

    lines = ["Grocery List", "============="]
    if totals:
        for item in sorted(
            totals.values(),
            key=lambda entry: (entry["name"].casefold(), entry["unit"].casefold()),
        ):
            quantity = item["quantity"]
            formatted_quantity = str(quantity) if isinstance(quantity, int) else f"{quantity:g}"
            lines.append(
                f"- {item['name']}: {formatted_quantity} {item['unit']}"
            )
    else:
        lines.append("- No ingredients found.")

    try:
        with open(output_filename, "w", encoding="utf-8") as file:
            file.write("\n".join(lines) + "\n")
    except (OSError, UnicodeError) as error:
        print(f"Error: could not write grocery list to '{output_filename}': {error}.")
        return False

    print(f"Grocery list saved to {output_filename}.")
    return True