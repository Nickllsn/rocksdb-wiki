BlobDB is RocksDB's implementation of key-value separation, originally inspired by the [WiscKey paper](https://www.usenix.org/system/files/conference/fast16/fast16-papers-lu.pdf). Large values (blobs) are stored in separate blob files, and only references to them are stored in RocksDB's LSM tree. By separating value storage from the LSM tree, BlobDB provides an alternative way of reducing write amplification, instead of tuning compactions. BlobDB is used in production at Facebook.

### Use Cases and Limitations

Historically, BlobDB has only supported use cases where blobs can be cleaned up based on TTL or in a FIFO manner. We have recently added initial support for garbage collection (which can clean up blobs that are no longer referenced by the LSM tree), however, its performance is not optimized. Also note that BlobDB does not currently provide the same consistency guarantees as RocksDB itself since the blobs do not pass through the WAL and are not considered during recovery, and blob files are not tracked. Moreover, certain features and APIs are currently not supported (note that the following list is non-exhaustive):

* column families
* compaction filters
* the `Merge`, `MultiGet`, and `SingleDelete` APIs
* backups
* checkpoints

We plan to work on gradually eliminating the above limitations.

### API
BlobDB was originally implemented as a wrapper on top of RocksDB using the `StackableDB` interface. This API is defined in `rocksdb/utilities/blob_db/blob_db.h`; note that this file is not part of the `include` directory, i.e. it is not exposed in the public API yet, and is not guaranteed to be stable. We have plans to integrate a significant part of the functionality into the RocksDB core both to address the above limitations and to improve usability.

### Implementation Details
#### Blob reference format
BlobDB supports specifying a per-blob TTL, as well as storing values smaller than a threshold (see `BlobDBOptions::min_blob_size`) _inline_ in the LSM tree. This means there are four types of values: small value (stored inline) with no TTL, small value (stored inline) with TTL, large value (stored in blob file) with no TTL, and large value (stored in blob file) with TTL. The first type is stored as a plain old RocksDB value (`ValueType::kTypeValue`); the other three are stored as `ValueType::kTypeBlobIndex` and are serialized as follows (where `type` denotes the subtype):

```
kInlinedTTL:
+------+------------+---------------+
| type | expiration | value         |
+------+------------+---------------+
| char | varint64   | variable size |
+------+------------+---------------+

kBlob:
+------+-------------+----------+----------+-------------+
| type | file number | offset   | size     | compression |
+------+-------------+----------+----------+-------------+
| char | varint64    | varint64 | varint64 | char        |
+------+-------------+----------+----------+-------------+

kBlobTTL:
+------+------------+-------------+----------+----------+-------------+
| type | expiration | file number | offset   | size     | compression |
+------+------------+-------------+----------+----------+-------------+
| char | varint64   | varint64    | varint64 | varint64 | char        |
+------+------------+-------------+----------+----------+-------------+
```

#### Blob file format
Blob files start with blob file header:

```
+--------------+---------+---------+-------+-------------+-------------------+
| magic number | version |  cf id  | flags | compression | expiration range  |
+--------------+---------+---------+-------+-------------+-------------------+
|   Fixed32    | Fixed32 | Fixed32 | char  |    char     | Fixed64 + Fixed64 |
+--------------+---------+---------+-------+-------------+-------------------+
```

The header is followed by a series of blob file records:

```
+------------+--------------+------------+------------+----------+---------+-----------+
| key length | value length | expiration | header CRC | blob CRC |   key   |   value   |
+------------+--------------+------------+------------+----------+---------+-----------+
|   Fixed64  |   Fixed64    |  Fixed64   |  Fixed32   | Fixed32  | key len | value len |
+------------+--------------+------------+------------+----------+---------+-----------+
```

The file ends with a footer:

```
+--------------+------------+-------------------+------------+
| magic number | blob count | expiration range  | footer CRC |
+--------------+------------+-------------------+------------+
|   Fixed32    |  Fixed64   | Fixed64 + Fixed64 |   Fixed32  |
+--------------+------------+-------------------+------------+
```