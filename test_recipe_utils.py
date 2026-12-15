"""Tests for the starter Recipe & Meal Planner."""

import json

from recipe_utils import filter_by_category, load_config, load_recipes, search_by_name


def test_search_by_name_finds_partial_match():
    recipes = [
        {"name": "Chicken Alfredo", "category": "Dinner"},
        {"name": "Berry Smoothie", "category": "Snack"},
    ]
    result = search_by_name(recipes, "chicken")
    assert result == [{"name": "Chicken Alfredo", "category": "Dinner"}]


def test_search_by_name_is_case_insensitive():
    recipes = [
        {"name": "Chicken Alfredo", "category": "Dinner"},
        {"name": "Berry Smoothie", "category": "Snack"},
    ]
    result = search_by_name(recipes, "SMOOTHIE")
    assert result == [{"name": "Berry Smoothie", "category": "Snack"}]


def test_search_by_name_returns_empty_list_when_no_match():
    recipes = [{"name": "Chicken Alfredo", "category": "Dinner"}]
    assert search_by_name(recipes, "pizza") == []


def test_filter_by_category_returns_matching_recipes():
    recipes = [
        {"name": "Chicken Alfredo", "category": "Dinner"},
        {"name": "Berry Smoothie", "category": "Snack"},
        {"name": "Tomato Pasta", "category": "Dinner"},
    ]
    result = filter_by_category(recipes, "Dinner")
    assert result == [
        {"name": "Chicken Alfredo", "category": "Dinner"},
        {"name": "Tomato Pasta", "category": "Dinner"},
    ]


def test_filter_by_category_is_case_insensitive():
    recipes = [{"name": "Chicken Alfredo", "category": "Dinner"}]
    assert filter_by_category(recipes, "dinner") == [
        {"name": "Chicken Alfredo", "category": "Dinner"}
    ]


def test_load_config_reads_json(tmp_path):
    config_file = tmp_path / "config.json"
    config_file.write_text(
        json.dumps(
            {
                "app_title": "Test Planner",
                "recipe_file": "recipes.json",
                "default_servings": 2,
            }
        ),
        encoding="utf-8",
    )
    result = load_config(config_file)
    assert result["app_title"] == "Test Planner"
    assert result["default_servings"] == 2


def test_load_recipes_reads_json(tmp_path):
    recipe_file = tmp_path / "recipes.json"
    sample = [
        {
            "name": "Test Recipe",
            "category": "Lunch",
            "servings": 2,
            "prep_time": 5,
            "cook_time": 10,
            "ingredients": [],
        }
    ]
    recipe_file.write_text(json.dumps(sample), encoding="utf-8")
    assert load_recipes(recipe_file) == sample

def test_favorite_recipe_marks_as_favorite(tmp_path, monkeypatch):
    recipes = [
        {"name": "Chicken Alfredo", "category": "Dinner", "favorite": False},
        {"name": "Berry Smoothie", "category": "Snack", "favorite": False},
    ]
    recipe_file = tmp_path / "recipes.json"
    recipe_file.write_text(json.dumps(recipes), encoding="utf-8")

    # Simulate user input for adding a favorite
    inputs = iter(["1", "1"])  # Add favorite for recipe 1
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    from recipe_utils import favorite_recipe

    favorite_recipe(recipes, filename=recipe_file)

    # Reload the recipes from the file to check if the favorite was saved
    updated_recipes = json.loads(recipe_file.read_text(encoding="utf-8"))
    assert updated_recipes[0]["favorite"] is True

def test_favorite_recipe_removes_favorite(tmp_path, monkeypatch):
    recipes = [
        {"name": "Chicken Alfredo", "category": "Dinner", "favorite": True},
        {"name": "Berry Smoothie", "category": "Snack", "favorite": False},
    ]
    recipe_file = tmp_path / "recipes.json"
    recipe_file.write_text(json.dumps(recipes), encoding="utf-8")

    # Simulate user input for removing a favorite
    inputs = iter(["2", "1"])  # Remove favorite for recipe 1
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    from recipe_utils import favorite_recipe

    favorite_recipe(recipes, filename=recipe_file)

    # Reload the recipes from the file to check if the favorite was removed
    updated_recipes = json.loads(recipe_file.read_text(encoding="utf-8"))
    assert updated_recipes[0]["favorite"] is False

def test_favorite_recipe_invalid_selection(tmp_path, monkeypatch):
    recipes = [
        {"name": "Chicken Alfredo", "category": "Dinner", "favorite": False},
        {"name": "Berry Smoothie", "category": "Snack", "favorite": False},
    ]
    recipe_file = tmp_path / "recipes.json"
    recipe_file.write_text(json.dumps(recipes), encoding="utf-8")

    # Simulate user input for invalid selection
    inputs = iter(["3"])  # Invalid selection (not 1 or 2)
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    from recipe_utils import favorite_recipe

    favorite_recipe(recipes, filename=recipe_file)

    # Reload the recipes from the file to check if no changes were made
    updated_recipes = json.loads(recipe_file.read_text(encoding="utf-8"))
    assert updated_recipes == recipes  # No changes should be made
