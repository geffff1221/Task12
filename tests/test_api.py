import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
from peewee import SqliteDatabase

from app import app
from db import ProductModel


@pytest.fixture
def client(tmp_path):
    test_db = SqliteDatabase(str(tmp_path / "test.db"))
    test_db.bind([ProductModel])
    test_db.connect()
    test_db.create_tables([ProductModel])
    test_db.close()

    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_get_products_empty(client):
    response = client.get("/api/products")
    assert response.status_code == 200
    assert response.get_json() == []


def test_create_and_get_product(client):
    response = client.post("/api/products", json={"name": "Apple", "price": 1.5})
    assert response.status_code == 201
    product_id = response.get_json()["productId"]

    response = client.get(f"/api/products/{product_id}")
    assert response.status_code == 200
    assert response.get_json()["name"] == "Apple"


def test_get_product_not_found(client):
    response = client.get("/api/products/9999")
    assert response.status_code == 404


def test_update_product(client):
    product_id = client.post(
        "/api/products", json={"name": "Apple", "price": 1.5}
    ).get_json()["productId"]

    response = client.patch(f"/api/products/{product_id}", json={"name": "Pear"})
    assert response.status_code == 200

    response = client.get(f"/api/products/{product_id}")
    assert response.get_json()["name"] == "Pear"


def test_delete_product(client):
    product_id = client.post(
        "/api/products", json={"name": "Apple", "price": 1.5}
    ).get_json()["productId"]

    response = client.delete(f"/api/products/{product_id}")
    assert response.status_code == 200

    response = client.get(f"/api/products/{product_id}")
    assert response.status_code == 404
