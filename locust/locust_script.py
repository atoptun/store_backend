from locust import HttpUser, task, between
import random


class HighLoadProductBuyer(HttpUser):
    weight = 1
    wait_time = between(0.01, 0.05)

    @task
    def purchase_product(self):
        product_id = random.choice([41, 42, 43, 44, 45, 46, 47, 48, 49, 50])
        payload = {
            "user_id": random.randint(1, 100000),
            "product_id": product_id,
            "purchased_count": 1
        }
        headers = {"Content-Type": "application/json"}
        self.client.post("/purchase", json=payload, headers=headers)


class HighLoadProductBuyerDirect(HttpUser):
    weight = 1
    wait_time = between(0.01, 0.05)

    @task
    def purchase_product(self):
        product_id = random.choice([41, 42, 43, 44, 45, 46, 47, 48, 49, 50])
        payload = {
            "user_id": random.randint(1, 100000),
            "product_id": product_id,
            "purchased_count": 1
        }
        headers = {"Content-Type": "application/json"}
        self.client.post("/purchase_direct", json=payload, headers=headers)
