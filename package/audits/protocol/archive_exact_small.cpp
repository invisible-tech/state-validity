// Exact layered search for the shared game when values are small: full dedupe of configurations on the
// still-relevant slots (>= t-1 before round t), no pruning. Aborts if a layer exceeds LIMIT states.
// Usage: archive_exact_small [LIMIT] < input (archive format: n D rows). Prints the exact optimum or "ABORT".
#include <bits/stdc++.h>
using namespace std;
typedef long long ll; typedef array<uint8_t,44> Cfg;
int n; ll D;
struct H { size_t operator()(const Cfg& c) const { uint64_t x = 1469598103934665603ULL; for (int i = 0; i < 44; i++) { x ^= c[i] + 0x9e3779b97f4a7c15ULL; x *= 1099511628211ULL; } return x; } };
int main(int argc, char** argv) {
    size_t LIMIT = argc > 1 ? atoll(argv[1]) : 30000000;
    cin >> n >> D; Cfg s0; s0.fill(0); for (int b = 0; b < 2; b++) for (int j = 0; j < n; j++) { int v; cin >> v; s0[b*n+j] = (uint8_t)v; }
    if (D > 255) { cout << "ABORT values too large\n"; return 0; }
    unordered_map<Cfg, ll, H> layer; layer[s0] = 0;
    for (int t = 0; t < n; t++) {
        unordered_map<Cfg, ll, H> next; next.reserve(layer.size() * 8);
        int from = max(0, t - 1);
        auto put = [&](Cfg c, ll cost) {
            cost += c[t] + c[n + t];
            Cfg key = c; for (int b = 0; b < 2; b++) for (int j = 0; j < t; j++) key[b*n+j] = 0;  // slots < t irrelevant after round t
            auto it = next.find(key); if (it == next.end()) next.emplace(key, cost); else if (cost < it->second) it->second = cost;
        };
        for (auto& kv : layer) {
            const Cfg& c = kv.first; ll cost = kv.second; put(c, cost);
            for (int b = 0; b < 2; b++) for (int j = from; j + 1 < n; j++) {
                Cfg x = c; swap(x[b*n+j], x[b*n+j+1]);
                Cfg y = x; y[b*n+j] = (uint8_t)D; put(y, cost);
                Cfg z = x; z[b*n+j+1] = (uint8_t)D; put(z, cost);
            }
            if (next.size() > LIMIT) { cout << "ABORT layer " << t << " exceeds " << LIMIT << "\n"; return 0; }
        }
        layer.swap(next); cerr << "round " << t << " states " << layer.size() << "\n";
    }
    ll best = LLONG_MAX; for (auto& kv : layer) best = min(best, kv.second); cout << best << endl;
}
