# V5__Create_additional_dependencies_and_notifications.py
import random
from faker import Faker

def seed_additional_dependencies(cursor, seed_count):
    fake = Faker()

    try:
        # Seed tried_recipes
        cursor.execute("SELECT user_id FROM users")
        users = [row[0] for row in cursor.fetchall()]

        cursor.execute("SELECT recipe_id FROM recipes")
        recipes = [row[0] for row in cursor.fetchall()]

        tried_records = []
        for user_id in users:
            tried_sample = random.sample(recipes, k=min(len(recipes), random.randint(0, 5)))
            for recipe_id in tried_sample:
                tried_records.append((user_id, recipe_id))

        for user_id, recipe_id in tried_records:
            cursor.execute("""
                INSERT INTO tried_recipes (user_id, recipe_id)
                VALUES (%s, %s)
                ON CONFLICT DO NOTHING
            """, (user_id, recipe_id))

        # Seed notifications
        for _ in range(seed_count):
            recipient_id = random.choice(users)
            body = fake.sentence(nb_words=10)
            cursor.execute("""
                INSERT INTO notifications (recipient_id, body)
                VALUES (%s, %s)
            """, (recipient_id, body))

        # Seed comments_recipe_tags
        cursor.execute("SELECT comment_id FROM comments")
        comments = [row[0] for row in cursor.fetchall()]

        cursor.execute("SELECT recipe_tag_id FROM recipe_tags")
        recipe_tags = [row[0] for row in cursor.fetchall()]

        for comment_id in comments:
            assigned_tags = random.sample(recipe_tags, k=random.randint(0, 3))
            for tag_id in assigned_tags:
                cursor.execute("""
                    INSERT INTO comments_recipe_tags (comment_id, recipe_tag_id)
                    VALUES (%s, %s)
                    ON CONFLICT DO NOTHING
                """, (comment_id, tag_id))

        # Seed recipes_recipe_tags
        for recipe_id in recipes:
            assigned_tags = random.sample(recipe_tags, k=random.randint(1, 3))
            for tag_id in assigned_tags:
                cursor.execute("""
                    INSERT INTO recipes_recipe_tags (recipe_id, recipe_tag_id)
                    VALUES (%s, %s)
                    ON CONFLICT DO NOTHING
                """, (recipe_id, tag_id))

    except Exception as e:
        print(f"Error in seed_additional_dependencies: {e}")
        raise
