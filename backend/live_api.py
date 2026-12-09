from contextlib import closing
from decimal import Decimal, InvalidOperation
from uuid import uuid4

from flask import (
    Blueprint,
    jsonify,
    request,
    current_app,
    g
)

from mysql.connector import Error

from backend.db import (
    get_connection,
    get_product,
    update_product_price
)

from backend.lru_cache import LRUCache
from backend.live_events import LiveEventStore


# ==========================================
# INPUT VALIDATION
# ==========================================

def validate_price(value):

    try:
        price = Decimal(str(value))

    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Invalid product price")

    if not price.is_finite():
        raise ValueError("Price must be finite")

    if price <= 0 or price > Decimal("9999999999.99"):
        raise ValueError("Price is outside the allowed range")

    if price != price.quantize(Decimal("0.01")):
        raise ValueError(
            "Price must have at most two decimal places"
        )

    return price


# ==========================================
# LIVE API BLUEPRINT
# ==========================================

def create_live_blueprint():

    live = Blueprint(
        "live",
        __name__,
        url_prefix="/api/live"
    )

    cache = LRUCache(capacity=128)

    event_store = LiveEventStore(
        capacity=10000
    )

    tracked_endpoints = {
        "live.create_product",
        "live.list_products",
        "live.read_product",
        "live.change_price"
    }

    # ======================================
    # ERROR HANDLING
    # ======================================

    def error_response(message, status=400):

        return jsonify({
            "status": "error",
            "message": message
        }), status


    @live.errorhandler(Error)
    def handle_database_error(error):

        current_app.logger.exception(
            "Live API database operation failed"
        )

        if hasattr(g, "live_request_id"):

            record(
                "DB_ERROR",
                {"error_type": type(error).__name__}
            )

        return error_response(
            "Database operation failed",
            500
        )


    # ======================================
    # EVENT RECORDING HELPERS
    # ======================================

    def product_snapshot(product):

        if product is None:
            return None

        return {
            "product_id": product["product_id"],
            "product_name": product["product_name"],
            "price": str(product["price"]),
            "stock_quantity": product["stock_quantity"],
            "version": product["version"]
        }


    def record(operation, payload=None):

        return event_store.record(
            request_id=g.live_request_id,
            operation=operation,
            product_id=g.live_product_id,
            payload=payload
        )


    # ======================================
    # AUTOMATIC REQUEST TRACKING
    # ======================================

    @live.before_request
    def start_request():

        if request.endpoint not in tracked_endpoints:
            return

        g.live_request_id = uuid4().hex

        g.live_product_id = (
            request.view_args or {}
        ).get("product_id")

        g.live_observed_product = None

        record(
            "REQUEST_START",
            {
                "method": request.method,
                "path": request.path
            }
        )


    @live.after_request
    def finish_request(response):

        if not hasattr(g, "live_request_id"):
            return response

        record(
            "REQUEST_END",
            {
                "status_code": response.status_code,
                "observed_product": (
                    g.live_observed_product
                )
            }
        )

        response.headers["X-Request-ID"] = (
            g.live_request_id
        )

        return response


    # ======================================
    # CREATE PRODUCT
    # ======================================

    @live.post("/products")
    def create_product():

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return error_response(
                "A JSON object is required"
            )

        name = data.get("product_name")

        if not isinstance(name, str):
            return error_response(
                "Product name is required"
            )

        name = name.strip()

        if not name or len(name) > 150:
            return error_response(
                "Product name must contain 1 to 150 characters"
            )

        try:
            price = validate_price(data.get("price"))

        except ValueError as error:
            return error_response(str(error))

        stock = data.get("stock_quantity", 0)

        if (
            type(stock) is not int
            or stock < 0
            or stock > 2147483647
        ):
            return error_response(
                "Stock must be a valid non-negative integer"
            )

        with closing(get_connection()) as connection:

            with closing(connection.cursor()) as cursor:

                try:

                    cursor.execute(
                        """
                        INSERT INTO products (
                            product_name,
                            price,
                            stock_quantity
                        )
                        VALUES (%s, %s, %s)
                        """,
                        (name, price, stock)
                    )

                    product_id = cursor.lastrowid

                    connection.commit()

                except Error:

                    connection.rollback()
                    raise

        g.live_product_id = product_id

        record(
            "DB_CREATE",
            {
                "product_name": name,
                "price": str(price),
                "stock_quantity": stock
            }
        )

        product = get_product(product_id)

        record(
            "DB_READ",
            {
                "product": product_snapshot(product)
            }
        )

        return jsonify({
            "status": "success",
            "message": "Product created successfully",
            "product": product
        }), 201


    # ======================================
    # LIST PRODUCTS
    # ======================================

    @live.get("/products")
    def list_products():

        with closing(get_connection()) as connection:

            with closing(
                connection.cursor(dictionary=True)
            ) as cursor:

                cursor.execute(
                    """
                    SELECT
                        product_id,
                        product_name,
                        price,
                        stock_quantity,
                        version
                    FROM products
                    ORDER BY product_id DESC
                    LIMIT 100
                    """
                )

                products = cursor.fetchall()

        record(
            "DB_LIST",
            {"count": len(products)}
        )

        return jsonify({
            "status": "success",
            "total": len(products),
            "products": products
        })


    # ======================================
    # FETCH PRODUCT USING CACHE
    # ======================================

    @live.get("/products/<int:product_id>")
    def read_product(product_id):

        product = cache.get(product_id)

        # Cache hit
        if product is not None:

            snapshot = product_snapshot(product)

            record(
                "CACHE_HIT",
                {"product": snapshot}
            )

            g.live_observed_product = snapshot

            return jsonify({
                "status": "success",
                "source": "CACHE",
                "product": product
            })

        # Cache miss
        record("CACHE_MISS")

        product = get_product(product_id)

        snapshot = product_snapshot(product)

        record(
            "DB_READ",
            {"product": snapshot}
        )

        if product is None:
            return error_response(
                "Product not found",
                404
            )

        # Populate the cache
        cache.put(product_id, product)

        record(
            "CACHE_WRITE",
            {"product": snapshot}
        )

        g.live_observed_product = snapshot

        return jsonify({
            "status": "success",
            "source": "DATABASE",
            "product": product
        })


    # ======================================
    # UPDATE PRODUCT PRICE
    # ======================================

    @live.patch("/products/<int:product_id>/price")
    def change_price(product_id):

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return error_response(
                "A JSON object is required"
            )

        try:
            new_price = validate_price(
                data.get("price")
            )

        except ValueError as error:
            return error_response(str(error))

        updated = update_product_price(
            product_id,
            new_price
        )

        if not updated:
            return error_response(
                "Product not found",
                404
            )

        record(
            "DB_UPDATE",
            {
                "requested_price": str(new_price)
            }
        )

        # Invalidate cache
        cache.delete(product_id)

        record("CACHE_INVALIDATE")

        product = get_product(product_id)

        record(
            "DB_READ",
            {
                "product": product_snapshot(product)
            }
        )

        return jsonify({
            "status": "success",
            "message": "Product price updated",
            "cache_invalidated": True,
            "product": product
        })


    # ======================================
    # LIVE CACHE STATISTICS
    # ======================================

    @live.get("/cache/stats")
    def cache_statistics():

        return jsonify({
            "status": "success",
            "stats": cache.get_stats()
        })


    # ======================================
    # REAL-TIME EVENT STREAM
    # ======================================

    @live.get("/events")
    def get_live_events():

        try:

            after = int(
                request.args.get("after", "0")
            )

            limit = int(
                request.args.get("limit", "100")
            )

            result = event_store.read(
                after=after,
                limit=limit
            )

        except ValueError as error:

            return error_response(str(error))

        return jsonify({
            "status": "success",
            **result
        })


    # ======================================
    # EVENT REPOSITORY STATISTICS
    # ======================================

    @live.get("/events/stats")
    def get_event_statistics():

        return jsonify({
            "status": "success",
            "stats": event_store.get_stats()
        })


    return live