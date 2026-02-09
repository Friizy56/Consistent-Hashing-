import hashlib
import bisect

def get_hash(value):
    return int(hashlib.sha1(value.encode()).hexdigest(), 16)


class ConsistentHashRing:
    def __init__(self, replicas=3):
        self.replicas = replicas
        self.ring = dict()
        self.sorted_keys = []

    def add_node(self, node):
        for i in range(self.replicas):
            virtual_node = f"{node}#{i}" #if a node is placed once then one of the nodes might get overloaded, to avoid that we make multiple versions of the single node
            key = get_hash(virtual_node)
            self.ring[key] = node
            bisect.insort(self.sorted_keys, key)

    def remove_node(self, node):
        for i in range(self.replicas):
            virtual_node = f"{node}#{i}"
            key = get_hash(virtual_node)
            if key in self.ring:
                del self.ring[key]
                self.sorted_keys.remove(key)

    def get_node(self, key_str):
        if not self.ring:
            return None
        
        key = get_hash(key_str)
        idx = bisect.bisect(self.sorted_keys, key) % len(self.sorted_keys)
        return self.ring[self.sorted_keys[idx]]

