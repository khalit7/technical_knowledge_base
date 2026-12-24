// Searches on lesson 5's graph without layers (hnswlib 0.8.0 builds it: vector_indexes/src/large/graph.cpp, "flat rule 16 200"), written out here so that everything can be counted.
// Build:  g++ -O3 -march=native -std=c++17 -pthread -I<hnswlib> walk.cpp -o walk
// Run:    walk links  <index> <n> <links.i32>                                                        the links by paragraph number: count, then 32 places
//         walk plain  <docs> <q> <truth> <links> <n> <nq> ef...                                      the search of lesson 5 (a check against its numbers)
//         walk disk   <docs> <q> <truth> <links> <n> <nq> <codes.u8> <books.f32> <m> <beam> L...     codes in memory steer; opening a point is one read, which brings its vector and its links
//         walk filter <docs> <q> <truth of the allowed> <links> <n> <nq> <attr.i32> <want.i32> <how> ef...   how: after | inside | twohop; allowed for question i: attr == want[i]
// TRACE=<file>: for each question of a filter walk, comparisons until the first allowed point, until the results were full, in all, points opened, and the cosine of the worst result.
// Truth: 10 numbers a row (-1: fewer than ten exist). One JSON line for each setting; all counts are means a question.
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cstring>
#include <queue>
#include <string>
#include <thread>
#include <vector>
#include "hnswlib/hnswlib.h"
using std::vector; typedef std::pair<float, int> P; const int D = 384, W = 33;
static vector<char> slurp(const std::string &p, size_t want) { vector<char> v(want); FILE *f = fopen(p.c_str(), "rb"); if (!f || fread(v.data(), 1, want, f) != want) { fprintf(stderr, "cannot read %s\n", p.c_str()); exit(1); } fclose(f); return v; }
static float dot(const float *a, const float *b, int d) { float s = 0;
#pragma GCC ivdep
  for (int i = 0; i < d; i++) s += a[i] * b[i]; return s; }
