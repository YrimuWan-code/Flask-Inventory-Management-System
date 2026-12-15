
import copy
import unittest
from unittest.mock import patch, Mock

import app as inventory_app


class InventoryTestCase(unittest.TestCase):

    def setUp(self):
        inventory_app.app.config["TESTING"] = True
        self.client = inventory_app.app.test_client()

        # Save the original inventory before each test
        self.original_inventory = copy.deepcopy(
            inventory_app.inventory
        )
        self.original_next_status = inventory_app.next_status

    def tearDown(self):
        # Restore inventory after each test
        inventory_app.inventory.clear()
        inventory_app.inventory.extend(self.original_inventory)

        inventory_app.next_status = self.original_next_status

    def test_home_route(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.decode(), "Hello, Patience!")

    def test_get_inventory(self):
        response = self.client.get("/inventory")

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json, list)

    def test_get_existing_item(self):
        response = self.client.get("/inventory/1")

        self.assertEqual(response.status_code, 200)

    def test_get_missing_item(self):
        response = self.client.get("/inventory/999")

        self.assertEqual(response.status_code, 404)

    def test_add_item(self):
        response = self.client.post(
            "/inventory",
            json={
                "product_name": "Test Product",
                "brands": "Test Brand",
                "price": 100,
                "quantity": 10
            }
        )

        self.assertEqual(response.status_code, 201)

    def test_add_item_without_name(self):
        response = self.client.post(
            "/inventory",
            json={
                "price": 100,
                "quantity": 10
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_add_item_with_negative_price(self):
        response = self.client.post(
            "/inventory",
            json={
                "product_name": "Test Product",
                "price": -10,
                "quantity": 5
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_update_item(self):
        response = self.client.patch(
            "/inventory/1",
            json={"price": 150}
        )

        self.assertEqual(response.status_code, 200)

    def test_update_with_unknown_field(self):
        response = self.client.patch(
            "/inventory/1",
            json={"unknown_field": "test"}
        )

        self.assertEqual(response.status_code, 400)

    def test_delete_item(self):
        response = self.client.delete("/inventory/1")

        self.assertEqual(response.status_code, 200)

    def test_delete_missing_item(self):
        response = self.client.delete("/inventory/999")

        self.assertEqual(response.status_code, 404)

    @patch("app.requests.get")
    def test_fetch_product(self, mock_get):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": 1,
            "product": {
                "product_name": "Test Product"
            }
        }

        mock_get.return_value = mock_response

        response = self.client.get("/off/product/123456789012")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json["product_name"],
            "Test Product"
        )


if __name__ == "__main__":
    unittest.main()
