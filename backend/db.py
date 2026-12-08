import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv


# Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def get_connection():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3308")),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE")
    )

    return connection


def get_product(product_id):
    with get_connection() as connection:
        with connection.cursor(dictionary=True) as cursor:
            query = """
                SELECT product_id, product_name, price,
                       stock_quantity, version
                FROM products
                WHERE product_id = %s
            """

            cursor.execute(query, (product_id,))
            product = cursor.fetchone()

            return product

def update_product_price(product_id, new_price):

    with get_connection() as connection:

        with connection.cursor() as cursor:

            query = """
                UPDATE products
                SET price = %s,
                    version = version + 1
                WHERE product_id = %s
            """

            try:

                cursor.execute(
                    query,
                    (new_price, product_id)
                )

                updated = cursor.rowcount > 0

                connection.commit()

                return updated

            except Exception:

                connection.rollback()

                raise


if __name__ == "__main__":
    product = get_product(1)
    print(product)