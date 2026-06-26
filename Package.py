class Package:
    def __init__(self, ID, address, city, state, zipcode, deadline, weight, status, notes):
        self.ID = ID
        self.address = address
        self.city = city
        self.state = state
        self.zipcode = zipcode
        self.deadline = deadline
        self.weight = weight
        self.status = status
        self.notes = notes
        self.departure_time = None
        self.delivery_time = None

    # This is like toString() in Java
    def __str__(self):
        delivered = (
            self.delivery_time
            if self.delivery_time is not None
            else "Not Delivered"
        )

        return (
            f"ID: {self.ID} | "
            f"Address: {self.address} | "
            f"Deadline: {self.deadline} | "
            f"Status: {self.status} | "
            f"Delivered At: {delivered}"
        )