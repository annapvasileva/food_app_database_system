from faker import Faker
import random
from datetime import date

def seed_core_tables(cursor, seed_count):
    fake = Faker()

    # Getting user_ids from database
    cursor.execute("SELECT user_id FROM users")
    users = [row[0] for row in cursor.fetchall()]

    if not users:
        raise ValueError("No users found. Seed base tables first.")

    difficulties = ['very_easy', 'easy', 'medium', 'hard', 'very_hard']
    dish_categories = [
        'breakfast', 'lunch', 'dinner', 'drink', 'salad',
        'soup', 'first_course', 'second_course', 'dessert']
    cuisines = [
        'American', 'Asian', 'Russian', 'Italian', 'French',
        'IndianRed', 'Mediterranean', 'Mexican']

    recipes = []
    for _ in range(seed_count * 2):
        author_id = random.choice(users)
        publication_date = fake.date_between(start_date='-2y', end_date='today')
        prep_time = random.randint(5, 60)
        cook_time = random.randint(10, 90)
        health_score = random.randint(0, 100)
        difficulty = random.choice(difficulties)
        servings = random.randint(1, 8)
        instructions_url = fake.url()
        calories = random.randint(100, 1200)
        category = random.choice(dish_categories)
        cuisine = random.choice(cuisines)

        cursor.execute("""
            INSERT INTO recipes (author_id, publication_date, preparation_time, cooking_time, health_score, difficulty,
                                 number_of_servings, instructions_url, caloric_content_in_Cal, dish_category, cuisine)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING recipe_id
        """, (author_id, publication_date, prep_time, cook_time, health_score, difficulty,
              servings, instructions_url, calories, category, cuisine))

        recipes.append(cursor.fetchone()[0])

    for recipe_id in recipes:
        for _ in range(random.randint(0, 2)):
            cursor.execute("""
                INSERT INTO recipe_photos (recipe_id, photo_url, extension)
                VALUES (%s, %s, %s)
            """, (recipe_id, fake.image_url(), random.choice(['jpeg', 'png', 'gif', 'raw', 'svg', 'heic'])))

    for user_id in users:
        cursor.execute("INSERT INTO shopping_lists (owner_id) VALUES (%s) ON CONFLICT DO NOTHING", (user_id,))
        cursor.execute("INSERT INTO available_products_lists (owner_id) VALUES (%s) ON CONFLICT DO NOTHING", (user_id,))

    for user_id in users:
        name = fake.word().capitalize() + " Collection"
        is_public = random.choice([True, False])
        cursor.execute("""
            INSERT INTO recipe_collections (owner_id, name, is_public)
            VALUES (%s, %s, %s)
            RETURNING collection_id
        """, (user_id, name, is_public))
        collection_id = cursor.fetchone()[0]

        if random.random() < 0.7:
            cursor.execute("""
                INSERT INTO recipe_collection_photos (collection_id, photo_url, extension)
                VALUES (%s, %s, %s)
            """, (collection_id, fake.image_url(), random.choice(['jpeg', 'png', 'gif', 'raw', 'svg', 'heic'])))
