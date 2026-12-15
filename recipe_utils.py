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

def favorite_recipe(recipes):
    """Mark a recipe as favorite based on user selection."""
    try:
        selection = int(input("\nWould you like to add or remove a favorite recipe? Enter 1 for add, 2 for remove: "))
    except ValueError:
        print("Invalid selection.")
        return
    if selection not in [1, 2]:
        print("Invalid selection.")
        return

    if selection == 1:
        try:
            selection = int(input("\nEnter recipe number to favorite: "))
        except ValueError:
            print("Invalid selection.")
            return

        if selection < 1 or selection > len(recipes):
            print("Invalid selection.")
            return

        recipes[selection - 1]['favorite'] = True
        with open("recipes.json", "w", encoding="utf-8") as file:
            json.dump(recipes, file, indent=4)

        print(f"Recipe '{recipes[selection - 1]['name']}' has been marked as favorite.")
    if selection == 2:
        try:
            selection = int(input("\nEnter recipe number to remove from favorites: "))
        except ValueError:
            print("Invalid selection.")
            return

        if selection < 1 or selection > len(recipes):
            print("Invalid selection.")
            return

        recipes[selection - 1]['favorite'] = False
        with open("recipes.json", "w", encoding="utf-8") as file:
            json.dump(recipes, file, indent=4)

        print(f"Recipe '{recipes[selection - 1]['name']}' has been removed from favorites.")