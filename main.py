import hashlib
import bisect

def get_hash(value):
    return int(hashlib.sha1(value.encode()).hexdigest(), 16)


class ConsistentHashRing:
    def __init__(self, replicas=3):
        self.replicas = replicas
        self.ring = dict()
        self.sorted_keys = []
        self.data = {}

    def add_node(self, node):
        
        print(f"\nAdding node {node}")
        self.data[node] = set()
        
        for i in range(self.replicas):
            virtual_node = f"{node}#{i}" #if a node is placed once then one of the nodes might get overloaded, to avoid that we make multiple versions of the single node
            key = get_hash(virtual_node)
            self.ring[key] = node
            bisect.insort(self.sorted_keys, key)
            
        
        self._rebalance_all_keys() # After adding, rebalance data

    def remove_node(self, node):
        
        print(f"\nRemoving node {node}")
        if node not in self.data:
            return
        
        keys_to_redistribute = self.data[node].copy()
        del self.data[node]
        
        for i in range(self.replicas):
            virtual_node = f"{node}#{i}"
            key = get_hash(virtual_node)
            if key in self.ring:
                del self.ring[key]
                self.sorted_keys.remove(key)
                
        for k in keys_to_redistribute:
            new_node = self.get_node(k)
            self.data[new_node].add(k)

    def get_node(self, key_str):
        if not self.ring:
            return None
        
        key = get_hash(key_str)
        idx = bisect.bisect(self.sorted_keys, key) % len(self.sorted_keys)
        return self.ring[self.sorted_keys[idx]]
    
    def put(self, key):
        node = self.get_node(key)
        self.data[node].add(key)
        print(f"Stored key {key} in node {node}")
        
    def _rebalance_all_keys(self):
        
        print("Rebalancing keys...")
        all_keys = []


        for node_keys in self.data.values():
            all_keys.extend(node_keys)

        for node in self.data:
            self.data[node] = set()

        for key in all_keys:
            node = self.get_node(key)
            self.data[node].add(key)

