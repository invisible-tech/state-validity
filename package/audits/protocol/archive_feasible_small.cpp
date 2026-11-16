// Twin Archive Audit: constructive upper bound by beam search over EXACT archive states.
// Every value printed is the cost of a concrete, rule-following migration plan (the beam only ever
// applies legal moves to full bank contents), so a printed value V proves that total penalty V is
// achievable. If V <= the reference's answer, the reference's answer is feasible and any program
// answer above V is proved non-optimal without appealing to the reference. If V < reference, the
// reference is wrong.
// Usage: archive_feasible [beam_width] < input   (default width 40000)
#include <bits/stdc++.h>
using namespace std;
typedef long long ll;
struct St { array<uint8_t,44> a; ll cost; array<unsigned char,24> mv; };  // mv[t]: 0 = no migration in round t, else 1 + ((b*(n-1)+j)*2 + e), e=0 erase slot j, e=1 erase slot j+1
int n; ll D; int W;
static inline uint64_t h(const array<uint8_t,44>& a, int from) {
    uint64_t x = 1469598103934665603ULL;
    for (int b = 0; b < 2; b++) for (int j = from; j < n; j++) { x ^= (uint64_t)a[b*n+j] + 0x9e3779b97f4a7c15ULL; x *= 1099511628211ULL; }
    return x;
}
int main(int argc, char** argv) {
    W = argc > 1 ? atoi(argv[1]) : 40000;
    cin >> n >> D; St s0; s0.a.fill(0); s0.cost = 0; s0.mv.fill(0);
    for (int b = 0; b < 2; b++) for (int j = 0; j < n; j++) { int v; cin >> v; s0.a[b*n+j] = (uint8_t)v; }
    vector<St> beam{ s0 };
    for (int t = 0; t < n; t++) {
        vector<St> next; next.reserve((size_t)4 * W + 1024);
        vector<ll> nkey; nkey.reserve((size_t)4 * W + 1024);
        int from = max(0, t - 1);  // slots < t-1 can never reach an uninspected slot again
        auto keyof = [&](const St& x) { ll rem = 0; for (int r = t + 1; r < n; r++) rem += x.a[r] + x.a[n + r]; return x.cost + rem; };
        auto prune = [&]() {  // keep the best W of the candidates generated so far (bounded memory)
            if ((int)next.size() <= 2 * W) return;
            vector<int> idx(next.size()); iota(idx.begin(), idx.end(), 0);
            nth_element(idx.begin(), idx.begin() + W, idx.end(), [&](int a, int b) { return nkey[a] < nkey[b]; });
            vector<St> keep; keep.reserve(2 * W + 1024); vector<ll> kk; kk.reserve(2 * W + 1024);
            for (int i = 0; i < W; i++) { keep.push_back(next[idx[i]]); kk.push_back(nkey[idx[i]]); }
            next.swap(keep); nkey.swap(kk);
        };
        for (const St& s : beam) {
            auto push = [&](St x) { x.cost += x.a[t] + x.a[n + t]; nkey.push_back(keyof(x)); next.push_back(x); if (next.size() >= (size_t)4 * W) prune(); };
            push(s);
            for (int b = 0; b < 2; b++) for (int j = from; j + 1 < n; j++) {
                St x = s; swap(x.a[b*n+j], x.a[b*n+j+1]);
                St y = x; y.a[b*n+j] = (uint8_t)D; y.mv[t] = 1 + ((b*(n-1)+j)*2 + 0); push(y);        // erase the block now at j
                St z = x; z.a[b*n+j+1] = (uint8_t)D; z.mv[t] = 1 + ((b*(n-1)+j)*2 + 1); push(z);      // erase the block now at j+1
            }
        }
        // rank by cost so far + sum of current contents of remaining slots (what no-op would pay)
        vector<pair<ll,int>> key(next.size());
        for (size_t i = 0; i < next.size(); i++) key[i] = { nkey[i], (int)i };
        sort(key.begin(), key.end());
        unordered_set<uint64_t> seen; seen.reserve(2 * W);
        beam.clear();
        for (auto& k : key) {
            uint64_t hh = h(next[k.second].a, t);  // slots <= t-1 irrelevant from now on except t itself (needed for next round's from=t)
            if (seen.insert(hh).second) { beam.push_back(next[k.second]); if ((int)beam.size() >= W) break; }
        }
    }
    ll best = LLONG_MAX; const St* bs = nullptr; for (auto& s : beam) if (s.cost < best) { best = s.cost; bs = &s; }
    cout << best << endl;
    // plan: one line per round, "t b j e" (0-indexed round, bank, left slot, erased side) or "t -" for no migration
    if (argc > 2) for (int t = 0; t < n; t++) {
        int m = bs->mv[t]; if (!m) { cout << t << " -\n"; continue; }
        m -= 1; int e = m % 2; int bj = m / 2; int b = bj / (n - 1); int j = bj % (n - 1); cout << t << " " << b << " " << j << " " << e << "\n";
    }
}
