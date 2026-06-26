#####################################################################
# 
# Project: Package Delivery Routing System
#
# Version: 1.1.5
#
# Author: Joel Trimmer
#
# Purpose:
# This application simulates a real-world package delivery system
# using Python data structures and algorithms. The program loads
# package, address, and distance data from CSV files, assigns packages
# to delivery trucks, and optimizes routes using a nearest-neighbor
# heuristic approach.
#
# The system implements a custom chaining hash table for efficient
# package lookup, address normalization for accurate distance mapping,
# and a time-based simulation to track package delivery status,
# truck assignments, and mileage throughout the delivery day.
#
# Technologies:
# Python 3
# CSV Data Processing
# Custom Data Structures
# Greedy Algorithms
# Object-Oriented Programming
#
#####################################################################

import csv
import datetime

# =========================
# GLOBAL DATA & CONSTANTS
# =========================
address_list = []
distance_list = []
address_map = {}  # Deterministic O(1) row index tracker map
HUB_ADDRESS = "4001 South 700 East"

# Time-aware lookups map to ensure a single source of truth without mid-simulation mutation
PACKAGE_ADDRESS_OVERRIDES = {
    9: {
        "cutoff_time": datetime.timedelta(hours=10, minutes=20),
        "early": {"address": "300 State St", "zipcode": "84103"},
        "late": {"address": "410 S State St", "zipcode": "84111"}
    }
}


# =========================
# HELPER: ADDRESS NORMALIZER
# =========================
def normalize_address(address):
    """
    Standardizes address strings by removing business names,
    city/state contexts, and converting to lowercase.
    """
    if not address:
        return ""

    # 1. Basic cleaning: remove newlines and convert to lower
    clean = address.replace('\n', ' ').strip().lower()

    # 2. Remove Salt Lake City/Zip context suffixes often found in WGU files
    if "salt lake city" in clean:
        clean = clean.split("salt lake city")[0].strip()

    # 3. Remove business name prefixes (e.g., "Western Governors University 4001 S...")
    # Logic: The address starts at the first digit found.
    for i, char in enumerate(clean):
        if char.isdigit():
            clean = clean[i:].strip()
            break

    # 4. Normalize directional abbreviations for consistency
    clean = clean.replace("south", "s").replace("north", "n").replace("east", "e").replace("west", "w")

    return clean.strip()


# =========================
# HASH TABLE
# =========================
class ChainingHashTable:
    def __init__(self, initial_capacity=40):
        self.table = [[] for _ in range(initial_capacity)]

    def _get_hash(self, key):
        return int(key) % len(self.table)

    def insert(self, key, item):
        bucket = self._get_hash(key)
        bucket_list = self.table[bucket]
        for kv in bucket_list:
            if kv[0] == key:
                kv[1] = item
                return True
        bucket_list.append([key, item])
        return True

    def lookup(self, key):
        bucket = self._get_hash(key)
        bucket_list = self.table[bucket]
        for kv in bucket_list:
            if kv[0] == key:
                return kv[1]
        return None


package_hash_table = ChainingHashTable()


# =========================
# PACKAGE CLASS
# =========================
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
        self.truck_number = None

    def __str__(self):
        return (f"ID: {self.ID:2} | Address: {self.address:30} | "
                f"Deadline: {self.deadline:10} | Status: {self.status:10}")


# =========================
# TRUCK CLASS
# =========================
class Truck:
    def __init__(self, capacity, speed, packages, mileage, address, depart_time, truck_number):
        self.truck_number = truck_number
        self.capacity = capacity
        self.speed = speed
        self.packages = list(packages)
        self.mileage = mileage
        self.address = address
        self.depart_time = depart_time
        self.time = depart_time
        self.route_log = []


