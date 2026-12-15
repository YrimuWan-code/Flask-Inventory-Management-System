
import requests

# Address of the Flask application
url = "http://127.0.0.1:5000"


def get_number(prompt):
    """Ask the user to enter a non-negative whole number."""
    while True:
        try:
            value = int(input(prompt))

            if value < 0:
                print("Please enter a non-negative number.")
                continue

            return value

        except ValueError:
            print("Please enter a valid whole number.")


def show_response(response):
    """Display the response received from the Flask API."""
    try:
        data = response.json()
    except ValueError:
        print("The server returned an invalid response.")
        return

    if response.ok:
        print("\nSuccess!")
    else:
        print(f"\nRequest failed. HTTP status: {response.status_code}")

    print(data)


while True:
    print("\n--- Inventory Menu ---")
    print("1 - View inventory")
    print("2 - Add new item")
    print("3 - Update item price or stock")
    print("4 - Delete product")
    print("5 - Find item on Open Food Facts API")
    print("6 - Quit")

    choice = input("Type a number: ").strip()

    try:
        # View all inventory items
        if choice == "1":
            response = requests.get(
                url + "/inventory",
                timeout=10
            )

            if response.ok:
                items = response.json()

                if not items:
                    print("The inventory is empty.")
                else:
                    for item in items:
                        product = item["product"]

                        print("\n--------------------")
                        print(f"ID: {item['status']}")
                        print(f"Product: {product['product_name']}")
                        print(f"Brand: {product['brands']}")
                        print(f"Price: {product['price']}")
                        print(f"Quantity: {product['quantity']}")
                        print(f"Barcode: {product['barcode']}")
            else:
                show_response(response)

        # Add a new inventory item
        elif choice == "2":
            name = input("Product name: ").strip()

            if not name:
                print("Product name cannot be empty.")
                continue

            brand = input("Brand: ")
            price = get_number("Price: ")
            quantity = get_number("Quantity: ")

            item = {
                "product_name": name,
                "brands": brand,
                "price": price,
                "quantity": quantity
            }

            response = requests.post(
                url + "/inventory",
                json=item,
                timeout=10
            )

            show_response(response)

        # Update an item's price or quantity
        elif choice == "3":
            item_id = get_number("Item status ID to update: ")

            field = input(
                "Type 'price' or 'quantity': "
            ).strip().lower()

            if field not in ["price", "quantity"]:
                print("Please type 'price' or 'quantity'.")
                continue

            new_value = get_number("Enter the new value: ")

            response = requests.patch(
                f"{url}/inventory/{item_id}",
                json={field: new_value},
                timeout=10
            )

            show_response(response)

        # Delete an inventory item
        elif choice == "4":
            item_id = get_number("Item status ID to delete: ")

            response = requests.delete(
                f"{url}/inventory/{item_id}",
                timeout=10
            )

            show_response(response)

        # Search Open Food Facts using a barcode
        elif choice == "5":
            barcode = input("Enter barcode: ").strip()

            if not barcode:
                print("Barcode cannot be empty.")
                continue

            response = requests.get(
                f"{url}/off/product/{barcode}",
                timeout=15
            )

            show_response(response)

        # Exit the application
        elif choice == "6":
            print("Bye!")
            break

        else:
            print("Please pick a number from 1 to 6.")

    except requests.exceptions.Timeout:
        print("The request timed out. Please try again.")

    except requests.exceptions.ConnectionError:
        print("Could not connect to the server.")
        print("Make sure the Flask application is running.")

    except requests.exceptions.RequestException as error:
        print(f"An error occurred: {error}")
