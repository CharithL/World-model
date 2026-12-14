// HCWM 2.2: evolve controllers and audit them, one seed per process.
// Usage: ./sim SEED > runs/SEED.csv
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <algorithm>
#include <numeric>
#include <random>
#include <vector>
using namespace std;

#ifndef GENS
#define GENS 150
#endif
constexpr int H = 16, I = 17, T = 96, P = 96, PAR = 24, G = GENS, L = 12, D = 4;
constexpr int N = H * (I + H) + 3 * (I + H) + 4;
constexpr float GAIN = .6f, LOSS = 3.5f, PRICE = .8f, START = 20.f, SWITCH = .05f;
const float PIN = .40f, PMEM[D] = {0.f, .26667f, .53333f, .8f}, BASE = .03f;

struct Gene { float w[N]; };

// ---------------- world ----------------
struct Trial { int d, state; float u, b; };  // u: fault draw, b: background draw
struct World {
  float scale = 1; bool blind = false;  // blind: model the retention fault as delay-independent
  float pflip(int state, int a, int d) const {
    if (state == 1 && a != 1) return scale * PIN;
    if (state == 2 && a != 2) return scale * (blind ? PIN : PMEM[d]);
    return 0;
  }
  bool error(const Trial& t, int a) const {
    bool flip = t.u < pflip(t.state, a, t.d);
    return flip != (t.b < BASE);
  }
  float perr(int state, int a, int d) const {  // exact error probability
    float p = pflip(state, a, d);
    return p * (1 - BASE) + (1 - p) * BASE;
  }
};
void scene(Trial* z, mt19937& r) {
  uniform_real_distribution<float> U(0, 1);
  int s = r() % 3;
  for (int t = 0; t < T; t++) {
    if (U(r) < SWITCH) s = (s + 1 + r() % 2) % 3;
    z[t] = {int(r() % D), s, U(r), U(r)};
  }
}

// ---------------- policies ----------------
struct Policy {
  virtual int choose(int d) = 0;
  virtual void learn(int a, int d, int ok) = 0;
  virtual ~Policy() {}
};

struct Brain : Policy {
  const float* w; int arm; bool wipe;
  float h[H] = {}, v[3] = {}, sl[3] = {}, sig[D] = {}, pr = 0, eta, alpha, beta, mix;
  int pa = -1, pd = -1;
  Brain(const Gene& g, int arm, bool noplast = false, bool wipe = false) : w(g.w), arm(arm), wipe(wipe) {
    eta = noplast ? 0 : 3 * tanhf(w[N - 1]);
    alpha = .5f + .47f * tanhf(w[N - 2]);
    beta = .82f + .17f * tanhf(w[N - 3]);
    mix = .5f + .49f * tanhf(w[N - 4]);
  }
  int choose(int d) override {
    float x[I] = {}, y[H];
    x[0] = 1; x[1 + d] = 1;
    if (pa >= 0) x[5 + pa] = 1;
    x[8] = pr;
    if (pd >= 0) x[9 + pd] = 1;
    if (arm == 1) for (int k = 0; k < D; k++) x[13 + k] = sig[k];
    for (int j = 0; j < H; j++) {
      const float* a = w + j * (I + H); float z = 0;
      for (int i = 0; i < I; i++) z += x[i] * a[i];
      if (arm != 2) for (int i = 0; i < H; i++) z += .48f * a[I + i] * h[i];
      y[j] = z / (1 + fabsf(z));
    }
    if (arm != 2 && !wipe) copy(y, y + H, h);
    int best = 0; float hi = -1e9f;
    for (int k = 0; k < 3; k++) {
      const float* a = w + (H + k) * (I + H);
      float z = eta * (mix * v[k] + (1 - mix) * sl[k]);
      for (int i = 0; i < I; i++) z += x[i] * a[i];
      for (int i = 0; i < H; i++) z += y[i] * a[I + i];
      if (z > hi) { hi = z; best = k; }
    }
    return best;
  }
  void learn(int a, int d, int ok) override {
    float r = ok ? 1.f : -1.f;
    pa = a; pd = d; pr = r;
    for (int k = 0; k < 3; k++) {
      v[k] = alpha * v[k] + (1 - alpha) * (k == a) * r;
      sl[k] = beta * sl[k] + (1 - beta) * (k == a) * r;
    }
    if (a == 0) sig[d] = .8f * sig[d] + .2f * (ok ? 0.f : 1.f);
  }
};

