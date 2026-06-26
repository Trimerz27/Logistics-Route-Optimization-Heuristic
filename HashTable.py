class ChainingHashTable:
    # Step 1: Initialize the table with a default size (e.g., 10 or 40)
    def __init__(self, initial_capacity=40):
        # Create a list of empty lists (buckets)
        self.table = []
        for i in range(initial_capacity):
            self.table.append([])

    # Step 2: Create a hash key
    def _get_hash(self, key):
        return int(key) % len(self.table)

    # Step 3: Insert or update an item
    def insert(self, key, item):
        # Find the bucket where this key should go
        bucket = self._get_hash(key)
        bucket_list = self.table[bucket]

        # If the key already exists, update it
        for kv in bucket_list:
            if kv[0] == key:
                kv[1] = item
                return True

        # If it doesn't exist, append the [key, item] pair
        key_value = [key, item]
        bucket_list.append(key_value)
        return True

    # Step 4: Lookup/Search for an item by key
    def lookup(self, key):
        bucket = self._get_hash(key)
        bucket_list = self.table[bucket]

        for kv in bucket_list:
            if kv[0] == key:
                return kv[1]  # Returns the Package object
        return None

    # Add this to your ChainingHashTable class
    def remove(self, key):
        bucket = self._get_hash(key)
        bucket_list = self.table[bucket]

        for kv in bucket_list:
            if kv[0] == key:
                bucket_list.remove(kv)
                return True
        return False

