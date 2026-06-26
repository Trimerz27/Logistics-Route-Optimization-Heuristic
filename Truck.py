class Truck:

    def __init__(
            self,
            capacity,
            speed,
            packages,
            mileage,
            address,
            depart_time
    ):

        self.capacity = capacity
        self.speed = speed

        # List of package IDs
        self.packages = packages

        self.mileage = mileage
        self.address = address
        self.depart_time = depart_time

        # Current truck time
        self.time = depart_time

        self.route_log = []

    def __str__(self):

        return (
            f"Capacity: {self.capacity}, "
            f"Speed: {self.speed}, "
            f"Mileage: {self.mileage}, "
            f"Address: {self.address}, "
            f"Departure: {self.depart_time}"
        )