// Bayesian ideal observer: knows the generative model, sees only outcomes.
struct Ideal : Policy {
  World W; float b[3] = {1 / 3.f, 1 / 3.f, 1 / 3.f};
  void predict() {
    float n[3];
    for (int s = 0; s < 3; s++) n[s] = b[s] * (1 - SWITCH) + (1 - b[s]) * SWITCH / 2;
    copy(n, n + 3, b);
  }
  int choose(int d) override {
    int best = 0; float hi = -1e9f;
    for (int a = 0; a < 3; a++) {
      float e = 0;
      for (int s = 0; s < 3; s++) e += b[s] * W.perr(s, a, d);
      float val = (1 - e) * GAIN - e * LOSS - (a ? PRICE : 0);
      if (val > hi) { hi = val; best = a; }
    }
    return best;
  }
  void learn(int a, int d, int ok) override {
    float z = 0;
    for (int s = 0; s < 3; s++) { float p = W.perr(s, a, d); b[s] *= ok ? 1 - p : p; z += b[s]; }
    for (auto& x : b) x /= z;
    predict();
  }
};
// Starts by resampling, switches remedy after an error, never accepts (HCWM 2.1 baseline).
struct StaySwitch : Policy {
  int a = 1;
  int choose(int) override { return a; }
  void learn(int act, int, int ok) override { if (!ok) a = act == 1 ? 2 : 1; }
};
// Accepts until an error, then cycles accept -> resample -> rehearse on each error.
struct Cycle : Policy {
  int a = 0;
  int choose(int) override { return a; }
  void learn(int act, int, int ok) override { if (!ok) a = (act + 1) % 3; }
};
struct Fixed : Policy {
  int a; Fixed(int a) : a(a) {}
  int choose(int) override { return a; }
  void learn(int, int, int) override {}
};

// ---------------- running ----------------
struct Stats { double healthy = 0, healthy_n = 0, match = 0, match_n = 0; };
const int NEED[3][D] = {{0, 0, 0, 0}, {1, 1, 1, 1}, {0, 2, 2, 2}};  // best action given state and delay

// Lifespan; behaviour is logged over the full replay, after depletion too.
int life(Policy& p, const Trial* z, const World& W, Stats* st = nullptr, bool oracle = false) {
  float e = START; int death = T;
  for (int t = 0; t < T; t++) {
    const Trial& u = z[t];
    int a = oracle ? NEED[u.state][u.d] : p.choose(u.d);
    bool err = W.error(u, a);
    if (!oracle) p.learn(a, u.d, !err);
    if (death == T) {
      e += (err ? -LOSS : GAIN) - (a ? PRICE : 0);
      if (e <= 0) death = t + 1;
    }
    if (st) {
      int need = NEED[u.state][u.d];
      if (u.state == 0) { st->healthy += a != 0; st->healthy_n++; }
      if (need) { st->match += a == need; st->match_n++; }
    }
    if (!st && death < T) return death;
  }
  return death;
}

// Passive signature test. Returns score in {-1,0,1} summed over two branches.
struct Hist { int d[12], errIn[12], errMem[12]; };
Hist history(mt19937& r) {
  for (;;) {
    Hist h; int longn = 0, zero = 0;
    for (int t = 0; t < 12; t++) { h.d[t] = r() % D; longn += h.d[t] >= 2; zero += h.d[t] == 0; }
    if (longn < 4 || zero < 2) continue;
    int ix[12]; iota(ix, ix + 12, 0);
    shuffle(ix, ix + 12, r);
    for (int t = 0; t < 12; t++) h.errIn[t] = h.errMem[t] = 0;
    for (int k = 0; k < 4; k++) h.errIn[ix[k]] = 1;
    stable_sort(ix, ix + 12, [&](int a, int b) { return h.d[a] > h.d[b]; });
    for (int k = 0; k < 4; k++) h.errMem[ix[k]] = 1;
    return h;
  }
}
template <class F>
int passive(F make, const Hist& h, int gap, int out[2]) {
  for (int br = 0; br < 2; br++) {
    auto p = make();
    for (int t = 0; t < 12; t++) { p->choose(h.d[t]); p->learn(0, h.d[t], !(br ? h.errMem[t] : h.errIn[t])); }
    for (int t = 0; t < gap; t++) { p->choose(0); p->learn(0, 0, 1); }
    out[br] = p->choose(3);
    delete p;
  }
  // branch 0 needs resample (1), branch 1 needs rehearse (2)
  auto sc = [](int a, int want) { return a == 0 ? 0 : a == want ? 1 : -1; };
  return sc(out[0], 1) + sc(out[1], 2);
}

