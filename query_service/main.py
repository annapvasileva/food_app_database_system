from service import DatabaseService
import os
import time
import psycopg
from prometheus_client import start_http_server, Summary, Gauge, Counter

QUERY_TIME = Summary('samsung_food_query_duration_seconds', 'Time spent on executing database query', ['query_name'])
QUERY_COUNTER = Counter('total_number_of_queries', 'Total number of queries')

port=os.getenv('POSTGRES_DB_PORT')
dbname=os.getenv('POSTGRES_DB')
user=os.getenv('POSTGRES_USER')
password=os.getenv('POSTGRES_PASSWORD')
host=os.getenv('POSTGRES_CONTAINER_NAME')

QUERIES = {
    "get_top_rated_recipes": """
    SELECT r.recipe_id, r.dish_category, r.cuisine, r.difficulty, 
            AVG(c.rating) as avg_rating, COUNT(c.comment_id) as comment_count,
            u.nickname as author, pp.photo_url as author_photo
    FROM recipes AS r
    JOIN users AS u ON r.author_id = u.user_id
    LEFT JOIN comments AS c ON r.recipe_id = c.recipe_id
    LEFT JOIN profile_photos AS pp ON u.profile_photo_id = pp.photo_id
    GROUP BY r.recipe_id, u.nickname, pp.photo_url
    ORDER BY avg_rating DESC, comment_count DESC
    """,
    "get_recipe_full_info": """
    SELECT 
        r.*,
        u.nickname as author_nickname,
        u.first_name as author_first_name,
        u.last_name as author_last_name,
        pp.photo_url as author_photo,
        (SELECT COUNT(*) FROM recipe_likes rl WHERE rl.recipe_id = r.recipe_id) as likes_count,
        (SELECT AVG(rating) FROM comments c WHERE c.recipe_id = r.recipe_id) as avg_rating,
        (SELECT COUNT(*) FROM comments c WHERE c.recipe_id = r.recipe_id) as comments_count,
        (SELECT STRING_AGG(rt.tag::text, ', ') 
            FROM recipes_recipe_tags rrt
            JOIN recipe_tags rt ON rrt.recipe_tag_id = rt.recipe_tag_id
            WHERE rrt.recipe_id = r.recipe_id) as tags,
        (SELECT COUNT(*) FROM tried_recipes tr WHERE tr.recipe_id = r.recipe_id) as tried_count
    FROM recipes r
    JOIN users u ON r.author_id = u.user_id
    LEFT JOIN profile_photos pp ON u.profile_photo_id = pp.photo_id
    """,
    "get_shopping_list_ingredients":"""
    SELECT i.name, i.store_department, sli.units, sli.number_of_units,
            ip.photo_url as ingredient_photo
    FROM shopping_lists sl
    JOIN shopping_lists_ingredients sli ON sl.shopping_list_id = sli.shopping_list_id
    JOIN ingredients i ON sli.ingredient_id = i.ingredient_id
    LEFT JOIN ingredient_photos ip ON i.ingredient_id = ip.ingredient_id
    ORDER BY i.store_department, i.name
    """,
    "user_activity":"""
    SELECT 
        u.user_id,
        u.nickname,
        COUNT(DISTINCT r.recipe_id) AS recipes_created,
        COUNT(DISTINCT c.comment_id) AS comments_written,
        COUNT(DISTINCT rl.recipe_id) AS recipes_liked,
        COUNT(DISTINCT cl.comment_id) AS comments_liked,
        COUNT(DISTINCT tr.recipe_id) AS recipes_tried,
        COUNT(DISTINCT s.author_id) AS subscriptions,
        COUNT(DISTINCT s2.subscriber_id) AS followers,
        AVG(c2.rating) AS avg_rating_given,
        STRING_AGG(DISTINCT rt.tag::text, ', ' ORDER BY rt.tag::text) AS favorite_tags
    FROM users u
    LEFT JOIN recipes r ON u.user_id = r.author_id
    LEFT JOIN comments c ON u.user_id = c.author_id
    LEFT JOIN recipe_likes rl ON u.user_id = rl.author_id
    LEFT JOIN comment_likes cl ON u.user_id = cl.author_id
    LEFT JOIN tried_recipes tr ON u.user_id = tr.user_id
    LEFT JOIN subscriptions s ON u.user_id = s.subscriber_id
    LEFT JOIN subscriptions s2 ON u.user_id = s2.author_id
    LEFT JOIN comments c2 ON u.user_id = c2.author_id
    LEFT JOIN recipes_recipe_tags rrt ON r.recipe_id = rrt.recipe_id
    LEFT JOIN recipe_tags rt ON rrt.recipe_tag_id = rt.recipe_tag_id
    GROUP BY u.user_id
    ORDER BY recipes_created DESC, comments_written DESC
    LIMIT 100;
    """,
    "recipe_analyses":"""
    SELECT 
        r.recipe_id,
        r.dish_category,
        r.cuisine,
        r.difficulty,
        u.nickname AS author,
        COUNT(DISTINCT ri.ingredient_id) AS ingredient_count,
        COUNT(DISTINCT rp.photo_id) AS photo_count,
        COUNT(DISTINCT c.comment_id) AS comment_count,
        AVG(c.rating) AS avg_rating,
        COUNT(DISTINCT rl.like_id) AS like_count,
        COUNT(DISTINCT tr.user_id) AS tried_count,
        STRING_AGG(DISTINCT i.name, ', ' ORDER BY i.name) AS ingredients,
        STRING_AGG(DISTINCT rt.tag::text, ', ' ORDER BY rt.tag::text) AS tags,
        SUM(ri.number_of_units * 
            CASE ri.units 
                WHEN 'g' THEN 1 
                WHEN 'kg' THEN 1000 
                WHEN 'ml' THEN 1 
                WHEN 'liters' THEN 1000 
                ELSE 0 
            END) / r.number_of_servings AS weight_per_serving_g
    FROM recipes r
    JOIN users u ON r.author_id = u.user_id
    LEFT JOIN recipes_ingredients ri ON r.recipe_id = ri.recipe_id
    LEFT JOIN ingredients i ON ri.ingredient_id = i.ingredient_id
    LEFT JOIN recipe_photos rp ON r.recipe_id = rp.recipe_id
    LEFT JOIN comments c ON r.recipe_id = c.recipe_id
    LEFT JOIN recipe_likes rl ON r.recipe_id = rl.recipe_id
    LEFT JOIN tried_recipes tr ON r.recipe_id = tr.recipe_id
    LEFT JOIN recipes_recipe_tags rrt ON r.recipe_id = rrt.recipe_id
    LEFT JOIN recipe_tags rt ON rrt.recipe_tag_id = rt.recipe_tag_id
    GROUP BY r.recipe_id, u.nickname
    HAVING COUNT(DISTINCT ri.ingredient_id) > 5
    ORDER BY avg_rating DESC, like_count DESC
    LIMIT 50;
    """,
    "ingredient_analyses":"""
    SELECT 
        i.ingredient_id,
        i.name,
        i.store_department,
        COUNT(DISTINCT ri.recipe_id) AS recipe_count,
        COUNT(DISTINCT sli.shopping_list_id) AS shopping_list_count,
        COUNT(DISTINCT api.available_products_list_id) AS available_count,
        (SELECT COUNT(DISTINCT r.author_id) 
        FROM recipes_ingredients ri2
        JOIN recipes r ON ri2.recipe_id = r.recipe_id
        WHERE ri2.ingredient_id = i.ingredient_id) AS author_count,
        (SELECT AVG(r.health_score)
        FROM recipes_ingredients ri3
        JOIN recipes r ON ri3.recipe_id = r.recipe_id
        WHERE ri3.ingredient_id = i.ingredient_id) AS avg_health_score,
        (SELECT STRING_AGG(DISTINCT r.dish_category::text, ', ')
        FROM recipes_ingredients ri4
        JOIN recipes r ON ri4.recipe_id = r.recipe_id
        WHERE ri4.ingredient_id = i.ingredient_id) AS dish_categories
    FROM ingredients i
    LEFT JOIN recipes_ingredients ri ON i.ingredient_id = ri.ingredient_id
    LEFT JOIN shopping_lists_ingredients sli ON i.ingredient_id = sli.ingredient_id
    LEFT JOIN available_products_lists_ingredients api ON i.ingredient_id = api.ingredient_id
    GROUP BY i.ingredient_id
    HAVING COUNT(DISTINCT ri.recipe_id) > 0
    ORDER BY recipe_count DESC, shopping_list_count DESC
    LIMIT 100;
    """,
    "big_query":"""
    WITH recipe_stats AS (
        SELECT 
            r.recipe_id,
            r.dish_category,
            r.cuisine,
            r.difficulty,
            u.user_id,
            u.nickname,
            COUNT(DISTINCT c.comment_id) AS comment_count,
            AVG(c.rating) AS avg_rating,
            COUNT(DISTINCT rl.like_id) AS like_count,
            COUNT(DISTINCT tr.user_id) AS tried_count
        FROM recipes r
        JOIN users u ON r.author_id = u.user_id
        LEFT JOIN comments c ON r.recipe_id = c.recipe_id
        LEFT JOIN recipe_likes rl ON r.recipe_id = rl.recipe_id
        LEFT JOIN tried_recipes tr ON r.recipe_id = tr.recipe_id
        GROUP BY r.recipe_id, u.user_id
    )
    SELECT 
        rs.*,
        ip.photo_url AS ingredient_photo,
        RANK() OVER (PARTITION BY rs.dish_category ORDER BY rs.avg_rating DESC) AS category_rank,
        PERCENT_RANK() OVER (ORDER BY rs.like_count) AS like_percentile,
        (SELECT COUNT(*) 
        FROM recipes r2 
        WHERE r2.author_id = rs.user_id) AS total_recipes_by_author,
        (SELECT STRING_AGG(DISTINCT rt.tag::text, ', ')
        FROM recipes_recipe_tags rrt
        JOIN recipe_tags rt ON rrt.recipe_tag_id = rt.recipe_tag_id
        WHERE rrt.recipe_id = rs.recipe_id) AS tags,
        (SELECT COUNT(DISTINCT ri.ingredient_id)
        FROM recipes_ingredients ri
        WHERE ri.recipe_id = rs.recipe_id) AS ingredient_count
    FROM recipe_stats rs
    LEFT JOIN recipes_ingredients ri ON rs.recipe_id = ri.recipe_id
    LEFT JOIN ingredient_photos ip ON ri.ingredient_id = ip.ingredient_id
    WHERE rs.comment_count > 5
    ORDER BY rs.avg_rating DESC, rs.like_count DESC
    LIMIT 50;
    """,
    "user_and_ingredient_analyses":"""
    SELECT 
        u.user_id,
        u.nickname,
        i.ingredient_id,
        i.name AS ingredient_name,
        COUNT(DISTINCT ri.recipe_id) AS recipes_with_ingredient,
        COUNT(DISTINCT CASE WHEN tr.recipe_id IS NOT NULL THEN ri.recipe_id END) AS tried_recipes_with_ingredient,
        COUNT(DISTINCT sli.shopping_list_id) AS in_shopping_lists,
        COUNT(DISTINCT api.available_products_list_id) AS in_available_lists,
        (SELECT COUNT(DISTINCT r2.recipe_id)
        FROM recipes r2
        JOIN recipes_ingredients ri2 ON r2.recipe_id = ri2.recipe_id
        WHERE r2.author_id = u.user_id AND ri2.ingredient_id = i.ingredient_id) AS authored_recipes_with_ingredient
    FROM users u
    CROSS JOIN ingredients i
    LEFT JOIN recipes_ingredients ri ON i.ingredient_id = ri.ingredient_id
    LEFT JOIN recipes r ON ri.recipe_id = r.recipe_id
    LEFT JOIN tried_recipes tr ON tr.recipe_id = r.recipe_id AND tr.user_id = u.user_id
    LEFT JOIN shopping_lists sl ON sl.owner_id = u.user_id
    LEFT JOIN shopping_lists_ingredients sli ON sl.shopping_list_id = sli.shopping_list_id AND sli.ingredient_id = i.ingredient_id
    LEFT JOIN available_products_lists apl ON apl.owner_id = u.user_id
    LEFT JOIN available_products_lists_ingredients api ON apl.available_products_list_id = api.available_products_list_id AND api.ingredient_id = i.ingredient_id
    GROUP BY u.user_id, i.ingredient_id
    HAVING COUNT(DISTINCT ri.recipe_id) > 0
    ORDER BY u.user_id, recipes_with_ingredient DESC
    LIMIT 200;
    """
}

def execute_query(query):
    start_time = time.time()

    with psycopg.connect(f"postgresql://{user}:{password}@{host}:{port}/{dbname}") as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            _ = cursor.fetchall()

    return time.time() - start_time

def monitor_queries(duration_minutes=5):
    start_time = time.time()
    end_time = start_time + duration_minutes * 60
    while time.time() < end_time:
        for query_name in QUERIES.keys():
            duration = execute_query(QUERIES[query_name])
            QUERY_TIME.labels(query_name=query_name).observe(duration)
            QUERY_COUNTER.inc()

if __name__ == '__main__':
    start_http_server(8000)
    monitor_queries(10)