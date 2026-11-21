
# Mock customer database

CUSTOMERS = {
    "101": {
        "name": "Rahul Sharma",
        "email": "rahul@example.com",
        "membership": "Premium",
        "status": "Active"
    },

    "102": {
        "name": "Priya Patel",
        "email": "priya@example.com",
        "membership": "Standard",
        "status": "Active"
    },

    "103": {
        "name": "Arjun Mehta",
        "email": "arjun@example.com",
        "membership": "Premium",
        "status": "Inactive"
    }
}


# Search for a customer using their ID

def customer_lookup(customer_id: str):

    customer = CUSTOMERS.get(str(customer_id))

    if customer is None:
        return {
            "found": False,
            "message": "Customer not found."
        }

    return {
        "found": True,
        "customer": customer
    }
