`SecondaryCache` is the interface for caching blocks on a secondary tier, which can be a non-volatile media or alternate forms of caching such as compressed data. It can be viewed as an extension of RocksDB’s current volatile block cache. The RocksDB team has created two concrete implementations of `SecondaryCache`, a `Cachelib` based implementation on non-volatile media and a `LRUCache` based implementation (`CompressedSecondaryCache`) on DRAM.      

# APIs
[This blog](http://rocksdb.org/blog/2021/05/27/rocksdb-secondary-cache.html) includes the introduction to the APIs.


# CompressedSecondaryCache

## Usage
