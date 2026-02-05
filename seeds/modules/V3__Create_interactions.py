from faker import Faker
import random
from datetime import timedelta, date

def seed_interactions(cursor, seed_count):
    fake = Faker()

    # Getting all users and recipes
    cursor.execute("SELECT user_id FROM users")
    users = [row[0] for row in cursor.fetchall()]

    cursor.execute("SELECT recipe_id FROM recipes")
    recipes = [row[0] for row in cursor.fetchall()]

    # Comments
    comment_ids = []
    for recipe_id in recipes:
        for _ in range(random.randint(1, 3)):
            author_id = random.choice(users)
            rating = random.randint(0, 5)
            comment_date = fake.date_between(start_date='-1y', end_date='today')
            body = fake.text(max_nb_chars=200)
            cursor.execute("""
                INSERT INTO comments (author_id, recipe_id, date, rating, body)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING comment_id
            """, (author_id, recipe_id, comment_date, rating, body))
            comment_ids.append(cursor.fetchone()[0])

    # Comment Photos
    extensions = ['jpeg', 'png', 'gif', 'raw', 'svg', 'heic']
    for comment_id in comment_ids:
        if random.choice([True, False]):
            cursor.execute("""
                INSERT INTO comment_photos (comment_id, photo_url, extension)
                VALUES (%s, %s, %s)
            """, (comment_id, fake.image_url(), random.choice(extensions)))

    # Recipe Likes
    for recipe_id in recipes:
        likers = random.sample(users, k=random.randint(0, min(len(users), 5)))
        for user_id in likers:
            like_date = fake.date_between(start_date='-1y', end_date='today')
            cursor.execute("""
                INSERT INTO recipe_likes (author_id, recipe_id, date)
                VALUES (%s, %s, %s)
                ON CONFLICT DO NOTHING
            """, (user_id, recipe_id, like_date))

    # Comment Likes
    for comment_id in comment_ids:
        likers = random.sample(users, k=random.randint(0, min(len(users), 5)))
        for user_id in likers:
            like_date = fake.date_between(start_date='-1y', end_date='today')
            cursor.execute("""
                INSERT INTO comment_likes (author_id, comment_id, date)
                VALUES (%s, %s, %s)
                ON CONFLICT DO NOTHING
            """, (user_id, comment_id, like_date))
