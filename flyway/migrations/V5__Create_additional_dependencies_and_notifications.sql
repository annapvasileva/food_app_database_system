CREATE TABLE IF NOT EXISTS comments_recipe_tags (
    comment_id INTEGER NOT NULL REFERENCES comments(comment_id),
    recipe_tag_id INTEGER NOT NULL REFERENCES recipe_tags(recipe_tag_id),
    PRIMARY KEY (comment_id, recipe_tag_id)
);

CREATE TABLE IF NOT EXISTS recipes_recipe_tags (
    recipe_id INTEGER NOT NULL REFERENCES recipes(recipe_id),
    recipe_tag_id INTEGER NOT NULL REFERENCES recipe_tags(recipe_tag_id),
    PRIMARY KEY (recipe_id, recipe_tag_id)
);

CREATE TABLE IF NOT EXISTS tried_recipes (
    user_id INTEGER NOT NULL REFERENCES users(user_id),
    recipe_id INTEGER NOT NULL REFERENCES recipes(recipe_id),
    PRIMARY KEY (user_id, recipe_id)
);

CREATE TABLE IF NOT EXISTS notifications (
    notification_id SERIAL PRIMARY KEY,
    recipient_id INTEGER NOT NULL REFERENCES users(user_id),
    body TEXT NOT NULL
);