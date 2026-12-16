"""Utility functions for the Recipe & Meal Planner."""

import json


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