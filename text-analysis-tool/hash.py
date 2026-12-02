import hashlib


class HashTable:
    def __init__(self, size=20, hashType='ord'):
        self.size = size
        self.buckets = [[] for _ in range(size)]
        self.hashType = hashType
    
    def _hash(self, key):
        if self.hashType == 'ord':
            sumKey = 0
            for val in key:
                sumKey += ord(val)
            return sumKey % self.size
        else:
            digest = hashlib.sha256(key.encode()).hexdigest()
            digest_int = int(digest, 16)
            return digest_int % self.size
    def put(self, key, value):
        index = self._hash(key)
        bucket = self.buckets[index]
        for i, (k, v) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
        bucket.append((key, value))
    def get(self, key):
        index = self._hash(key)
        bucket = self.buckets[index]
        for (k, v) in bucket:
            if key == k:
                return v
        raise KeyError(key)
    def printTable(self):
        print(self.buckets)
    
    
table = HashTable(size=10, hashType='ord')
table.put('Things fall apart', 'Chinua Achebe')
table.put("apple", 1)
table.put("banana", 2)
table.put("cherry", 3)
print(table.get('Things fall apart'))
table.printTable()