# =========================
# DATA LOADING (NORMALIZATION APPLIED AT SOURCE)
# =========================
def load_package_data(packages_csv, hash_table):
    with open(packages_csv, encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 8:
                p_id = int(row[0].strip())
                p_addr = row[1].strip()
                p_city = row[2].strip()
                p_state = row[3].strip()
                p_zip = row[4].strip()
                p_dead = row[5].strip()
                p_weight = row[6].strip()
                p_notes = row[7].strip()

                # FIX 1: Force normalize package address immediately on load
                clean_addr = normalize_address(p_addr)

                package = Package(p_id, clean_addr, p_city, p_state, p_zip, p_dead, p_weight, "At Hub", p_notes)
                hash_table.insert(package.ID, package)


def load_distance_data(distances_csv, addresses_csv):
    distance_list.clear()
    address_list.clear()
    address_map.clear()

    # Load Distances Matrix
    with open(distances_csv, encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        for row in reader:
            if row:
                distance_list.append(row)

    # Load Addresses List
    with open(addresses_csv, encoding='utf-8-sig') as f:
        reader = csv.reader(f)
        for index, row in enumerate(reader):
            if row:
                # FIX 2: Use global normalizer for consistency in the map keys
                # This ensures the map keys match exactly what packages request
                raw = row[0]
                clean = normalize_address(raw)
                address_list.append(clean)
                address_map[clean] = index


# =========================
# ADDRESS MATCHING LOGIC
# =========================
def get_matrix_index(address_string):
    # FIX 3: Ensure input is normalized before lookup
    clean_target = normalize_address(address_string)

    if clean_target in address_map:
        return address_map[clean_target]

    # Fallback: If specific exact match fails, it usually means the data is broken.
    # But we can try to look for a substring match as a safety net.
    for key, index in address_map.items():
        if clean_target in key or key in clean_target:
            return index

    raise ValueError(f"Address not found in index: {address_string} (Normalized: {clean_target})")


def distance_in_between(a1, a2):
    i1 = get_matrix_index(a1)
    i2 = get_matrix_index(a2)

    # Access matrix safely
    row = distance_list[i1]
    dist = row[i2]

    if dist == '':
        row = distance_list[i2]
        dist = row[i1]

    return float(dist)


# =========================
# DELIVERY SIMULATION
# =========================
def deliver_packages(truck):
    # Pre-normalize the truck's starting address to ensure it matches the map
    truck.address = normalize_address(truck.address)

    undelivered = []
    for pid in truck.packages:
        pkg = package_hash_table.lookup(pid)
        pkg.departure_time = truck.depart_time
        pkg.truck_number = truck.truck_number
        undelivered.append(pkg)

    truck.packages = []

    while len(undelivered) > 0:
        next_pkg = None
        min_dist = float('inf')

        for pkg in undelivered:
            dist = distance_in_between(truck.address, pkg.address)
            if dist < min_dist:
                min_dist = dist
                next_pkg = pkg

        if next_pkg is None:
            break

        undelivered.remove(next_pkg)
        travel_time = datetime.timedelta(hours=min_dist / truck.speed)

        truck.route_log.append([
            truck.address,
            next_pkg.address,
            truck.time,
            truck.time + travel_time,
            min_dist
        ])

        truck.mileage += min_dist
        truck.time += travel_time
        # FIX 4: Ensure truck address state is updated with the safe normalized address
        truck.address = next_pkg.address
        next_pkg.delivery_time = truck.time

    # Return to Hub
    hub_norm = normalize_address(HUB_ADDRESS)
    return_dist = distance_in_between(truck.address, hub_norm)
    return_time = datetime.timedelta(hours=return_dist / truck.speed)

    truck.route_log.append([
        truck.address,
        hub_norm,
        truck.time,
        truck.time + return_time,
        return_dist
    ])

    truck.mileage += return_dist
    truck.time += return_time
    truck.address = hub_norm


# =========================
# DATA LOOKUP HELPERS
# =========================
def get_package_data_at_time(package, check_time):
    # Address overrides logic (Package 9)
    if package.ID in PACKAGE_ADDRESS_OVERRIDES:
        rule = PACKAGE_ADDRESS_OVERRIDES[package.ID]
        if check_time < rule["cutoff_time"]:
            addr = rule["early"]["address"]
            zipc = rule["early"]["zipcode"]
        else:
            addr = rule["late"]["address"]
            zipc = rule["late"]["zipcode"]
        address_display = f"{addr}, {package.city} {zipc}"
    else:
        address_display = f"{package.address}, {package.city} {package.zipcode}"

    # Status logic
    if "Delayed" in package.notes and check_time < datetime.timedelta(hours=9, minutes=5):
        status_display = "Delayed on flight"
    elif package.departure_time is None or check_time < package.departure_time:
        status_display = "At Hub"
    elif package.delivery_time is not None and check_time >= package.delivery_time:
        status_display = "Delivered"
    else:
        status_display = "En Route"

    # Determine delivery time string
    raw_time = None
    if package.delivery_time is not None and check_time >= package.delivery_time:
        raw_time = package.delivery_time

    # Truck logic
    if package.truck_number is not None:
        truck_num = package.truck_number
    else:
        truck_num = "Unassigned"

    if raw_time is not None:
        delivery_time_str = str(raw_time)
    else:
        delivery_time_str = "N/A"
        
    
    # Departure time
    if package.departure_time is not None:
        departure_time_str = str(package.departure_time)
    else:
        departure_time_str = "N/A"

    return {
        "id": package.ID,
        "address": address_display,
        "status": status_display,
        "deadline": package.deadline,
        "truck": truck_num,
        "departure_time": departure_time_str,
        "delivery_time": delivery_time_str,
        "raw_delivery_time": raw_time
    }


def mileage_at_time(truck, check_time):
    total = 0.0
    for leg in truck.route_log:
        # Unpack leg: [start_node, end_node, start_time, end_time, distance]
        start_t = leg[2]
        end_t = leg[3]
        dist = leg[4]

        if check_time >= end_t:
            total += dist
        elif start_t <= check_time < end_t:
            # Interpolate if truck is currently mid-route
            ratio = (check_time - start_t) / (end_t - start_t)
            total += dist * ratio
    return total


# =========================
# MAIN EXECUTION
# =========================

# 1. Load Data
load_package_data("packages.csv", package_hash_table)
load_distance_data("distances.csv", "addresses.csv")

# 2. Setup Trucks
# We use the raw HUB_ADDRESS string, but `deliver_packages` will normalize it instantly.
truck1 = Truck(16, 18, [1, 6, 13, 14, 15, 16, 19, 20, 25, 29, 30, 31, 34, 37, 40], 0.0, HUB_ADDRESS,
               datetime.timedelta(hours=8), 1)
truck2 = Truck(16, 18, [3, 9, 18, 28, 32, 33, 35, 36, 38, 39], 0.0, HUB_ADDRESS,
               datetime.timedelta(hours=10, minutes=20), 2)
truck3 = Truck(16, 18, [2, 4, 5, 7, 8, 10, 11, 12, 17, 21, 22, 23, 24, 26, 27], 0.0, HUB_ADDRESS,
               datetime.timedelta(hours=9, minutes=5), 3)

# 3. Run Simulation
deliver_packages(truck1)
deliver_packages(truck3)
deliver_packages(truck2)


# ========================= #
# USER INTERFACE FUNCTION   #
# ========================= #
def start_ui():
    print("\nWGUPS ROUTING PROGRAM")
    final_total = truck1.mileage + truck2.mileage + truck3.mileage
    print(f"Total Mileage (Final): {final_total:.2f}")

    time_input = input("Enter time (HH:MM AM/PM): ").strip().upper()
    try:
        # Parse HH:MM AM/PM
        time_parts = time_input.split()
        if len(time_parts) != 2:
            raise ValueError
        time_val, period = time_parts
        h, m = map(int, time_val.split(":"))
        if period == "PM" and h < 12:
            h += 12
        elif period == "AM" and h == 12:
            h = 0
        check_time = datetime.timedelta(hours=h, minutes=m)
    except ValueError:
        print("Invalid time format. Use HH:MM AM/PM (e.g. 09:30 AM).")
        return

    choice = input("1 = single package, ALL = all: ").upper()

    if choice == "1":
        try:
            pid_str = input("Package ID: ")
            pid = int(pid_str)
            pkg = package_hash_table.lookup(pid)
            if pkg:
                data = get_package_data_at_time(pkg, check_time)
                # Display only the 5 requested fields
                print(
                    f"Package ID: {data['id']} | "
                    f"Delivery Address: {data['address']} | "
                    f"Delivery Status: {data['status']} | "
                    f"Delivery Deadline: {data['deadline']} | "
                    f"Departure Time: {data['departure_time']} | "
                    f"Delivery Time: {data['delivery_time']} | "
                    f"Truck Number: {data['truck']}"
                )
            else:
                print("Package not found.")
        except ValueError:
            print("Invalid ID.")
    else:
        print(f"\n--- PACKAGE STATUSES AT {time_input} ---")
        # Print Header matching the requested fields
        print(
            f"{'Package ID':<10} | "
            f"{'Delivery Address':<45} | "
            f"{'Delivery Status':<15} | "
            f"{'Delivery Deadline':<17} | "
            f"{'Departure Time':<15} | "
            f"{'Delivery Time':<15} | "
            f"{'Truck Number'}")
        for i in range(1, 41):
            pkg = package_hash_table.lookup(i)
            if pkg:
                data = get_package_data_at_time(pkg, check_time)
                # Print only the 5 requested fields in table layout
                print(
                    f"{data['id']:<10} | "
                    f"{data['address']:<45} | "
                    f"{data['status']:<15} | "
                    f"{data['deadline']:<17} | "
                    f"{data['departure_time']:<15} | "
                    f"{data['delivery_time']:<15} | "
                    f"{data['truck']}"
                )

        m1 = mileage_at_time(truck1, check_time)
        m2 = mileage_at_time(truck2, check_time)
        m3 = mileage_at_time(truck3, check_time)
        print("\nMileage at selected time:")
        print(f"Truck 1: {m1:.2f}")
        print(f"Truck 2: {m2:.2f}")
        print(f"Truck 3: {m3:.2f}")
        print(f"TOTAL: {m1 + m2 + m3:.2f}")


if __name__ == "__main__":
    while True:
        start_ui()
        if input("\nAgain? (y/n): ").lower() != 'y':
            break
