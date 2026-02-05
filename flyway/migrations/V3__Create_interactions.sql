CREATE TABLE IF NOT EXISTS comments (
    comment_id SERIAL PRIMARY KEY,
    author_id INTEGER NOT NULL REFERENCES users(user_id),
    recipe_id INTEGER NOT NULL REFERENCES recipes(recipe_id),
    date DATE NOT NULL,
    rating SMALLINT NOT NULL CHECK (rating BETWEEN 0 AND 5),
    body TEXT
);

CREATE TABLE IF NOT EXISTS comment_photos (
    photo_id SERIAL PRIMARY KEY,
    comment_id INTEGER NOT NULL REFERENCES comments(comment_id),
    photo_url TEXT NOT NULL,
    extension photo_extension NOT NULL
);

CREATE TABLE IF NOT EXISTS recipe_likes (
    like_id SERIAL PRIMARY KEY,
    author_id INTEGER NOT NULL REFERENCES users(user_id),
    recipe_id INTEGER NOT NULL REFERENCES recipes(recipe_id),
    date DATE NOT NULL,
    UNIQUE (author_id, recipe_id)
);

CREATE TABLE IF NOT EXISTS comment_likes (
    like_id SERIAL PRIMARY KEY,
    author_id INTEGER NOT NULL REFERENCES users(user_id),
    comment_id INTEGER NOT NULL REFERENCES comments(comment_id),
    date DATE NOT NULL,
    UNIQUE (author_id, comment_id)
);