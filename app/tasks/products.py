import asyncio
from celery import shared_task
from pymongo.errors import OperationFailure, ServerSelectionTimeoutError

from app.utils.logger import logger
from app.repos.products import purchase_product


@shared_task(
    bind=True,
    max_retries=3,
    name="app.tasks.products.purchase_product_task",
    ignore_result=True,
    time_limit=60,
    soft_time_limit=30,
)
def purchase_product_task(self, user_id: int, product_id: int, purchased_count: int):
    task_id = self.request.id
    try:
        # logger.debug(
        #     f'[{task_id}] Starting purchase task: user={user_id}, product={product_id}, count={purchased_count}')
        result = purchase_product(
            product_id=product_id,
            quantity=purchased_count
        )
        # logger.debug(f'[{task_id}] Purchase completed: {result}')
        return result

    except (ServerSelectionTimeoutError, OperationFailure) as exc:
        countdown = 2 ** (self.request.retries + 1)
        if self.request.retries >= self.max_retries:
            logger.error(
                f'[{task_id}] MongoDB error after {self.max_retries} retries. Error: {exc}')
            raise
        else:
            logger.warning(
                f'[{task_id}] MongoDB error (attempt {self.request.retries + 1}/{self.max_retries}): {exc}. Retrying in {countdown}s...')
        raise self.retry(exc=exc, countdown=countdown)

    except Exception as exc:
        logger.error(
            f'[{task_id}] Unexpected error in purchase_product_task: {exc}', exc_info=True)
        raise
