"""Tests for the starter Recipe & Meal Planner."""

import json

from recipe_utils import (
    filter_by_category,
    grocery_list,
    load_config,
    load_recipes,
    search_by_name,
    seven_day_meal_plan,
)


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


def test_seven_day_meal_plan_assigns_and_saves_one_recipe_per_day(
    tmp_path, monkeypatch, capsys
):
    recipes = [
        {"name": "Recipe One"},
        {"name": "Recipe Two"},
    ]
    inputs = iter(["1", "2", "1", "2", "1", "2", "1"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))
    plan_file = tmp_path / "meal_plan.json"

    plan = seven_day_meal_plan(recipes, filename=plan_file)

    assert list(plan) == [
        "Sunday",
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
    ]
    assert [plan[day] for day in plan] == [
        recipes[0],
        recipes[1],
        recipes[0],
        recipes[1],
        recipes[0],
        recipes[1],
        recipes[0],
    ]
    assert json.loads(plan_file.read_text(encoding="utf-8")) == plan
    output = capsys.readouterr().out
    assert "Wednesday: Recipe Two" in output
    assert f"Meal plan saved to {plan_file}." in output


def test_seven_day_meal_plan_reprompts_for_invalid_recipe_number(
    tmp_path, monkeypatch
):
    recipes = [{"name": "Recipe One"}]
    inputs = iter(["not a number", "0"] + ["1"] * 7)
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    plan = seven_day_meal_plan(recipes, filename=tmp_path / "meal_plan.json")

    assert len(plan) == 7
    assert all(recipe is recipes[0] for recipe in plan.values())


def test_seven_day_meal_plan_handles_no_recipes(capsys):
    assert seven_day_meal_plan([]) == {}
    assert "No recipes available" in capsys.readouterr().out


def test_grocery_list_sorts_and_combines_matching_ingredients(tmp_path, capsys):
    meal_plan_file = tmp_path / "meal_plan.json"
    grocery_file = tmp_path / "grocery_list.txt"
    meal_plan_file.write_text(
        json.dumps(
            {
                "Sunday": {
                    "ingredients": [
                        {"name": "Chicken Breast", "quantity": 1.5, "unit": "lb"},
                        {"name": "apples", "quantity": 2, "unit": "whole"},
                    ]
                },
                "Monday": {
                    "ingredients": [
                        {"name": "chicken breast", "quantity": 0.75, "unit": "LB"},
                    ]
                },
            }
        ),
        encoding="utf-8",
    )

    assert grocery_list(meal_plan_file, grocery_file) is True

    contents = grocery_file.read_text(encoding="utf-8")
    assert contents.splitlines() == [
        "Grocery List",
        "=============",
        "- apples: 2 whole",
        "- Chicken Breast: 2.25 lb",
    ]
    assert f"Grocery list saved to {grocery_file}." in capsys.readouterr().out


def test_grocery_list_reports_missing_meal_plan(tmp_path, capsys):
    output_file = tmp_path / "grocery_list.txt"

    assert grocery_list(tmp_path / "missing.json", output_file) is False

    assert "was not found" in capsys.readouterr().out
    assert not output_file.exists()


def test_grocery_list_reports_invalid_meal_plan_data(tmp_path, capsys):
    meal_plan_file = tmp_path / "meal_plan.json"
    meal_plan_file.write_text('{"Sunday": {"ingredients": [{"name": "rice"}]}}', encoding="utf-8")

    assert grocery_list(meal_plan_file, tmp_path / "grocery_list.txt") is False

    assert "must have a unit" in capsys.readouterr().out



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