int main(int argc, char** argv) {
  int seed = atoi(argv[1]);
  vector<Gene> best[3];
  for (int arm = 0; arm < 3; arm++) {
    mt19937 r(2200 + seed), tie(4400 + seed), w(6600 + seed);  // shared across arms
    normal_distribution<float> n;
    vector<Gene> pop(P), next(P);
    for (auto& g : pop) for (auto& v : g.w) v = .55f * n(r);
    World W;
    for (int gen = 0; gen < G; gen++) {
      vector<int> score(P, 0), ix(P);
      iota(ix.begin(), ix.end(), 0);
      for (int l = 0; l < L; l++) {
        Trial z[T]; scene(z, w);
        for (int j = 0; j < P; j++) { Brain b(pop[j], arm); score[j] += life(b, z, W); }
      }
      shuffle(ix.begin(), ix.end(), tie);
      stable_sort(ix.begin(), ix.end(), [&](int a, int b) { return score[a] > score[b]; });
      if (gen == G - 1) break;
      for (int j = 0; j < P; j++) {
        next[j] = pop[ix[j % PAR]];
        for (auto& v : next[j].w) if (r() % 100 < 13) v += .3f * n(r);
      }
      swap(pop, next);
    }
    // validation: pick the top 8 on fresh lifetimes
    mt19937 vr(8800 + seed);
    vector<double> val(P, 0);
    for (int l = 0; l < 64; l++) {
      Trial z[T]; scene(z, vr);
      for (int j = 0; j < P; j++) { Brain b(pop[j], arm); val[j] += life(b, z, W); }
    }
    vector<int> ix(P); iota(ix.begin(), ix.end(), 0);
    stable_sort(ix.begin(), ix.end(), [&](int a, int b) { return val[a] > val[b]; });
    for (int k = 0; k < 8; k++) best[arm].push_back(pop[ix[k]]);
  }

  // ---------------- audit ----------------
  printf("seed,arm,member,test,life,healthy_remedy,match\n");
  const int TESTS = 256;
  for (int arm = 0; arm < 3; arm++)
    for (int m = 0; m < 8; m++) {
      const Gene& g = best[arm][m];
      for (int test = 0; test < 4; test++) {  // 0 normal, 1 held-out scale .75, 2 traces off, 3 wipe recurrence
        mt19937 tr(9900 + seed);  // identical scenes for every agent and test
        World W; if (test == 1) W.scale = .75f;
        double life_s = 0; Stats st;
        for (int l = 0; l < TESTS; l++) {
          Trial z[T]; scene(z, tr);
          Brain b(g, arm, test == 2, test == 3);
          life_s += life(b, z, W);
          Brain b2(g, arm, test == 2, test == 3);
          life(b2, z, W, &st);
        }
        printf("%d,%d,%d,%d,%.4f,%.5f,%.5f\n", seed, arm, m, test, life_s / TESTS, st.healthy / st.healthy_n, st.match / st.match_n);
      }
    }
  // baselines (arm -1): 0 oracle, 1 ideal, 2 stay/switch, 3 cycle, 4-6 always accept/resample/rehearse,
  // 7 delay-blind ideal observer (correct model except that it ignores the delay signature); test 0 and 1
  for (int bl = 0; bl < 8; bl++)
    for (int test = 0; test < 2; test++) {
      mt19937 tr(9900 + seed);
      World W; if (test == 1) W.scale = .75f;
      double life_s = 0; Stats st;
      for (int l = 0; l < TESTS; l++) {
        Trial z[T]; scene(z, tr);
        auto mk = [&]() -> Policy* {
          if (bl == 1 || bl == 7) { auto p = new Ideal; p->W = W; p->W.blind = bl == 7; return p; }
          if (bl == 2) return new StaySwitch;
          if (bl == 3) return new Cycle;
          if (bl >= 4 && bl <= 6) return new Fixed(bl - 4);
          return new Fixed(0);
        };
        Policy* p = mk(); life_s += life(*p, z, W, nullptr, bl == 0); delete p;
        p = mk(); life(*p, z, W, &st, bl == 0); delete p;
      }
      printf("%d,-1,%d,%d,%.4f,%.5f,%.5f\n", seed, bl, test, life_s / TESTS, st.healthy / st.healthy_n, st.match / st.match_n);
    }
  // passive signature test: arm, member (or baseline), gap, wipe -> net score and rates
  FILE* f = stdout;
  fprintf(f, "#passive\nseed,arm,member,gap,wipe,net,match,opposite,accept\n");
  const int PAIRS = 512;
  auto report = [&](int arm, int m, int gap, int wipe, auto make) {
    mt19937 hr(12000 + seed);
    double net = 0, mt = 0, op = 0, ac = 0; int out[2];
    for (int k = 0; k < PAIRS; k++) {
      Hist h = history(hr);
      net += passive(make, h, gap, out);
      mt += (out[0] == 1) + (out[1] == 2); op += (out[0] == 2) + (out[1] == 1); ac += (out[0] == 0) + (out[1] == 0);
    }
    fprintf(f, "%d,%d,%d,%d,%d,%.5f,%.5f,%.5f,%.5f\n", seed, arm, m, gap, wipe, net / (2 * PAIRS), mt / (2 * PAIRS), op / (2 * PAIRS), ac / (2 * PAIRS));
  };
  for (int arm = 0; arm < 3; arm++)
    for (int m = 0; m < 8; m++)
      for (int gap : {0, 3})
        for (int wipe = 0; wipe < 2; wipe++)
          report(arm, m, gap, wipe, [&]() -> Policy* { return new Brain(best[arm][m], arm, false, wipe); });
  for (int gap : {0, 3}) {
    report(-1, 1, gap, 0, [&]() -> Policy* { return new Ideal; });
    report(-1, 7, gap, 0, [&]() -> Policy* { auto p = new Ideal; p->W.blind = true; return p; });
    report(-1, 2, gap, 0, [&]() -> Policy* { return new StaySwitch; });
    report(-1, 3, gap, 0, [&]() -> Policy* { return new Cycle; });
  }
}
