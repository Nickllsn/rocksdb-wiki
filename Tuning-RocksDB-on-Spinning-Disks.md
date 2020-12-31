Spinning disks are different for RocksDB, for some main reasons:
##### Memory / Persistent Storage ratio is usually much lower for databases on spinning disks. If the ratio of data to RAM is too large then you can reduce the memory required to keep performance critical data in RAM. Suggestions:
* Use relatively **larger block sizes** to reduce index block size. You should use at least 64KB block size. You can consider 256KB or even 512KB. The downside of using large blocks is that RAM is wasted in the block cache.
* Turn on **BlockBasedTableOptions.cache_index_and_filter_blocks=true** as it's very likely you can't fit all index and bloom filters in memory. Even if you can, it's better to set it for safety.
* **enable options.optimize_filters_for_hits** to reduce some bloom filter block size.
* Be careful about whether you have enough memory to keep all bloom filters. If you can't then bloom filters might hurt performance.
* Try to **encode keys as compact as possible**. Shorter keys can reduce index block size.  

##### Spinning disks usually provide much lower random read throughput than flash.
* Set **options.skip_stats_update_on_db_open=true** to speed up DB open time.
* This is a controversial suggestion: use **level-based compaction**, as it is more friendly to reduce reads from disks.
* If you use level-based compaction, use **options.level_compaction_dynamic_level_bytes=true**.
* Set **options.max_file_opening_threads** to a value larger than 1 if the server has multiple disks.

##### Throughput gap between random read vs. sequential read is much higher in spinning disks. Suggestions:
* Enable RocksDB-level read ahead for compaction inputs: **options.compaction_readahead_size** with **options.new_table_reader_for_compaction_inputs=true**
* Use relatively **large file sizes**. We suggest at least 256MB
* Use relatively larger block sizes

##### Spinning disks are much larger than flash:
* To avoid too many file descriptors, use larger files. We suggest at least file size of 256MB.
* If you use universal compaction style, don't make single DB size too large, because the full compaction will take a long time and impact performance. You can use more DBs but single DB size is smaller than 500GB.

## Example configurations
In this section we will present some RocksDB configurations that we actually run in production.

### Prefix database on flash storage
This service uses RocksDB to perform prefix range scans and point lookups. It is running on Flash storage.

     options.prefix_extractor.reset(new CustomPrefixExtractor());

Since the service doesn't need total order iterations (see [Prefix databases](#prefix-databases)), we define prefix extractor.

     rocksdb::BlockBasedTableOptions table_options;
     table_options.index_type = rocksdb::BlockBasedTableOptions::kHashSearch;
     table_options.block_size = 4 * 1024;
     options.table_factory.reset(NewBlockBasedTableFactory(table_options));

We use a hash index in table files to speed up prefix lookup, but it increases storage space and memory usage.

     options.compression = rocksdb::kLZ4Compression;

LZ4 compression reduces CPU usage, but increases storage space.

     options.max_open_files = -1;

This setting disables looking up files in table cache, thus speeding up all queries. This is always a good thing to set if your server has a big limit on open files.

     options.options.compaction_style = kCompactionStyleLevel;
     options.level0_file_num_compaction_trigger = 10;
     options.level0_slowdown_writes_trigger = 20;
     options.level0_stop_writes_trigger = 40;
     options.write_buffer_size = 64 * 1024 * 1024;
     options.target_file_size_base = 64 * 1024 * 1024;
     options.max_bytes_for_level_base = 512 * 1024 * 1024;

We use level style compaction. Memtable size is 64MB and is flushed periodically to Level 0. Compaction L0->L1 is triggered when there are 10 level 0 files (total 640MB). When L0 is 640MB, compaction is triggered into L1, the max size of which is 512MB.
Total DB size???

     options.max_background_compactions = 1
     options.max_background_flushes = 1

There can be only 1 concurrent compaction and 1 flush executing at any given time. However, there are multiple shards in the system, so multiple compactions occur on different shards. Otherwise, storage wouldn't be saturated with only 2 threads writing to storage.

     options.memtable_prefix_bloom_bits = 1024 * 1024 * 8;

With memtable bloom filter, some accesses to the memtable can be avoided.

     options.block_cache = rocksdb::NewLRUCache(512 * 1024 * 1024, 8);

Block cache is configured to be 512MB. (is it shared across the shards?)

### Total ordered database, flash storage
This database performs both Get() and total order iteration. Shards????

    options.env->SetBackgroundThreads(4);

We first set a total of 4 threads in the thread pool.

    options.options.compaction_style = kCompactionStyleLevel;
    options.write_buffer_size = 67108864; // 64MB
    options.max_write_buffer_number = 3;
    options.target_file_size_base = 67108864; // 64MB
    options.max_background_compactions = 4;
    options.level0_file_num_compaction_trigger = 8;
    options.level0_slowdown_writes_trigger = 17;
    options.level0_stop_writes_trigger = 24;
    options.num_levels = 4;
    options.max_bytes_for_level_base = 536870912; // 512MB
    options.max_bytes_for_level_multiplier = 8;

We use level style compaction with high concurrency. Memtable size is 64MB and the total number of level 0 files is 8. This means compaction is triggered when L0 size grows to 512MB. L1 size is 512MB and every level is 8 times larger than the previous one. L2 is 4GB and L3 is 32GB.