struct Out { double hit = 0, truth = 0, cmp = 0, opened = 0, rounds = 0, got = 0, full = 0, empty = 0, look = 0, first = -1, filled = -1, worst = 0; };
int main(int c, char **v) {
  std::string mode = v[1];
  if (mode == "links") { size_t n = atol(v[3]); hnswlib::InnerProductSpace sp(D); hnswlib::HierarchicalNSW<float> g(&sp, std::string(v[2]), false, n); vector<int> L(n * W, -1);
    for (size_t i = 0; i < n; i++) { size_t a = g.getExternalLabel(i); auto l = g.get_linklist0(i); int k = g.getListCount(l); int *d = (int *)(l + 1); L[a * W] = k; for (int j = 0; j < k; j++) L[a * W + 1 + j] = (int)g.getExternalLabel(d[j]); }
    FILE *f = fopen(v[4], "wb"); fwrite(L.data(), 4, L.size(), f); fclose(f); printf("{\"entry label\":%zu}\n", (size_t)g.getExternalLabel(g.enterpoint_node_)); return 0; }
  size_t n = atol(v[6]), nq = atol(v[7]); auto Xb = slurp(v[2], n * D * 4), Qb = slurp(v[3], nq * D * 4), Tb = slurp(v[4], nq * 40), Lb = slurp(v[5], n * W * 4);
  const float *X = (float *)Xb.data(), *Q = (float *)Qb.data(); const int *T = (int *)Tb.data(), *L = (int *)Lb.data(); int a0 = 8, m = 0, beam = 1; vector<char> Cb, Bb, Ab, Wb; std::string how;
  if (mode == "disk") { m = atoi(v[10]); beam = atoi(v[11]); Cb = slurp(v[8], n * m); Bb = slurp(v[9], (size_t)256 * D * 4); a0 = 12; }
  if (mode == "filter") { Ab = slurp(v[8], n * 4); Wb = slurp(v[9], nq * 4); how = v[10]; a0 = 11; }
  const unsigned char *codes = (unsigned char *)Cb.data(); const float *B = (float *)Bb.data(); const int *attr = (int *)Ab.data(), *want = (int *)Wb.data();
  for (int a = a0; a < c; a++) { size_t ef = atol(v[a]); vector<Out> per(nq); std::atomic<size_t> next{0}; vector<std::thread> th;
    for (int t = 0; t < 4; t++) th.emplace_back([&] { vector<int> seen(n, -1); vector<float> tab(m * 256);
      for (size_t i; (i = next++) < nq;) { Out &o = per[i]; const float *q = Q + i * D; const int *tr = T + i * 10; vector<P> res; bool filt = mode == "filter"; int w = filt ? want[i] : 0; auto ok = [&](int p) { return !filt || attr[p] == w; };
        auto finish = [&](vector<P> &r) { std::sort(r.begin(), r.end()); if (r.size() > 10) r.resize(10); o.got = r.size(); o.full = r.size() == 10; o.empty = r.empty(); for (int j = 0; j < 10; j++) if (tr[j] >= 0) { o.truth++; for (auto &p : r) if (p.second == tr[j]) { o.hit++; break; } } };
        if (mode == "disk") { int ds = D / m; for (int j = 0; j < m; j++) for (int k = 0; k < 256; k++) tab[j * 256 + k] = -dot(B + ((size_t)j * 256 + k) * ds, q + j * ds, ds);
          auto est = [&](int p) { const unsigned char *k = codes + (size_t)p * m; float s = 0; for (int j = 0; j < m; j++) s += tab[j * 256 + k[j]]; o.cmp++; return s; };
          struct E { float d; int p; bool open; }; vector<E> l{{est(0), 0, false}}; seen[0] = i;
          while (true) { vector<int> go; for (auto &e : l) if (!e.open) { e.open = true; go.push_back(e.p); if ((int)go.size() == beam) break; } if (go.empty()) break; o.rounds++;
            for (int u : go) { o.opened++; res.push_back({-dot(X + (size_t)u * D, q, D), u}); const int *k = L + (size_t)u * W; for (int j = 1; j <= k[0]; j++) if (seen[k[j]] != (int)i) { seen[k[j]] = i; l.push_back({est(k[j]), k[j], false}); } }
            std::sort(l.begin(), l.end(), [](const E &x, const E &y) { return x.d < y.d; }); if (l.size() > ef) l.resize(ef); }
          finish(res); continue; }
        // the walk of lesson 5; "inside": every point may be walked through, only allowed ones enter the result, stop when it holds ef and nothing nearer is left (hnswlib's rule)
        bool in = how == "inside", two = how == "twohop"; std::priority_queue<P> best; std::priority_queue<P, vector<P>, std::greater<P>> todo; auto cmp = [&](int p) { o.cmp++; return -dot(X + (size_t)p * D, q, D); };
        auto take = [&](int p) { seen[p] = i; float d = cmp(p); if (best.size() < ef || d < best.top().first) { todo.push({d, p}); if (!in || ok(p)) { best.push({d, p}); if (o.first < 0) o.first = o.cmp; if (best.size() == ef && o.filled < 0) o.filled = o.cmp; if (best.size() > ef) best.pop(); } } };
        if (two && !ok(0)) { seen[0] = i; todo.push({cmp(0), 0}); } else take(0);
        while (!todo.empty()) { P x = todo.top(); if (best.size() == ef && x.first > best.top().first) break; todo.pop(); o.opened++; const int *k = L + (size_t)x.second * W;
          for (int j = 1; j <= k[0]; j++) { int p = k[j]; if (!two) { if (seen[p] != (int)i) take(p); continue; }
            if (ok(p)) { if (seen[p] != (int)i) take(p); } else if (seen[p] != (int)i) { seen[p] = i; o.look++; const int *z = L + (size_t)p * W; for (int g = 1; g <= z[0]; g++) if (seen[z[g]] != (int)i && ok(z[g])) take(z[g]); } } }
        if (!best.empty()) o.worst = -best.top().first;
        while (!best.empty()) { if (ok(best.top().second)) res.push_back(best.top()); best.pop(); } finish(res); } });
    for (auto &x : th) x.join(); Out s; for (auto &o : per) { s.hit += o.hit; s.truth += o.truth; s.cmp += o.cmp; s.opened += o.opened; s.rounds += o.rounds; s.got += o.got; s.full += o.full; s.empty += o.empty; s.look += o.look; }
    if (const char *tf = getenv("TRACE")) { FILE *f = fopen(tf, "w"); for (auto &o : per) fprintf(f, "%.0f %.0f %.0f %.0f %.4f\n", o.first, o.filled, o.cmp, o.opened, o.worst); fclose(f); }
    vector<double> r; for (auto &o : per) r.push_back(mode == "disk" ? o.opened : o.cmp); std::sort(r.begin(), r.end());
    printf("{\"mode\":\"%s\",\"how\":\"%s\",\"m\":%d,\"beam\":%d,\"ef\":%zu,\"recall\":%.4f,\"comparisons\":%.1f,\"opened\":%.1f,\"rounds\":%.1f,\"returned\":%.3f,\"full ten\":%.4f,\"nothing\":%.4f,\"lists looked through\":%.1f,\"p95\":%.0f}\n", mode.c_str(), how.c_str(), m, beam, ef, s.hit / s.truth, s.cmp / nq, s.opened / nq, s.rounds / nq, s.got / nq, s.full / nq, s.empty / nq, s.look / nq, r[(size_t)(.95 * nq)]); fflush(stdout); }
}
