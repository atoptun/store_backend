from typing import Optional
from pydantic import BaseModel, Field


class ProductPurshaseRequest(BaseModel):
    user_id: int = Field(..., gt=0, description="ID of the user making the purchase")
    product_id: int = Field(..., gt=0, description="ID of the product being purchased")
    purchased_count: int = Field(..., gt=0, description="Count of products to purchase")


class ProductPurshaseResponse(BaseModel):
    task_id: Optional[str] = Field(None, description="ID of the Celery task processing the purchase")
    status: str = Field(..., description="Status of the purchase operation")
