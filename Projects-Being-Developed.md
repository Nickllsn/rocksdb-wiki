The page lists major projects being actively developed, or has been planned for future development.

## RocksDB on Remote Storage

## User Defined Timestamps

## BlobDB
[BlobDB](https://github.com/facebook/rocksdb/wiki/BlobDB) is RocksDB's implementation of key-value separation, originally inspired by the [WiscKey paper](https://www.usenix.org/system/files/conference/fast16/fast16-papers-lu.pdf). Large values (blobs) are stored in separate blob files, and only references to them are stored in RocksDB's LSM tree. By separating value storage from the LSM tree, BlobDB provides an alternative way of reducing write amplification, instead of tuning compactions. BlobDB is used in production at Facebook.

_Does this belong here? What's in development?_

## File Checksums

See https://github.com/facebook/rocksdb/wiki/Full-File-Checksum#the-next-step

## Per Key/Value Checksum

## Encryption at Rest

## MultiGet()

## Bloom Filter Improvements

## Improving Testing

## Improving RocksDB Backups

Including https://github.com/facebook/rocksdb/issues/6521