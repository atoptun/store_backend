from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.config import settings
from app.infra.mongo import mongo_server_info, close_mongo_client_async
from app.utils.logger import logger
from app.worker import celery_app

from app.repos import products
from app.schemas.products import ProductPurshaseRequest, ProductPurshaseResponse
from app.tasks.products import purchase_product_task


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code
    logger.info("Starting up...")
    await products.ensure_standard_indexes()
    await products.ensure_products_collection_data()

    yield
    # Shutdown code
    logger.info("Shutting down...")
    await close_mongo_client_async()


app = FastAPI(lifespan=lifespan)


@app.get("/")
async def root():
    return {
        "message": settings.app_name,
        "debug": settings.debug,
        "mongo_url": settings.mongodb_uri,
        "mongo_info": await mongo_server_info()
    }


@app.post("/purchase")
def purchase(payload: ProductPurshaseRequest) -> ProductPurshaseResponse:
    # task = celery_app.send_task(
    #     "app.tasks.products.purchase_product_task",
    #     args=[payload.user_id, payload.product_id, payload.purchased_count]
    # )
    task = purchase_product_task.delay(
        user_id=payload.user_id,
        product_id=payload.product_id,
        purchased_count=payload.purchased_count
    )  # type: ignore
    # result = {'task_id': task.id, 'status': task.status}
    result = {'status': 'success'}

    return ProductPurshaseResponse(**result)


@app.post("/purchase_direct")
async def purchase_direct(payload: ProductPurshaseRequest) -> ProductPurshaseResponse:
    result = await products.purchase_product_async(payload.product_id, payload.purchased_count)

    return ProductPurshaseResponse(**result)
