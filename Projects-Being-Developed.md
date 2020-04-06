The page lists major projects being actively developed, or has been planned for future development.

## RocksDB on Remote Storage

## User Defined Timestamps

## BlobDB
[BlobDB](https://github.com/facebook/rocksdb/wiki/BlobDB) is RocksDB's implementation of key-value separation, originally inspired by the WiscKey paper. Large values (blobs) are stored in separate blob files, and only references to them are stored in RocksDB's LSM tree. By separating value storage from the LSM tree, BlobDB provides an alternative way of reducing write amplification, instead of tuning compactions. BlobDB is used in production at Facebook.

## File Checksums

## Per Key/Value Checksum

## Encryption at Rest

## MultiGet()

## Bloom Filter Improvements

## Improving Testing

## Improving RocksDB Backups