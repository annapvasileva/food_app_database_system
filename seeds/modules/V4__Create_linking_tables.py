from faker import Faker
import random

def seed_linking_tables(cursor, seed_count):
    fake = Faker()

    # Getting all recipes and ingredients
    cursor.execute("SELECT recipe_id FROM recipes")
    recipe_ids = [row[0] for row in cursor.fetchall()]

    cursor.execute("SELECT ingredient_id FROM ingredients")
    ingredient_ids = [row[0] for row in cursor.fetchall()]

    cursor.execute("SELECT user_id FROM users")
    user_ids = [row[0] for row in cursor.fetchall()]

    units_enum = [
        'liters', 'inches', 'pounds', 'teaspoons', 'tablespoons', 'cups',
        'cloves', 'pieces', 'g', 'kg', 'ml', 'slices'
    ]

    # Seeding recipes_ingredients
    for recipe_id in recipe_ids:
        used_ingredients = random.sample(ingredient_ids, k=random.randint(2, 5))
        for ingredient_id in used_ingredients:
            unit = random.choice(units_enum)
            quantity = round(random.uniform(0.1, 2.5), 2)
            note = fake.sentence()
            cursor.execute("""
                INSERT INTO recipes_ingredients (recipe_id, ingredient_id, units, number_of_units, notes)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT DO NOTHING
            """, (recipe_id, ingredient_id, unit, quantity, note))

    # Seeding subscriptions
    for user_id in user_ids:
        followed = random.sample([u for u in user_ids if u != user_id], k=random.randint(0, 3))
        for author_id in followed:
            cursor.execute("""
                INSERT INTO subscriptions (subscriber_id, author_id)
                VALUES (%s, %s)
                ON CONFLICT DO NOTHING
            """, (user_id, author_id))

    # recipe_collections_recipes
    cursor.execute("SELECT collection_id FROM recipe_collections")
    collection_ids = [row[0] for row in cursor.fetchall()]
    for collection_id in collection_ids:
        selected_recipes = random.sample(recipe_ids, k=random.randint(1, 4))
        for recipe_id in selected_recipes:
            cursor.execute("""
                INSERT INTO recipe_collections_recipes (recipe_collection_id, recipe_id)
                VALUES (%s, %s)
                ON CONFLICT DO NOTHING
            """, (collection_id, recipe_id))

    # shopping_lists_ingredients
    cursor.execute("SELECT shopping_list_id FROM shopping_lists")
    shopping_list_ids = [row[0] for row in cursor.fetchall()]
    for list_id in shopping_list_ids:
        selected_ingredients = random.sample(ingredient_ids, k=random.randint(2, 5))
        for ingredient_id in selected_ingredients:
            unit = random.choice(units_enum)
            quantity = round(random.uniform(1.0, 5.0), 2)
            cursor.execute("""
                INSERT INTO shopping_lists_ingredients (shopping_list_id, ingredient_id, units, number_of_units)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT DO NOTHING
            """, (list_id, ingredient_id, unit, quantity))

    # available_products_lists_ingredients
    cursor.execute("SELECT available_products_list_id FROM available_products_lists")
    available_list_ids = [row[0] for row in cursor.fetchall()]
    for list_id in available_list_ids:
        selected_ingredients = random.sample(ingredient_ids, k=random.randint(2, 5))
        for ingredient_id in selected_ingredients:
            unit = random.choice(units_enum)
            quantity = round(random.uniform(0.5, 3.0), 2)
            cursor.execute("""
                INSERT INTO available_products_lists_ingredients (available_products_list_id, ingredient_id, units, number_of_units)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT DO NOTHING
            """, (list_id, ingredient_id, unit, quantity))
