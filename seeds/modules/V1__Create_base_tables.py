from faker import Faker
import random
import time
import hashlib

def seed_base_tables(cursor, seed_count):
    fake = Faker()
    
    def get_unique_nickname(base):
        return f"{base}_{hashlib.md5(str(time.time()).encode()).hexdigest()[:6]}"
    
    def get_unique_email(base):
        return f"{base.split('@')[0]}_{random.randint(1000,9999)}@{base.split('@')[1]}"

    # Profile photos
    extensions = ['jpeg', 'png', 'gif', 'raw', 'svg', 'heic']
    profile_photo_ids = []
    for _ in range(seed_count):
        photo_url = fake.image_url()
        extension = random.choice(extensions)
        cursor.execute("""
            INSERT INTO profile_photos (photo_url, extension)
            VALUES (%s, %s) RETURNING photo_id
        """, (photo_url, extension))
        profile_photo_ids.append(cursor.fetchone()[0])

    # Users
    for i in range(seed_count):
        first_name = fake.first_name()
        last_name = fake.last_name()
        base_nickname = fake.user_name()
        nickname = get_unique_nickname(base_nickname)
        base_email = fake.email()
        mail_address = get_unique_email(base_email)
        password = fake.password(length=60)
        phone_number = fake.random_number(digits=10)
        user_website_url = fake.url()
        profile_photo_id = profile_photo_ids[i]
        cursor.execute("""
            INSERT INTO users (first_name, last_name, nickname, mail_address, password, phone_number, user_website_url, profile_photo_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (first_name, last_name, nickname, mail_address, password, phone_number, user_website_url, profile_photo_id))

    # Ingredients
    departments = ['dairy', 'produce', 'meat_and_seafood', 'deli', 'frozen_foods', 'bakery', 'packaged_foods']
    ingredient_ids = []
    for _ in range(seed_count * 2):
        name = f"{fake.word()}_{random.randint(1, 1000)}"
        department = random.choice(departments)
        cursor.execute("""
            INSERT INTO ingredients (name, store_department)
            VALUES (%s, %s) RETURNING ingredient_id
        """, (name, department))
        ingredient_ids.append(cursor.fetchone()[0])

    # Ingredient photos
    for ingredient_id in ingredient_ids:
        photo_url = fake.image_url()
        extension = random.choice(extensions)
        cursor.execute("""
            INSERT INTO ingredient_photos (photo_url, extension, ingredient_id)
            VALUES (%s, %s, %s)
        """, (photo_url, extension, ingredient_id))

    # Recipe tags
    tags = [
        'lactose_free', 'kid_friendly', 'spicy', 'sweet', 'sour',
        'for_special_occasions', 'go_to', 'under_30_minutes', 'dry', 'moist'
    ]
    for tag in tags:
        cursor.execute("INSERT INTO recipe_tags (tag) VALUES (%s) ON CONFLICT DO NOTHING", (tag,))
