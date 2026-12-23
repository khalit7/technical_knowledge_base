// A small remote control for RocksDB 11.14: reads one command per line, answers one line of JSON. measure.py drives it.
// Events come from a file with 32 bytes each: id (16, the key), then user_id (4), tokens (4), time (8), together the value.
//   open DIR name=value ... | load FILE FROM COUNT BATCH SYNC [CHECK: ask for each id first, skip it if it is there] | get FILE FROM COUNT STEP | scan FILE COUNT STEP LENGTH
//   qput FROM COUNT | qdel FROM COUNT | qfirst | flush | wait | compact | pause | resume | stats | why | watch | seen | files | close
#include <rocksdb/db.h>
#include <rocksdb/filter_policy.h>
#include <rocksdb/cache.h>
#include <rocksdb/table.h>
#include <rocksdb/statistics.h>
#include <rocksdb/perf_context.h>
#include <rocksdb/perf_level.h>
#include <rocksdb/rate_limiter.h>
#include <rocksdb/write_batch.h>
#include <rocksdb/metadata.h>
#include <iostream>
#include <fstream>
#include <sstream>
#include <vector>
#include <map>
#include <memory>
#include <cstring>
#include <thread>
#include <atomic>
#include <filesystem>
using namespace rocksdb; using namespace std;
static DB* db = nullptr; static shared_ptr<Statistics> st; static Options o;
static void ok(const Status& s) { if (!s.ok()) { cout << "{\"error\":\"" << s.ToString() << "\"}" << endl; exit(1); } }
static vector<char> events(const string& f, long from, long n) { ifstream i(f, ios::binary); i.seekg(from * 32); vector<char> b(n * 32); i.read(b.data(), n * 32); if (i.gcount() != n * 32) { cout << "{\"error\":\"file too short\"}" << endl; exit(1); } return b; }
static uint64_t t(Tickers k) { return st->getTickerCount(k); }
static uint64_t prop(const string& p) { uint64_t v = 0; db->GetIntProperty(p, &v); return v; }
// a watcher: every 2 ms the bytes of all .sst files in the folder (also half-written ones and inputs not yet deleted) and the number of sorted pieces
static string folder; static thread watcher; static atomic<bool> on{false}; static atomic<uint64_t> most_bytes{0}; static atomic<int> most_pieces{0};
static void watch() { while (on) { uint64_t b = 0; error_code e; for (auto& x : filesystem::directory_iterator(folder, e)) if (x.path().extension() == ".sst") { error_code q; auto z = x.file_size(q); if (!q) b += z; }
    int p = 0; for (int l = 0; l < o.num_levels; l++) { string v; db->GetProperty("rocksdb.num-files-at-level" + to_string(l), &v); int n = stoi(v); p += l ? n > 0 : n; }
    if (b > most_bytes) most_bytes = b; if (p > most_pieces) most_pieces = p; this_thread::sleep_for(chrono::milliseconds(2)); } }
static string job(long n) { char b[24]; snprintf(b, 24, "job%012ld", n); return b; }     // keys of the queue, in order
static uint64_t blocks() { return t(BLOCK_CACHE_DATA_HIT) + t(BLOCK_CACHE_DATA_MISS); }
static string levels() { string s = "["; for (int l = 0; l < o.num_levels; l++) { string v; db->GetProperty("rocksdb.num-files-at-level" + to_string(l), &v); s += (l ? "," : "") + v; } return s + "]"; }
static void stats() {
  cout << "{\"events_bytes\":" << t(BYTES_WRITTEN) << ",\"log\":" << t(WAL_FILE_BYTES) << ",\"flushed\":" << t(FLUSH_WRITE_BYTES) << ",\"compacted\":" << t(COMPACT_WRITE_BYTES) << ",\"compaction_read\":" << t(COMPACT_READ_BYTES)
       << ",\"data_blocks\":" << blocks() << ",\"blocks_from_file\":" << t(BLOCK_CACHE_DATA_MISS) << ",\"filter_no\":" << t(BLOOM_FILTER_USEFUL) << ",\"filter_maybe\":" << t(BLOOM_FILTER_FULL_POSITIVE) << ",\"filter_right\":" << t(BLOOM_FILTER_FULL_TRUE_POSITIVE)
       << ",\"stall_micros\":" << t(STALL_MICROS) << ",\"file_bytes\":" << prop("rocksdb.total-sst-files-size") << ",\"live_file_bytes\":" << prop("rocksdb.live-sst-files-size") << ",\"in_memtable\":" << prop("rocksdb.num-entries-active-mem-table") << ",\"memtable_bytes\":" << prop("rocksdb.cur-size-active-mem-table")
       << ",\"waiting_memtables\":" << prop("rocksdb.num-immutable-mem-table") << ",\"keys_estimate\":" << prop("rocksdb.estimate-num-keys") << ",\"pending_compaction\":" << prop("rocksdb.estimate-pending-compaction-bytes") << ",\"index_and_filter_memory\":" << prop("rocksdb.estimate-table-readers-mem") << ",\"stopped\":" << prop("rocksdb.is-write-stopped") << ",\"delayed_rate\":" << prop("rocksdb.actual-delayed-write-rate") << ",\"files_per_level\":" << levels() << "}" << endl; }
