CREATE INDEX IF NOT EXISTS idx_recipes_author_id ON recipes(author_id);
CREATE INDEX IF NOT EXISTS idx_recipes_dish_category ON recipes(dish_category);
CREATE INDEX IF NOT EXISTS idx_recipes_cuisine ON recipes(cuisine);
CREATE INDEX IF NOT EXISTS idx_recipes_difficulty ON recipes(difficulty);

CREATE INDEX IF NOT EXISTS idx_users_nickname ON users(nickname);
CREATE INDEX IF NOT EXISTS idx_users_profile_photo_id ON users(profile_photo_id);

CREATE INDEX IF NOT EXISTS idx_comments_recipe_id ON comments(recipe_id);
CREATE INDEX IF NOT EXISTS idx_comments_author_id ON comments(author_id);
CREATE INDEX IF NOT EXISTS idx_comments_rating ON comments(rating);

CREATE INDEX IF NOT EXISTS idx_ingredients_store_department ON ingredients(store_department);
CREATE INDEX IF NOT EXISTS idx_ingredients_name ON ingredients(name);


CREATE INDEX IF NOT EXISTS idx_recipe_likes_author_id ON recipe_likes(author_id);
CREATE INDEX IF NOT EXISTS idx_comment_likes_author_id ON comment_likes(author_id);
CREATE INDEX IF NOT EXISTS idx_tried_recipes_user_id ON tried_recipes(user_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_subscriber_id ON subscriptions(subscriber_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_author_id ON subscriptions(author_id);
CREATE INDEX IF NOT EXISTS idx_recipes_recipe_tags_recipe_id_tag_id ON recipes_recipe_tags(recipe_id, recipe_tag_id);

