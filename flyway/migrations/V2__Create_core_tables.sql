CREATE TYPE difficulty AS ENUM (
    'very_easy',
    'easy',
    'medium',
    'hard',
    'very_hard'
);

CREATE TYPE dish_category as ENUM (
    'breakfast',
    'lunch',
    'dinner',
    'drink',
    'salad',
    'soup',
    'first_course',
    'second_course',
    'dessert'
);

CREATE TYPE cuisine as ENUM (
    'American',
    'Asian',
    'Russian',
    'Italian',
    'French',
    'IndianRed',
    'Mediterranean',
    'Mexican'
);

CREATE TABLE IF NOT EXISTS recipes (
    recipe_id SERIAL PRIMARY KEY,
    author_id INTEGER NOT NULL REFERENCES users(user_id),
    publication_date DATE NOT NULL,
    preparation_time SMALLINT NOT NULL,
    cooking_time SMALLINT NOT NULL,
    health_score SMALLINT NOT NULL,
    difficulty difficulty NOT NULL,
    number_of_servings SMALLINT NOT NULL,
    instructions_url TEXT NOT NULL,
    caloric_content_in_Cal SMALLINT NOT NULL,
    dish_category dish_category NOT NULL,
    cuisine cuisine
);

CREATE TABLE IF NOT EXISTS recipe_photos (
    photo_id SERIAL PRIMARY KEY,
    recipe_id INTEGER NOT NULL REFERENCES recipes(recipe_id),
    photo_url TEXT NOT NULL,
    extension photo_extension NOT NULL
);

CREATE TABLE IF NOT EXISTS shopping_lists (
    shopping_list_id SERIAL PRIMARY KEY,
    owner_id INTEGER UNIQUE NOT NULL REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS available_products_lists (
    available_products_list_id SERIAL PRIMARY KEY,
    owner_id INTEGER UNIQUE NOT NULL REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS recipe_collections (
    collection_id SERIAL PRIMARY KEY,
    owner_id INTEGER NOT NULL REFERENCES users(user_id),
    name TEXT NOT NULL,
    is_public BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS recipe_collection_photos (
    photo_id SERIAL PRIMARY KEY,
    collection_id INTEGER UNIQUE NOT NULL REFERENCES recipe_collections(collection_id),
    photo_url TEXT NOT NULL,
    extension photo_extension NOT NULL
);
