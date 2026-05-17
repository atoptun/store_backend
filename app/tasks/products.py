import asyncio
from celery import shared_task

from app.utils.logger import logger
from app.repos.products import purchase_product


@shared_task(
    bind=True, 
    max_retries=3,
    name="app.tasks.products.purchase_product_task"
)
def purchase_product_task(self, user_id: int, product_id: int, purchased_count: int):
    try:
        purchase_product(
            product_id=product_id,
            quantity=purchased_count
        )
    except Exception as exc:
        countdown = 2 ** (self.request.retries + 1)
        if self.request.retries == self.max_retries:
            logger.error(
                f'Task purchase_product_task failed after maximum ({self.max_retries}) retries.')
        else:
            logger.warning(
                f'Task purchase_product_task failed: {exc}. Retrying in {countdown} seconds...')
        raise self.retry(exc=exc, countdown=countdown)
