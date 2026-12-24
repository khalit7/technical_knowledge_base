// The large set through hnswlib 0.8.0 (Apache 2.0), with two switches: no upper layers ("flat": every node drawn on layer 0), and no neighbour rule ("closest": keep the M nearest).
// Build:   g++ -O3 -march=native -std=c++17 -pthread -I<patched hnswlib> graph.cpp -o graph      (patch.py patches the header: one line, the "closest" switch)
// Run:     graph <docs.f32> <queries.f32> <truth.i32 (100 a row)> <n> <layers|flat> <rule|closest> <M> <efC> <threads> <nq> <index file or -> ef ef ef ...
// Prints one JSON line for the build and one for each ef: recall@10, distances and expanded nodes a question (counted in a separate pass), median seconds of 3 timed passes, one thread, one question at a time.
#include <chrono>
#include <cstdio>
#include <fstream>
#include <thread>
#include <atomic>
#include <algorithm>
#include <memory>
#include <string>
extern bool g_closest;
#include "hnswlib/hnswlib.h"
bool g_closest = false;
using namespace hnswlib; typedef HierarchicalNSW<float> G; const int D = 384;
static DISTFUNC<float> real_f; static long counted = 0;
static float count_f(const void *a, const void *b, const void *p) { counted++; return real_f(a, b, p); }
static double now() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
static std::vector<char> slurp(const char *p, size_t want) { std::vector<char> v(want); FILE *f = fopen(p, "rb"); if (!f || fread(v.data(), 1, want, f) != want) { fprintf(stderr, "cannot read %s\n", p); exit(1); } fclose(f); return v; }
static double rss_mb() { std::ifstream f("/proc/self/status"); std::string l; while (std::getline(f, l)) if (l.rfind("VmRSS:", 0) == 0) return atof(l.c_str() + 6) * 1024 / 1e6; return 0; }   // memory this program holds now, in millions of bytes
int main(int c, char **v) {
  if (c < 13) return 2;
  size_t n = atol(v[4]); bool flat = std::string(v[5]) == "flat"; g_closest = std::string(v[6]) == "closest"; int M = atoi(v[7]), efc = atoi(v[8]), nt = atoi(v[9]); size_t nq = atol(v[10]);
  auto X = slurp(v[1], n * D * 4), Q = slurp(v[2], nq * D * 4), T = slurp(v[3], nq * 100 * 4); const float *x = (float *)X.data(), *q = (float *)Q.data(); const int *tr = (int *)T.data();
  const double r0 = rss_mb(); InnerProductSpace sp(D); bool have = v[11][0] != '-' && std::ifstream(v[11]).good();      // an index file that exists is searched, not built again
  std::unique_ptr<G> own(have ? new G(&sp, std::string(v[11]), false, n) : new G(&sp, n, M, efc, 100)); G &g = *own; if (flat) g.mult_ = 0;
  if (!have) {
  double t = now(); g.addPoint(x, 0); std::atomic<size_t> next{1}; std::vector<std::thread> th;
  for (int i = 0; i < nt; i++) th.emplace_back([&] { for (size_t j; (j = next++) < n;) g.addPoint(x + j * D, j); });
  for (auto &a : th) a.join(); t = now() - t;
  // links on layer 0, nodes that cannot be reached from the entry point on layer 0
  size_t links = 0, seen = 0, most = 0; std::vector<char> in(n, 0); std::vector<tableint> st{g.enterpoint_node_}; in[st[0]] = 1; std::vector<int> deg(n, 0);
  for (size_t i = 0; i < n; i++) { auto l = g.get_linklist0(i); int k = g.getListCount(l); links += k; int *d = (int *)(l + 1); for (int j = 0; j < k; j++) deg[d[j]]++; }
  while (!st.empty()) { auto u = st.back(); st.pop_back(); seen++; auto l = g.get_linklist0(u); int k = g.getListCount(l); int *d = (int *)(l + 1); for (int j = 0; j < k; j++) if (!in[d[j]]) { in[d[j]] = 1; st.push_back(d[j]); } }
  for (int d : deg) most = std::max<size_t>(most, d);
  size_t upper = 0; for (size_t i = 0; i < n; i++) upper += g.element_levels_[i] > 0 ? g.element_levels_[i] * g.size_links_per_element_ : 0;
  printf("{\"n\":%zu,\"graph\":\"%s\",\"links\":\"%s\",\"M\":%d,\"efC\":%d,\"threads\":%d,\"build_s\":%.1f,\"mean_links\":%.2f,\"most_incoming\":%zu,\"unreachable\":%zu,\"levels\":%d,\"bytes\":%zu,\"entry\":%u}\n",
         n, v[5], v[6], M, efc, nt, t, (double)links / n, most, n - seen, g.maxlevel_ + 1, n * g.size_data_per_element_ + upper, g.enterpoint_node_); fflush(stdout);
  if (v[11][0] != '-') g.saveIndex(v[11]);
  }
  printf("{\"n\":%zu,\"graph\":\"%s\",\"M\":%d,\"memory_MB_beside_the_vectors\":%.0f,\"index\":\"%s\"}\n", n, v[5], M, rss_mb() - r0 - n * D * 4 / 1e6, have ? "loaded from its file" : "just built"); fflush(stdout);
  const char *ids = getenv("IDS");      // a prefix: also write the ten rows returned for each question (int32), one file for each ef
  // ways to enter: "top": the ordinary search through the layers; "0": the bottom layer alone, always from the first point (what a graph without layers does)
  for (int way = 0; way < (flat ? 1 : 2); way++) for (int a = 12; a < c; a++) {
    size_t ef = atol(v[a]); bool bottom = flat || way == 1; size_t hit = 0; std::vector<double> ts; long nd = 0; std::vector<int> per(nq, 0); size_t first = 0;
    auto run = [&](size_t i) { std::vector<std::pair<float, size_t>> r; if (bottom) { auto top = g.searchBaseLayerST<true>(0, q + i * D, ef); while (top.size() > 10) top.pop(); while (!top.empty()) { r.emplace_back(top.top().first, g.getExternalLabel(top.top().second)); top.pop(); } }
      else { g.setEf(ef); auto top = g.searchKnn(q + i * D, 10); while (!top.empty()) { r.push_back(top.top()); top.pop(); } } return r; };
    real_f = g.fstdistfunc_; g.fstdistfunc_ = count_f; counted = 0;
    for (size_t i = 0; i < nq; i++) for (auto &p : run(i)) { bool ok = std::find(tr + i * 100, tr + i * 100 + 10, (int)p.second) != tr + i * 100 + 10; hit += ok; per[i] += ok; first += (int)p.second == tr[i * 100]; }
    nd = counted; g.fstdistfunc_ = real_f;
    for (int rep = 0; rep < 3; rep++) { double s = now(); size_t sink = 0; for (size_t i = 0; i < nq; i++) sink += run(i).size(); ts.push_back((now() - s) / nq); if (!sink) return 3; }
    if (ids && !bottom) { std::ofstream o(std::string(ids) + std::to_string(ef) + ".i32", std::ios::binary); for (size_t i = 0; i < nq; i++) { auto r = run(i); r.resize(10, {0, 0}); for (auto &p : r) { int k = (int)p.second; o.write((char *)&k, 4); } } }
    std::sort(ts.begin(), ts.end()); size_t low = 0; for (int p : per) low += p <= 5;
    printf("{\"n\":%zu,\"graph\":\"%s\",\"links\":\"%s\",\"M\":%d,\"efC\":%d,\"enter\":\"%s\",\"ef\":%zu,\"recall\":%.4f,\"nearest_found\":%.4f,\"half_or_less\":%.4f,\"distances\":%.1f,\"ms\":%.4f,\"ms_min\":%.4f,\"ms_max\":%.4f}\n",
           n, v[5], v[6], M, efc, bottom ? "first point" : "top layer", ef, hit / 10.0 / nq, (double)first / nq, (double)low / nq, (double)nd / nq, ts[1] * 1e3, ts[0] * 1e3, ts[2] * 1e3); fflush(stdout);
  }
}
