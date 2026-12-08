from decimal import Decimal


class StaleDataDetector:

    def detect(self, observed, expected):

        # Validate product records
        if observed is None or expected is None:
            raise ValueError("Product data is missing")

        if observed["product_id"] != expected["product_id"]:
            raise ValueError("Product IDs do not match")

        observed_version = observed["version"]
        expected_version = expected["version"]

        # No stale-read violation
        if observed_version >= expected_version:
            return None

        # Calculate price discrepancy
        observed_price = Decimal(str(observed["price"]))
        expected_price = Decimal(str(expected["price"]))

        price_difference = observed_price - expected_price

        # Generate structured bug report
        report = {
            "bug_type": "STALE_READ",
            "status": "DETECTED",

            "product_id": expected["product_id"],
            "product_name": expected["product_name"],

            "observed": {
                "price": str(observed_price),
                "version": observed_version
            },

            "expected": {
                "price": str(expected_price),
                "version": expected_version
            },

            "version_lag": (
                expected_version - observed_version
            ),

            "price_difference": str(price_difference),

            "consistency_rule": (
                "Read must reflect the latest committed "
                "version before the request begins"
            ),

            "message": (
                f"Product {expected['product_id']} "
                f"returned version {observed_version} "
                f"instead of version {expected_version}"
            )
        }

        return report