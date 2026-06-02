"""
TraceRoot demo: a tiny "checkout service" instrumented for tracing.

It intentionally contains a bug so the TraceRoot AI agent has something real to
root-cause: average_order_value divides by the number of *paid* items, but the
sample cart contains an unpaid item, so the running total and the divisor drift
apart and an empty discount tier triggers a ZeroDivisionError.

Run it from inside this repo so TraceRoot auto-detects the git context
(repo = ka1kqi/yolo, ref = current commit).

    uv run --no-project --python 3.13 --with-requirements requirements.txt python checkout_service.py
"""

import logging

from dotenv import find_dotenv, load_dotenv

dotenv_path = find_dotenv()
if dotenv_path:
    load_dotenv(dotenv_path)

import traceroot  # noqa: E402
from traceroot import observe  # noqa: E402

traceroot.initialize()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


CART = [
    {"sku": "A-100", "price": 12.50, "paid": True},
    {"sku": "B-200", "price": 7.25, "paid": True},
    {"sku": "C-300", "price": 31.00, "paid": False},  # unpaid -> the trap
]


@observe(name="load_cart", type="tool")
def load_cart() -> list[dict]:
    logger.info("Loading cart with %d items", len(CART))
    return CART


@observe(name="total_paid", type="tool")
def total_paid(cart: list[dict]) -> float:
    # Sums *all* line items, including unpaid ones — first half of the bug.
    total = sum(item["price"] for item in cart)
    logger.info("Computed cart total: %.2f", total)
    return total


@observe(name="count_paid", type="tool")
def count_paid(cart: list[dict]) -> int:
    # Counts only *paid* items — divisor disagrees with the total above.
    paid = [item for item in cart if item["paid"]]
    logger.info("Paid item count: %d", len(paid))
    return len(paid)


@observe(name="average_order_value", type="tool")
def average_order_value(total: float, count: int) -> float:
    # When a promo zeroes the paid count, this raises ZeroDivisionError.
    logger.info("Dividing total %.2f by count %d", total, count)
    return total / count


@observe(name="apply_promo", type="tool")
def apply_promo(cart: list[dict]) -> int:
    # Buggy promo: marks everything unpaid, so count_paid becomes 0 downstream.
    for item in cart:
        item["paid"] = False
    return count_paid(cart)


@observe(name="checkout", type="agent")
def checkout() -> float:
    cart = load_cart()
    total = total_paid(cart)
    paid_count = apply_promo(cart)
    try:
        avg = average_order_value(total, paid_count)
    except ZeroDivisionError:
        logger.error(
            "checkout failed: average_order_value divided by zero (total=%.2f, paid_count=%d)",
            total,
            paid_count,
            exc_info=True,
        )
        raise
    logger.info("Average order value: %.2f", avg)
    return avg


if __name__ == "__main__":
    try:
        checkout()
    except ZeroDivisionError:
        logger.warning("Demo run hit the intentional bug — check the trace in TraceRoot.")
