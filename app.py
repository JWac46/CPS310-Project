"""CPS 310 Recipe & Meal Planner starter application."""

from recipe_utils import (
    favorite_recipe,
    filter_by_category,
    grocery_list,
    load_config,
    load_recipes,
    search_by_name,
    seven_day_meal_plan,
)


def display_recipe(recipe):
    """Display one recipe in a readable format."""
    print(f"\n{recipe['name']}")
    print("-" * len(recipe["name"]))
    print(f"Category: {recipe['category']}")
    print(f"Servings: {recipe['servings']}")
    print(f"Prep time: {recipe['prep_time']} minutes")
    print(f"Cook time: {recipe['cook_time']} minutes")
    print("Ingredients:")
    for ingredient in recipe["ingredients"]:
        print(f"- {ingredient['quantity']} {ingredient['unit']} {ingredient['name']}")


def list_recipes(recipes):
    """Display a numbered list of recipe names."""
    if not recipes:
        print("\nNo recipes found.")
        return

    print("\nRecipes")
    print("-------")
    for index, recipe in enumerate(recipes, start=1):
        print(f"{index}. {recipe['name']} ({recipe['category']})")


def choose_recipe(recipes):
    """Prompt the user to select and view a recipe."""
    list_recipes(recipes)
    if not recipes:
        return

    try:
        selection = int(input("\nEnter recipe number: "))
    except ValueError:
        print("Invalid selection.")
        return

    if selection < 1 or selection > len(recipes):
        print("Invalid selection.")
        return

    display_recipe(recipes[selection - 1])




def main():
    """Run the starter Recipe & Meal Planner."""
    config = load_config("config.json")
    recipes = load_recipes(config["recipe_file"])

    while True:
        print(f"\n{config['app_title']}")
        print("=" * len(config["app_title"]))
        print("1. List recipes")
        print("2. Search recipes by name")
        print("3. Filter recipes by category")
        print("4. View recipe details")
        print("5. Favorite recipe")
        print("6. 7 Day Meal Plan")
        print("7. Grocery List")
        print("8. Exit")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            print("\n Would you like to see all recipes or only your favorites?")
            choice = input("Enter '1' for all recipes or '2' for favorites: ").strip().lower()
            if choice not in ["1", "2"]:
                print("Invalid selection. Showing all recipes.")
                choice = "1"
            if choice == "2":
                favorite_recipes = [recipe for recipe in recipes if recipe.get('favorite')]
                list_recipes(favorite_recipes)
            else:
                list_recipes(recipes)
        elif choice == "2":
            term = input("Enter recipe name: ").strip()
            list_recipes(search_by_name(recipes, term))
        elif choice == "3":
            category = input("Enter category: ").strip()
            list_recipes(filter_by_category(recipes, category))
        elif choice == "4":
            choose_recipe(recipes)
        elif choice == "5":
            list_recipes(recipes)
            favorite_recipe(recipes)
        elif choice == "6":
            seven_day_meal_plan(recipes)
        elif choice == "7":
            grocery_list()
        elif choice == "8":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please choose 1-8.")


if __name__ == "__main__":
    main()
