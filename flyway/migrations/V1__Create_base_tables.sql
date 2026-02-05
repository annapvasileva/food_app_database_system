CREATE TYPE photo_extension AS ENUM (
    'jpeg',
    'png',
    'gif',
    'raw',
    'svg',
    'heic'
);

CREATE TABLE IF NOT EXISTS profile_photos (
    photo_id SERIAL PRIMARY KEY,
    photo_url TEXT NOT NULL,
    extension photo_extension NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY,
    first_name VARCHAR(256) NOT NULL,
    last_name VARCHAR(256) NOT NULL,
    nickname VARCHAR(256) NOT NULL UNIQUE,
    mail_address VARCHAR(256) NOT NULL UNIQUE,
    password CHAR(60) NOT NULL,
    phone_number BIGINT,
    user_website_url TEXT,
    profile_photo_id INTEGER UNIQUE REFERENCES profile_photos(photo_id)
);

CREATE TYPE store_department AS ENUM (
    'dairy',
    'produce',
    'meat_and_seafood',
    'deli',
    'frozen_foods',
    'bakery',
    'packaged_foods'
);

CREATE TABLE IF NOT EXISTS ingredients (
    ingredient_id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    store_department store_department
);

CREATE TABLE IF NOT EXISTS ingredient_photos (
    photo_id SERIAL PRIMARY KEY,
    photo_url TEXT NOT NULL,
    extension VARCHAR(10) NOT NULL,
    ingredient_id INTEGER UNIQUE REFERENCES ingredients(ingredient_id)
);

CREATE TYPE recipe_tag AS ENUM (
    'lactose_free',
    'kid_friendly',
    'spicy',
    'sweet',
    'sour',
    'for_special_occasions',
    'go_to',
    'under_30_minutes',
    'dry',
    'moist'
);

CREATE TABLE IF NOT EXISTS recipe_tags (
    recipe_tag_id SERIAL PRIMARY KEY,
    tag recipe_tag NOT NULL
);

