
import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

# Open Food Facts API settings
OFF_URL = "https://world.openfoodfacts.org/api/v3.6/product"

HEADERS = {
    "User-Agent": "PatienceInventoryApp/1.0"
}

# Mock inventory database
inventory = [
    {
        "status": 1,
        "product": {
            "product_name": "Organic Almond Milk",
            "brands": "Silk",
            "quantity": 50,
            "price": 40,
            "barcode": "123456789012",
            "ingredients_text": "Filtered water, almonds, cane sugar, sea salt"
        }
    },
    {
        "status": 2,
        "product": {
            "product_name": "Organic Apple",
            "brands": "Pink Lady",
            "quantity": 50,
            "price": 40,
            "barcode": "123456789012",
            "ingredients_text": "Farm fresh organic apples"
        }
    }
]

next_status = 3

# Fields allowed when adding or updating products
ALLOWED_FIELDS = {
    "product_name",
    "brands",
    "quantity",
    "price",
    "barcode",
    "ingredients_text"
}


# Check that a value is a non-negative number
def valid_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and value >= 0
    )


# Find an inventory item using its status ID
def find_item(status):
    return next(
        (item for item in inventory if item["status"] == status),
        None
    )


# Home route
@app.route("/")
def home():
    return "Hello, Patience!"


# GET: View all inventory items
@app.route("/inventory", methods=["GET"])
def get_inventory():
    return jsonify(inventory), 200


# GET: View one inventory item
@app.route("/inventory/<int:status>", methods=["GET"])
def get_item(status):
    item = find_item(status)

    if item is None:
        return jsonify({"error": "Item not found"}), 404

    return jsonify(item), 200


# POST: Add a new inventory item
@app.route("/inventory", methods=["POST"])
def add_item():
    global next_status

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "A valid JSON object is required"
        }), 400

    product_name = data.get("product_name")

    if not isinstance(product_name, str) or not product_name.strip():
        return jsonify({
            "error": "A valid product_name is required"
        }), 400

    unknown_fields = set(data) - ALLOWED_FIELDS

    if unknown_fields:
        return jsonify({
            "error": "Unknown fields provided",
            "fields": sorted(unknown_fields)
        }), 400

    price = data.get("price", 0)
    quantity = data.get("quantity", 0)

    if not valid_number(price):
        return jsonify({
            "error": "Price must be a non-negative number"
        }), 400

    if not valid_number(quantity):
        return jsonify({
            "error": "Quantity must be a non-negative number"
        }), 400

    new_item = {
        "status": next_status,
        "product": {
            "product_name": product_name.strip(),
            "brands": data.get("brands", ""),
            "quantity": quantity,
            "price": price,
            "barcode": data.get("barcode", ""),
            "ingredients_text": data.get("ingredients_text", "")
        }
    }

    inventory.append(new_item)
    next_status += 1

    return jsonify({
        "message": "Item added successfully",
        "item": new_item
    }), 201


# PATCH: Update an inventory item
@app.route("/inventory/<int:status>", methods=["PATCH"])
def update_item(status):
    item = find_item(status)

    if item is None:
        return jsonify({"error": "Item not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "error": "Valid update data is required"
        }), 400

    unknown_fields = set(data) - ALLOWED_FIELDS

    if unknown_fields:
        return jsonify({
            "error": "Unknown fields provided",
            "fields": sorted(unknown_fields)
        }), 400

    # Validate all values before updating the product
    for key, value in data.items():

        if key == "product_name":
            if not isinstance(value, str) or not value.strip():
                return jsonify({
                    "error": "Product name cannot be empty"
                }), 400

        elif key in ["price", "quantity"]:
            if not valid_number(value):
                return jsonify({
                    "error": f"{key} must be a non-negative number"
                }), 400

        elif not isinstance(value, str):
            return jsonify({
                "error": f"{key} must be text"
            }), 400

    # Apply the updates
    for key, value in data.items():
        if key == "product_name":
            value = value.strip()

        item["product"][key] = value

    return jsonify({
        "message": "Item updated successfully",
        "item": item
    }), 200


# DELETE: Remove an inventory item
@app.route("/inventory/<int:status>", methods=["DELETE"])
def remove_item(status):
    item = find_item(status)

    if item is None:
        return jsonify({"error": "Item not found"}), 404

    inventory.remove(item)

    return jsonify({
        "message": f"Item with status {status} removed successfully"
    }), 200


# GET: Search Open Food Facts using a barcode
@app.route("/off/product/<barcode>", methods=["GET"])
def fetch_product(barcode):

    if not barcode.isdigit():
        return jsonify({
            "error": "Barcode must contain digits only"
        }), 400

    try:
        response = requests.get(
            f"{OFF_URL}/{barcode}.json",
            headers=HEADERS,
            timeout=10
        )

        response.raise_for_status()
        data = response.json()

    # Handle invalid JSON responses
    except ValueError:
        return jsonify({
            "error": "Invalid response from Open Food Facts"
        }), 502

    # Handle request timeout
    except requests.exceptions.Timeout:
        return jsonify({
            "error": "Open Food Facts request timed out"
        }), 504

    # Handle other connection and HTTP errors
    except requests.exceptions.RequestException:
        return jsonify({
            "error": "Could not connect to Open Food Facts"
        }), 502

    # Check whether the product exists
    if not isinstance(data, dict) or data.get("status") != 1:
        return jsonify({
            "error": "Product not found"
        }), 404

    product = data.get("product")

    if not isinstance(product, dict):
        return jsonify({
            "error": "Product not found"
        }), 404

    return jsonify(product), 200


if __name__ == "__main__":
    app.run(debug=True)
