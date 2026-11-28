from fastapi import status


async def test_create_product(client):
  data = {
    "name": "Test Product",
    "price": 100.0,
    "category": "Test Category",
    "stock": 2
  }

  response = await client.post(url="/products", json=data)

  assert response.status_code == status.HTTP_201_CREATED

  assert response.json()["name"] == "Test Product"
  assert response.json()["price"] == 100.0