int main() {
  string line; SetPerfLevel(PerfLevel::kEnableCount);
  while (getline(cin, line)) {
    istringstream in(line); string c; in >> c;
    if (c == "open") {
      string dir, kv; in >> dir; folder = dir; map<string, string> a; while (in >> kv) a[kv.substr(0, kv.find('='))] = kv.substr(kv.find('=') + 1);
      auto num = [&](const char* k, long d) { return a.count(k) ? stol(a[k]) : d; };
      o = Options(); o.create_if_missing = true; st = CreateDBStatistics(); o.statistics = st; o.compression = kNoCompression;
      o.write_buffer_size = num("memtable", 2000000); o.max_write_buffer_number = 2; o.max_bytes_for_level_base = num("level1", 8000000); o.target_file_size_base = num("file", 2000000); o.max_bytes_for_level_multiplier = num("ratio", 10);
      o.level0_file_num_compaction_trigger = num("trigger", 4); o.max_background_jobs = 4; o.level_compaction_dynamic_level_bytes = num("dynamic", 1); if (num("off", 0)) o.disable_auto_compactions = true;
      if (num("tiered", 0)) o.compaction_style = kCompactionStyleUniversal; if (num("limit", 0)) o.rate_limiter.reset(NewGenericRateLimiter(num("limit", 0)));
      BlockBasedTableOptions b; if (num("filter", 10)) b.filter_policy.reset(NewBloomFilterPolicy(num("filter", 10))); b.block_cache = NewLRUCache(num("cache", 28000000)); b.block_size = 4096; o.table_factory.reset(NewBlockBasedTableFactory(b));
      unique_ptr<DB> p; ok(DB::Open(o, dir, &p)); db = p.release(); cout << "{\"version\":\"" << ROCKSDB_MAJOR << "." << ROCKSDB_MINOR << "." << ROCKSDB_PATCH << "\"}" << endl;
    } else if (c == "load") {
      string f, v; long from, n, batch; int sync, check = 0; in >> f >> from >> n >> batch >> sync; in >> check; WriteOptions w; w.sync = sync; auto e = events(f, from, n);
      for (long i = 0; i < n; i += batch) { WriteBatch b; for (long j = i; j < min(n, i + batch); j++) if (!check || !db->Get(ReadOptions(), Slice(&e[j * 32], 16), &v).ok()) ok(b.Put(Slice(&e[j * 32], 16), Slice(&e[j * 32 + 16], 16))); ok(db->Write(w, &b)); } stats();
    } else if (c == "get") {                                             // looks up events of the file; counts the files whose filter was asked and the 4 KB blocks looked into
      string f; long from, n, step; in >> f >> from >> n >> step; long found = 0; uint64_t b0 = blocks(), no = t(BLOOM_FILTER_USEFUL), mb = t(BLOOM_FILTER_FULL_POSITIVE), rt = t(BLOOM_FILTER_FULL_TRUE_POSITIVE); auto e = events(f, from, (n - 1) * step + 1); string v;
      for (long i = 0; i < n; i++) if (db->Get(ReadOptions(), Slice(&e[i * step * 32], 16), &v).ok()) found++;
      cout << "{\"gets\":" << n << ",\"found\":" << found << ",\"blocks\":" << blocks() - b0 << ",\"filter_no\":" << t(BLOOM_FILTER_USEFUL) - no << ",\"filter_maybe\":" << t(BLOOM_FILTER_FULL_POSITIVE) - mb << ",\"filter_right\":" << t(BLOOM_FILTER_FULL_TRUE_POSITIVE) - rt << "}" << endl;
    } else if (c == "scan") {                                            // from the place of an id: the next LENGTH events in key order
      string f; long n, step, len; in >> f >> n >> step >> len; auto e = events(f, 0, (n - 1) * step + 1); uint64_t b0 = blocks(); long rows = 0;
      for (long i = 0; i < n; i++) { unique_ptr<Iterator> it(db->NewIterator(ReadOptions())); it->Seek(Slice(&e[i * step * 32], 16)); for (long k = 0; k < len && it->Valid(); k++, rows++) if (k < len - 1) it->Next(); }
      cout << "{\"scans\":" << n << ",\"rows\":" << rows << ",\"blocks\":" << blocks() - b0 << "}" << endl;
    } else if (c == "qput" || c == "qdel") { long from, n; in >> from >> n; WriteBatch b; for (long i = from; i < from + n; i++) { if (c == "qput") ok(b.Put(job(i), "waiting")); else ok(b.Delete(job(i))); } ok(db->Write(WriteOptions(), &b)); cout << "{}" << endl;
    } else if (c == "qfirst") {                                          // the oldest job that is still there
      get_perf_context()->Reset(); uint64_t b0 = blocks(); unique_ptr<Iterator> it(db->NewIterator(ReadOptions())); it->SeekToFirst();
      cout << "{\"first\":\"" << (it->Valid() ? it->key().ToString() : "none") << "\",\"deleted_stepped_over\":" << get_perf_context()->internal_delete_skipped_count << ",\"old_stepped_over\":" << get_perf_context()->internal_key_skipped_count << ",\"blocks\":" << blocks() - b0 << "}" << endl;
    } else if (c == "flush") { ok(db->Flush(FlushOptions())); stats(); }
    else if (c == "wait") { ok(db->WaitForCompact(WaitForCompactOptions())); stats(); }
    else if (c == "compact") { CompactRangeOptions r; r.bottommost_level_compaction = BottommostLevelCompaction::kForceOptimized; ok(db->CompactRange(r, nullptr, nullptr)); stats(); }
    else if (c == "pause") { ok(db->PauseBackgroundWork()); stats(); }            // no compaction while something is counted
    else if (c == "resume") { ok(db->ContinueBackgroundWork()); stats(); }
    else if (c == "stats") stats();
    else if (c == "watch") { most_bytes = 0; most_pieces = 0; on = true; watcher = thread(watch); cout << "{}" << endl; }
    else if (c == "seen") { on = false; watcher.join(); cout << "{\"bytes\":" << most_bytes << ",\"pieces\":" << most_pieces << "}" << endl; }
    else if (c == "why") {                                                 // which rule slowed or stopped the writes, and how often
      map<string, string> m; db->GetMapProperty("rocksdb.cf-write-stall-stats", &m); cout << "{"; bool first = true; for (auto& [k, v] : m) { cout << (first ? "" : ",") << "\"" << k << "\":\"" << v << "\""; first = false; } cout << "}" << endl; }
    else if (c == "files") { vector<LiveFileMetaData> m; db->GetLiveFilesMetaData(&m); cout << "["; bool first = true; for (auto& x : m) { cout << (first ? "" : ",") << "{\"name\":\"" << x.name << "\",\"level\":" << x.level << ",\"bytes\":" << x.size << ",\"entries\":" << x.num_entries << ",\"deletions\":" << x.num_deletions << "}"; first = false; } cout << "]" << endl; }
    else if (c == "close") { ok(db->Close()); delete db; db = nullptr; cout << "{}" << endl; }
    else { cout << "{\"error\":\"unknown command\"}" << endl; return 1; }
  }
}
