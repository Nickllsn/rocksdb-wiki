**This feature is in early, experimental stage. Both API and internal implementation are subject to change.**

We plan to allow users to assign timestamps to their data. Users can choose the format/length/encoding of the timestamp, they just need to tell RocksDB how to parse. In order to use the feature, user has to pass a custom `Comparator` as an option to the database during open or column family creation. Within one column family, the length/format of timestamp has to be fixed.

In the current implementation, user-specified timestamp is stored between user key and RocksDB internal sequence number, as follows.
```
|user key|timestamp|seqno|type|
|<-------internal key-------->|
```

# API
At present, `DB::Get()`, `DB::NewIterator()`, `DB::Put()`, `DB::Delete()`, `DB::SingleDelete()` and `DB::Write()` are supported. Details of the API can be found in db.h. This list is not complete, and we plan to add more API functions in the future.

## Open DB
```
class MyComparator : public Comparator {
 public:
  // Compare lhs and rhs, taking timestamp, if exists, into consideration.
  int Compare(const Slice& lhs, const Slice& rhs) const override {...}
  // Compare two timestamps ts1 and ts2.
  int CompareTimestamp(const Slice& ts1, const Slice& ts2) const override {...}
  // Compare a and b after stripping timestamp from them.
  int CompareWithoutTimestamp(const Slice& a, const Slice& b) const override {...}
  int CompareWithoutTimestamp(const Slice& a, bool a_has_ts, const Slice& b, bool b_has_ts) {...}
};

int main() {
  Options options;
  options.comparator = ComparatorWithU64Ts();
  // Set other fields of options and open DB
  DB::Open(options, "/path/to/db/dir/", &db);
  ...
}
```
## Get
`DB::Get()` with a timestamp `ts` specified in `ReadOptions` will return the most recent key/value whose timestamp is smaller than or equal to `ts`, in addition to the visibility based on sequence numbers. Note that if the database enables timestamp, then caller of `DB::Get()` 
should always set `ReadOptions.timestamp`.
```
ReadOptions read_opts;
read_opts.timestamp = &ts;
s = db->Get(read_opts, key, &value);
```
## Iterator
`DB::NewIterator()` with a timestamp `ts` specified in `ReadOptions` will return an iterator. Accessing keys via the iterator will return data whose timestamp is smaller than or equal to `ts`, in addition to the visibility based on sequence numbers. The application should
always call `DB::NewIterator()` with `read_options.timestamp` set.
```
ReadOptions read_opts;
read_opts.timestamp = &ts;
Iterator* it = db->NewIterator(read_opts);
it->SeekToFirst();
it->Next();
it->Prev();
it->SeekToLast();
it->Seek("foo");
it->SeekForPrev("foo");
```
## Put
When using `DB::Put` with user timestamp, the user needs to set `WriteOptions.timestamp`.
```
WriteOptions write_opts;
write_opts.timestamp  = &ts;
s = db->Put(write_opts, key, value);
```
## Delete
When using `DB::Delete` with user timestamp, the user needs to set `WriteOptions.timestamp`.
```
WriteOptions write_opts;
write_opts.timestamp  = &ts;
s = db->Delete(write_opts, key, value);
```
## SingleDelete
When using `DB::SingleDelete` with user timestamp, the user needs to set `WriteOptions.timestamp`.
```
WriteOptions write_opts;
write_opts.timestamp  = &ts;
s = db->Put(write_opts, key, value);
write_opts.timestamp = &ts1;
s = db->SingleDelete(write_opts, key);
```
## Write
When using `DB::Write` API, the user creates a `WriteBatch`. The user does not need to set `WriteOptions.timestamp`. Instead, the user can either append the timestamp to the key or construct a `SliceParts` object with both key and timestamp. Then, the user can write the key and timestamp together to the write batch. It is possible that the timestamp is unknown when the key is being written to the batch. In this case, the application can first write a dummy timestamp as placeholder and call `WriteBatch::AssignTimestamp(...)` before calling `DB::Write`.
```
WriteBatch wb;
std::string key1;
std::string dummy_ts(8, '\xff');
std::array<Slice, 2> key1_with_ts{{key1, dummy_ts}};
wb.Put(SliceParts(key1_with_ts.data(), 2), SliceParts(&value1, 1));
std::array<Slice, 2> key2_with_ts{{key2, dummy_ts}};
wb.Delete(SliceParts(key2_with_ts.data(), 2));
wb.AssignTimestamp(ts);
db->Write(WriteOptions(), &wb);
```
## SstFileWriter
We have extended `SstFileWriter` so that we can generate external SST files in which each key can have a user-defined timestamp. This will be useful to support bulk loading with timestamps, which is planned in the future.
```
options.comparator = ComparatorWithU64Ts();
SstFileWriter ssfw(EnvOptions(), options);
ssfw.Open("test.sst");
ssfw.Put("key0", ts, "value0");
ssfw.Put("key1", ts, "value1");
ssfw.Delete("key2", ts2);
ssfw.Finish();
```
# Compaction and garbage collection (GC)
When user-defined timestamp is enabled, compaction normally does not drop a key due to the presence of a newer
version of the same key, i.e. with a higher timestamp, even if there is no snapshot between them.
For example, consider two versions of a key, `foo`:
```
<'foo', ts1, seq1, PUT>
<'foo', ts2, seq2, DELETE>

ts1 < ts2, seq1 < seq2 (timestamp-sequence ordering constraint)
```
In normal case, compaction will preserve both of them, so that we preserve full history of all writes.

Due to space constraint, we sometimes want to 'trim' history older than a certain per-column-family threshold, `full_history_ts_low`.
In the above example, if `ts2 < full_history_ts_low`, then compaction will drop both keys, assuming there is no snapshot between `seq1`
and `seq2`.
`full_history_ts_low` can be set by application and only increase over time. Currently, we repurposed `DB::CompactRange(compact_range_options)` API to set `full_history_ts_low` and trigger a full compaction.