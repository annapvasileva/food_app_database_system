CREATE TYPE units AS ENUM (
    'liters',
    'inches',
    'pounds',
    'teaspoons',
    'tablespoons',
    'cups',
    'cloves',
    'pieces',
    'g',
    'kg',
    'ml',
    'slices'
);

CREATE TABLE IF NOT EXISTS recipes_ingredients (
    recipe_id INTEGER NOT NULL REFERENCES recipes(recipe_id),
    ingredient_id INTEGER NOT NULL REFERENCES ingredients(ingredient_id),
    units units NOT NULL,
    number_of_units DECIMAL(10,2) NOT NULL,
    notes TEXT,
    PRIMARY KEY (recipe_id, ingredient_id)
);

CREATE TABLE IF NOT EXISTS subscriptions (
    subscriber_id INTEGER NOT NULL REFERENCES users(user_id),
    author_id INTEGER NOT NULL REFERENCES users(user_id),
    PRIMARY KEY (subscriber_id, author_id)
);

CREATE TABLE IF NOT EXISTS recipe_collections_recipes (
    recipe_collection_id INTEGER NOT NULL REFERENCES recipe_collections(collection_id),
    recipe_id INTEGER NOT NULL REFERENCES recipes(recipe_id),
    PRIMARY KEY (recipe_collection_id, recipe_id)
);

CREATE TABLE IF NOT EXISTS shopping_lists_ingredients (
    shopping_list_id INTEGER NOT NULL REFERENCES shopping_lists(shopping_list_id),
    ingredient_id INTEGER NOT NULL REFERENCES ingredients(ingredient_id),
    units units NOT NULL,
    number_of_units DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (shopping_list_id, ingredient_id)
);

CREATE TABLE IF NOT EXISTS available_products_lists_ingredients (
    available_products_list_id INTEGER NOT NULL REFERENCES available_products_lists(available_products_list_id),
    ingredient_id INTEGER NOT NULL REFERENCES ingredients(ingredient_id),
    units units NOT NULL,
    number_of_units DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (available_products_list_id, ingredient_id)
);