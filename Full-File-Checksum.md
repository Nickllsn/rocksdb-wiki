## Background and motivations
**SST integrity:** In current RocksDB, we calculate the checksum for block (e.g., data block) before they are flushed to file system and store the checksum in block trailer. When reading the blocks, the checksum is verified. It ensures the correctness of data block. However, to better protect the data in RocksDB, checksum for each SST file is needed, especially when the SST files are stored remotely or the SST file are copied. File might be corrupted during the transmission or when it is stored in the storage.

**SST identity:** If a wrong SST file is transferred to a RocksDB SST file directory, all block checksum will match, but it doesn't contain the data we want. This usually can be caught by file name and file size mismatch because the chance that two different SST files share the same size is very small, but it may not be a good assumption to make. A full file checksum

SST file checksum can be used when: 1) SST files are copied to other places (e.g., backup, move, or replicate); 2) SST files are stored remotely, 3) ingesting external SST files to RocksDB, 4) verify the SST file when the whole file is read in DB (e.g., compaction). 

## Design
1. where to generate: SST file checksum is generated when a SST file is generated in RocksDB (1. flush Memtable 2. compaction) via writeable_file_writer.
2. Flexibility
    1. Provide a default checksum function method for SST files (Crc32c) such that user can easily use it if they do not have their own requirement.
    2. use sst_file_checksum_func to hold the checksum method object. If user want to provide their own checksum function, the checksum function should inherit from class FileChecksumFunc.
    3. The checksum value is string, any other checksum value type such as uint32, int, uint64 can be easily converted to a string.
3. what should be stored
    1. the checksum value if self.
    2. the name of the checksum function: there are many different checksum functions. Therefore, the checksum value should be pair with its function name. Otherwise, either RocksDB or the application is not able to make meaningful checksum check.
4. where to store the checksums
    1. we store the checksum function name and checksum value in vstorage as part of FileMetadata.
    2. we store the checksum function name and checksum value in MANIFEST for persistency
5. Tools: Dump the checksum of all SST file from MANIFEST in a map (in ldb)

## How to use
In order to enable the full file checksum, user needs to initialize the Options.sst_checksum_func. For example: 
```
Options options;
options.sst_file_checksum_func = std::shared_ptr<FileChecksumFunc (CreateFileChecksumFuncCrc32c());
ImmutableCFOptions ioptions(options);
......
```

When sst_file_checksum_func is intialized (!=nullptr), RocksDB generate the checksum value when creating the SST file.

In the current stage, we do not provide a public db interface to list or get the checksum value and checksum function name. However, there are two ways that user can get the checksum.

1. by calling `db->GetLiveFileMetadata(std::vector<LiveFileMetaData>)`, checksum value and checksum function name are included in the LiveFileMetadata. The checksum information is from vstorage in memory.
2. If the db is not running, or if user only has the Manifest file, we can use ldb tool to print a list of checksum with the file name. It will print a list of SST file wit checksum information as the following format:[file_number, checksum_function_name, checksum value]

```
./ldb --db=<db path> file_checksum_dump.
```
