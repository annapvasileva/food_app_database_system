import psycopg
from psycopg.rows import dict_row
from typing import List, Dict, Optional


class DatabaseService:
    def __init__(self, dbname: str, user: str, password: str, port: str, host: str = "localhost"):
        self.conn = psycopg.connect(
            dbname=dbname,
            port=port,
            user=user,
            password=password,
            host=host,
            row_factory=dict_row
        )
    
    def close(self):
        self.conn.close()
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict]:
        with self.conn.cursor() as cursor:
            cursor.execute(query, params or ())
            return cursor.fetchall()
    
    def execute_update(self, query: str, params: Optional[tuple] = None) -> None:
        with self.conn.cursor() as cursor:
            cursor.execute(query, params or ())
        self.conn.commit()
    
    def get_top_rated_recipes(self, min_rating: int = 4, limit: int = 10) -> List[Dict]:
        query = """
        SELECT r.recipe_id, r.dish_category, r.cuisine, r.difficulty, 
               AVG(c.rating) as avg_rating, COUNT(c.comment_id) as comment_count,
               u.nickname as author, pp.photo_url as author_photo
        FROM recipes r
        JOIN users u ON r.author_id = u.user_id
        LEFT JOIN comments c ON r.recipe_id = c.recipe_id
        LEFT JOIN profile_photos pp ON u.profile_photo_id = pp.photo_id
        GROUP BY r.recipe_id, u.nickname, pp.photo_url
        HAVING AVG(c.rating) >= %s
        ORDER BY avg_rating DESC, comment_count DESC
        LIMIT %s
        """
        return self.execute_query(query, (min_rating, limit))
    
    def get_shopping_list_ingredients(self, user_id: int) -> List[Dict]:
        query = """
        SELECT i.name, i.store_department, sli.units, sli.number_of_units,
               ip.photo_url as ingredient_photo
        FROM shopping_lists sl
        JOIN shopping_lists_ingredients sli ON sl.shopping_list_id = sli.shopping_list_id
        JOIN ingredients i ON sli.ingredient_id = i.ingredient_id
        LEFT JOIN ingredient_photos ip ON i.ingredient_id = ip.ingredient_id
        WHERE sl.owner_id = %s
        ORDER BY i.store_department, i.name
        """
        return self.execute_query(query, (user_id,))
    
    def search_recipes(self, 
                      cuisine: Optional[str] = None,
                      category: Optional[str] = None,
                      max_time: Optional[int] = None,
                      difficulty: Optional[str] = None,
                      tags: Optional[List[str]] = None,
                      limit: int = 20) -> List[Dict]:
        query = """
        SELECT r.recipe_id, r.dish_category, r.cuisine, r.difficulty,
               r.preparation_time + r.cooking_time as total_time,
               u.nickname as author, rp.photo_url as recipe_photo,
               (SELECT COUNT(*) FROM recipe_likes rl WHERE rl.recipe_id = r.recipe_id) as likes_count,
               (SELECT AVG(rating) FROM comments c WHERE c.recipe_id = r.recipe_id) as avg_rating
        FROM recipes r
        JOIN users u ON r.author_id = u.user_id
        LEFT JOIN recipe_photos rp ON r.recipe_id = rp.recipe_id
        WHERE 1=1
        """
        params = []
        
        if cuisine:
            query += " AND r.cuisine = %s"
            params.append(cuisine)
        
        if category:
            query += " AND r.dish_category = %s"
            params.append(category)
        
        if max_time:
            query += " AND (r.preparation_time + r.cooking_time) <= %s"
            params.append(max_time)
        
        if difficulty:
            query += " AND r.difficulty = %s"
            params.append(difficulty)
        
        if tags:
            query += """
            AND r.recipe_id IN (
                SELECT rrt.recipe_id 
                FROM recipes_recipe_tags rrt
                JOIN recipe_tags rt ON rrt.recipe_tag_id = rt.recipe_tag_id
                WHERE rt.tag = ANY(%s)
                GROUP BY rrt.recipe_id
                HAVING COUNT(DISTINCT rt.tag) = %s
            )
            """
            params.append(tags)
            params.append(len(tags))
        
        query += " ORDER BY likes_count DESC, avg_rating DESC LIMIT %s"
        params.append(limit)
        
        return self.execute_query(query, tuple(params))
    
    def get_recipe_full_info(self, recipe_id: int) -> Dict:
        query = """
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
        WHERE r.recipe_id = %s
        """
        result = self.execute_query(query, (recipe_id,))
        if not result:
            return {}
        
        recipe = dict(result[0])
        
        # Получаем ингредиенты
        ingredients_query = """
        SELECT i.name, i.store_department, ri.units, ri.number_of_units, ri.notes,
               ip.photo_url as ingredient_photo
        FROM recipes_ingredients ri
        JOIN ingredients i ON ri.ingredient_id = i.ingredient_id
        LEFT JOIN ingredient_photos ip ON i.ingredient_id = ip.ingredient_id
        WHERE ri.recipe_id = %s
        ORDER BY i.name
        """
        recipe['ingredients'] = self.execute_query(ingredients_query, (recipe_id,))
        
        # Получаем фотографии рецепта
        photos_query = """
        SELECT photo_url, extension
        FROM recipe_photos
        WHERE recipe_id = %s
        """
        recipe['photos'] = self.execute_query(photos_query, (recipe_id,))
        
        # Получаем комментарии
        comments_query = """
        SELECT c.comment_id, c.date, c.rating, c.body, 
               u.nickname as author_nickname, 
               pp.photo_url as author_photo,
               (SELECT COUNT(*) FROM comment_likes cl WHERE cl.comment_id = c.comment_id) as likes_count,
               (SELECT STRING_AGG(rt.tag::text, ', ') 
                FROM comments_recipe_tags crt
                JOIN recipe_tags rt ON crt.recipe_tag_id = rt.recipe_tag_id
                WHERE crt.comment_id = c.comment_id) as tags
        FROM comments c
        JOIN users u ON c.author_id = u.user_id
        LEFT JOIN profile_photos pp ON u.profile_photo_id = pp.photo_id
        WHERE c.recipe_id = %s
        ORDER BY c.date DESC
        """
        recipe['comments'] = self.execute_query(comments_query, (recipe_id,))
        
        return recipe
    
    def get_user_collections(self, user_id: int) -> List[Dict]:
        query = """
        SELECT rc.collection_id, rc.name, rc.is_public,
               COUNT(rcr.recipe_id) as recipe_count,
               rcp.photo_url as collection_photo
        FROM recipe_collections rc
        LEFT JOIN recipe_collections_recipes rcr ON rc.collection_id = rcr.recipe_collection_id
        LEFT JOIN recipe_collection_photos rcp ON rc.collection_id = rcp.collection_id
        WHERE rc.owner_id = %s
        GROUP BY rc.collection_id, rcp.photo_url
        ORDER BY rc.name
        """
        return self.execute_query(query, (user_id,))
    
    def get_recipes_from_available_products(self, user_id: int, limit: int = 10) -> List[Dict]:
        query = """
        SELECT r.recipe_id, r.dish_category, r.cuisine, 
               r.preparation_time + r.cooking_time as total_time,
               u.nickname as author, rp.photo_url as recipe_photo,
               COUNT(DISTINCT ri.ingredient_id) as total_ingredients,
               COUNT(DISTINCT CASE WHEN api.ingredient_id IS NOT NULL THEN ri.ingredient_id END) as available_ingredients,
               (COUNT(DISTINCT CASE WHEN api.ingredient_id IS NOT NULL THEN ri.ingredient_id END) * 100.0 / 
                COUNT(DISTINCT ri.ingredient_id)) as match_percentage
        FROM recipes r
        JOIN users u ON r.author_id = u.user_id
        JOIN recipes_ingredients ri ON r.recipe_id = ri.recipe_id
        LEFT JOIN available_products_lists apl ON apl.owner_id = %s
        LEFT JOIN available_products_lists_ingredients api 
            ON apl.available_products_list_id = api.available_products_list_id 
            AND ri.ingredient_id = api.ingredient_id
            AND ri.units = api.units
            AND ri.number_of_units <= api.number_of_units
        LEFT JOIN recipe_photos rp ON r.recipe_id = rp.recipe_id
        GROUP BY r.recipe_id, u.nickname, rp.photo_url
        HAVING COUNT(DISTINCT CASE WHEN api.ingredient_id IS NOT NULL THEN ri.ingredient_id END) > 0
        ORDER BY match_percentage DESC, total_ingredients ASC
        LIMIT %s
        """
        return self.execute_query(query, (user_id, limit))
    
    def get_user_activity(self, user_id: int, limit: int = 10) -> Dict:
        result = {}
        
        likes_query = """
        SELECT r.recipe_id, r.dish_category, rl.date, rp.photo_url as recipe_photo
        FROM recipe_likes rl
        JOIN recipes r ON rl.recipe_id = r.recipe_id
        LEFT JOIN recipe_photos rp ON r.recipe_id = rp.recipe_id
        WHERE rl.author_id = %s
        ORDER BY rl.date DESC
        LIMIT %s
        """
        result['recipe_likes'] = self.execute_query(likes_query, (user_id, limit))
        
        # Лайки на комментарии
        comment_likes_query = """
        SELECT c.comment_id, c.recipe_id, c.rating, cl.date, 
               r.dish_category, rp.photo_url as recipe_photo
        FROM comment_likes cl
        JOIN comments c ON cl.comment_id = c.comment_id
        JOIN recipes r ON c.recipe_id = r.recipe_id
        LEFT JOIN recipe_photos rp ON r.recipe_id = rp.recipe_id
        WHERE cl.author_id = %s
        ORDER BY cl.date DESC
        LIMIT %s
        """
        result['comment_likes'] = self.execute_query(comment_likes_query, (user_id, limit))
        
        # Комментарии
        comments_query = """
        SELECT c.comment_id, c.recipe_id, c.rating, c.date, c.body,
               r.dish_category, rp.photo_url as recipe_photo
        FROM comments c
        JOIN recipes r ON c.recipe_id = r.recipe_id
        LEFT JOIN recipe_photos rp ON r.recipe_id = rp.recipe_id
        WHERE c.author_id = %s
        ORDER BY c.date DESC
        LIMIT %s
        """
        result['comments'] = self.execute_query(comments_query, (user_id, limit))
        
        # Попробованные рецепты
        tried_query = """
        SELECT r.recipe_id, r.dish_category, 
               (SELECT MAX(date) FROM comments c WHERE c.recipe_id = r.recipe_id AND c.author_id = %s) as last_tried_date,
               rp.photo_url as recipe_photo
        FROM tried_recipes tr
        JOIN recipes r ON tr.recipe_id = r.recipe_id
        LEFT JOIN recipe_photos rp ON r.recipe_id = rp.recipe_id
        WHERE tr.user_id = %s
        ORDER BY last_tried_date DESC NULLS LAST
        LIMIT %s
        """
        result['tried_recipes'] = self.execute_query(tried_query, (user_id, user_id, limit))
        
        return result
    
    def get_user_subscriptions(self, user_id: int) -> Dict:
        result = {}
        
        subscriptions_query = """
        SELECT u.user_id, u.nickname, u.first_name, u.last_name,
               pp.photo_url as profile_photo,
               (SELECT COUNT(*) FROM recipes r WHERE r.author_id = u.user_id) as recipe_count,
               (SELECT COUNT(*) FROM subscriptions s WHERE s.author_id = u.user_id) as follower_count
        FROM subscriptions s
        JOIN users u ON s.author_id = u.user_id
        LEFT JOIN profile_photos pp ON u.profile_photo_id = pp.photo_id
        WHERE s.subscriber_id = %s
        ORDER BY u.nickname
        """
        result['subscriptions'] = self.execute_query(subscriptions_query, (user_id,))
        
        followers_query = """
        SELECT u.user_id, u.nickname, u.first_name, u.last_name,
               pp.photo_url as profile_photo,
               (SELECT COUNT(*) FROM recipes r WHERE r.author_id = u.user_id) as recipe_count,
               (SELECT COUNT(*) FROM subscriptions s WHERE s.author_id = u.user_id) as follower_count
        FROM subscriptions s
        JOIN users u ON s.subscriber_id = u.user_id
        LEFT JOIN profile_photos pp ON u.profile_photo_id = pp.photo_id
        WHERE s.author_id = %s
        ORDER BY u.nickname
        """
        result['followers'] = self.execute_query(followers_query, (user_id,))
        
        return result
    
    def get_personalized_recommendations(self, user_id: int, limit: int = 10) -> List[Dict]:
        query = """
        WITH user_preferences AS (
            SELECT r.dish_category, COUNT(*) as count
            FROM tried_recipes tr
            JOIN recipes r ON tr.recipe_id = r.recipe_id
            WHERE tr.user_id = %s
            GROUP BY r.dish_category
            ORDER BY count DESC
            LIMIT 3
        ),
        user_liked_tags AS (
            SELECT rt.tag, COUNT(*) as count
            FROM recipe_likes rl
            JOIN recipes_recipe_tags rrt ON rl.recipe_id = rrt.recipe_id
            JOIN recipe_tags rt ON rrt.recipe_tag_id = rt.recipe_tag_id
            WHERE rl.author_id = %s
            GROUP BY rt.tag
            ORDER BY count DESC
            LIMIT 5
        )
        SELECT r.recipe_id, r.dish_category, r.cuisine, r.difficulty,
               r.preparation_time + r.cooking_time as total_time,
               u.nickname as author, rp.photo_url as recipe_photo,
               (SELECT COUNT(*) FROM recipe_likes rl WHERE rl.recipe_id = r.recipe_id) as likes_count,
               (SELECT AVG(rating) FROM comments c WHERE c.recipe_id = r.recipe_id) as avg_rating,
               CASE WHEN r.dish_category IN (SELECT dish_category FROM user_preferences) THEN 1 ELSE 0 END +
               (SELECT COUNT(*) FROM recipes_recipe_tags rrt 
                JOIN recipe_tags rt ON rrt.recipe_tag_id = rt.recipe_tag_id
                WHERE rrt.recipe_id = r.recipe_id AND rt.tag IN (SELECT tag FROM user_liked_tags)) * 0.5 as recommendation_score
        FROM recipes r
        JOIN users u ON r.author_id = u.user_id
        LEFT JOIN recipe_photos rp ON r.recipe_id = rp.recipe_id
        WHERE r.recipe_id NOT IN (SELECT recipe_id FROM tried_recipes WHERE user_id = %s)
        ORDER BY recommendation_score DESC, avg_rating DESC, likes_count DESC
        LIMIT %s
        """
        return self.execute_query(query, (user_id, user_id, user_id, limit))
    
    def get_cuisine_analytics(self) -> List[Dict]:
        query = """
        SELECT 
            r.cuisine,
            COUNT(DISTINCT r.recipe_id) as recipe_count,
            COUNT(DISTINCT r.author_id) as author_count,
            AVG(r.preparation_time + r.cooking_time) as avg_time,
            AVG(r.health_score) as avg_health_score,
            (SELECT AVG(c.rating) 
             FROM comments c 
             WHERE c.recipe_id IN (SELECT recipe_id FROM recipes WHERE cuisine = r.cuisine)) as avg_rating,
            (SELECT COUNT(*) 
             FROM recipe_likes rl 
             WHERE rl.recipe_id IN (SELECT recipe_id FROM recipes WHERE cuisine = r.cuisine)) as total_likes,
            (SELECT STRING_AGG(DISTINCT rt.tag::text, ', ' ORDER BY rt.tag::text)
             FROM recipes_recipe_tags rrt
             JOIN recipe_tags rt ON rrt.recipe_tag_id = rt.recipe_tag_id
             WHERE rrt.recipe_id IN (SELECT recipe_id FROM recipes WHERE cuisine = r.cuisine)
             LIMIT 5) as popular_tags
        FROM recipes r
        WHERE r.cuisine IS NOT NULL
        GROUP BY r.cuisine
        ORDER BY recipe_count DESC
        """
        return self.execute_query(query)