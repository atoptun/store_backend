from app.infra.mongo import get_mongo_db_sync, get_mongo_db_async
from app.utils.logger import logger


async def ensure_standard_indexes():
    """
    Creates a standard MongoDB index on the products collection on application startup.
    This improves performance for queries filtering by product_id.
    """
    try:
        products_collection = get_mongo_db_async()["products"]

        existing_indexes_cursor = await products_collection.list_indexes()
        existing_indexes = [index async for index in existing_indexes_cursor]
        index_names = [index.get("name") for index in existing_indexes]
        index_name = "product_id_index"
        if index_name not in index_names:
            result = await products_collection.create_index(
                [("product_id", 1)],
                name=index_name,
                unique=True,
            )
            logger.debug(
                f"Created index '{index_name}' on 'products' collection: {result}")
        indexes_info = await products_collection.index_information()
        logger.debug(
            f"Indexes information for 'products' collection: {indexes_info}")

    except Exception as e:
        logger.warning(
            f"Failed to create standard index on 'products' collection: {str(e)}")
        logger.warning(
            "Performance may be degraded. Please check your MongoDB configuration.")


async def ensure_products_collection_data():
    """
    Ensures the products collection has sample data. If the collection is empty, it will be seeded with predefined products.
    If the collection already has data, it will reset the stock of all products to 1,000,000.
    """
    try:
        products_collection = get_mongo_db_async()["products"]
        product = await products_collection.find_one({"product_id": 42})
        if not product:
            sample_products = [
                {
                    "product_id": 41,
                    "name": "Laptop",
                    "stock": 1_000_000,
                    "description": "High-performance laptop",
                },
                {
                    "product_id": 42,
                    "name": "Smartphone",
                    "stock": 1_000_000,
                    "description": "Latest smartphone",
                },
                {
                    "product_id": 43,
                    "name": "Headphones",
                    "stock": 1_000_000,
                    "description": "Wireless headphones",
                },
                {
                    "product_id": 44,
                    "name": "Smartwatch",
                    "stock": 1_000_000,
                    "description": "Stylish smartwatch",
                },
                {
                    "product_id": 45,
                    "name": "Tablet",
                    "stock": 1_000_000,
                    "description": "Portable tablet",
                },
                {
                    "product_id": 46,
                    "name": "Camera",
                    "stock": 1_000_000,
                    "description": "High-resolution camera",
                },
                {
                    "product_id": 47,
                    "name": "Gaming Console",
                    "stock": 1_000_000,
                    "description": "Next-gen gaming console",
                },
                {
                    "product_id": 48,
                    "name": "Bluetooth Speaker",
                    "stock": 1_000_000,
                    "description": "Portable Bluetooth speaker",
                },
                {
                    "product_id": 49,
                    "name": "External Hard Drive",
                    "stock": 1_000_000,
                    "description": "2TB external hard drive",
                },
                {
                    "product_id": 50,
                    "name": "Wireless Mouse",
                    "stock": 1_000_000,
                    "description": "Ergonomic wireless mouse",
                },
            ]
            await products_collection.insert_many(sample_products)
        else:
            await products_collection.update_many({}, {"$set": {"stock": 1_000_000}})
    except Exception as e:
        logger.error(
            f"Error seeding products collection: {str(e)}", exc_info=True)
        raise e


def purchase_product(product_id: int, quantity: int) -> dict[str, str]:
    """
    Purchases a product from the inventory.
    """
    try:
        products_collection = get_mongo_db_sync()["products"]

        # Add explicit timeout for the operation
        product = products_collection.find_one_and_update(
            {
                "product_id": product_id,
                "stock": {"$gte": quantity}
            },
            {
                "$inc": {"stock": -quantity}
            },
            return_document=True
        )
        if not product:
            product_exist = products_collection.find_one(
                {"product_id": product_id})
            if not product_exist:
                logger.warning(f"Product {product_id} not found")
                return {"status": "Product not found"}
            else:
                logger.warning(
                    f"Not enough stock for product {product_id}: requested {quantity}")
                return {"status": "Not enough stock available"}

        # logger.debug(
        #     f"Product {product_id} purchased successfully, new stock: {product['stock']}")
        return {
            "status": "success",
        }
    except Exception as e:
        logger.error(
            f"Error purchasing product {product_id}: {str(e)}", exc_info=True)
        raise


async def purchase_product_async(product_id: int, quantity: int) -> dict[str, str]:
    """
    Purchases a product from the inventory (async).
    """
    try:
        products_collection = get_mongo_db_async()["products"]
        product = await products_collection.find_one_and_update(
            {
                "product_id": product_id,
                "stock": {"$gte": quantity}
            },
            {
                "$inc": {"stock": -quantity}
            },
            return_document=True
        )
        if not product:
            product_exist = await products_collection.find_one(
                {"product_id": product_id})
            if not product_exist:
                return {"status": "Product not found"}
            else:
                return {"status": "Not enough stock available"}

        return {
            "status": "success",
        }
    except Exception as e:
        logger.error(
            f"Error purchasing product (async) {product_id}: {str(e)}", exc_info=True)
        return {"status": "An error occurred during purchase (async)"}
