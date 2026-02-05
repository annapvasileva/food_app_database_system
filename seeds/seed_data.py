# seed_database.py
from modules.V1__Create_base_tables import seed_base_tables
from modules.V2__Create_core_tables import seed_core_tables
from modules.V3__Create_interactions import seed_interactions
from modules.V4__Create_linking_tables import seed_linking_tables
from modules.V5__Create_additional_dependencies_and_notifications import seed_additional_dependencies
import os
import psycopg


MIGRATION_ORDER = [
    ("1", seed_base_tables),
    ("2", seed_core_tables),
    ("3", seed_interactions),
    ("4", seed_linking_tables),
    ("5", seed_additional_dependencies),
]


def seed_database():
    db_host = os.getenv('FLYWAY_URL').split('//')[1].split(':')[0]
    db_port = os.getenv('FLYWAY_URL').split(':')[2].split('/')[0]
    db_name = os.getenv('FLYWAY_URL').split('/')[-1]
    db_user = os.getenv('FLYWAY_USER')
    db_password = os.getenv('FLYWAY_PASSWORD')
    seed_count = int(os.getenv('SEED_COUNT', 10))
    migration_version = os.getenv('MIGRATION_VERSION', 'latest')

    conn = psycopg.connect(
        host=db_host,
        port=db_port,
        dbname=db_name,
        user=db_user,
        password=db_password
    )
    cursor = conn.cursor()

    try:
        # Creating table seed_history if it doesn't exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS seed_history (
                version TEXT PRIMARY KEY,
                applied_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)
        
        for version, seed_function in MIGRATION_ORDER:
            if migration_version == 'latest' or int(version) <= int(migration_version):
                cursor.execute("SELECT 1 FROM seed_history WHERE version = %s", (version,))
                already_seeded = cursor.fetchone()
                if already_seeded:
                    print(f"Seed version {version} already applied. Skipping.")
                    continue

                print(f"Applying seed version {version}...")
                seed_function(cursor, seed_count)

                cursor.execute("INSERT INTO seed_history (version) VALUES (%s)", (version,))

        conn.commit()
        print(f"Successfully seeded database with {seed_count} users and related data up to migration {migration_version}")

    except Exception as e:
        conn.rollback()
        print(f"Error seeding database: {e}")
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    if os.getenv('APP_ENV') == 'dev':
        seed_database()