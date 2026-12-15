// Only simulation, policies and history generators from the two earlier studies.
#include "histories.hpp"
#include <cstdint>

// One sample is a sequence of rows [delay, state, action, error].
// Draw actions independently of outcomes. No survival filtering during fitting.
void sample(int n, int steps, int forced, int seed) {
    RNG scenes(seed), acts(seed+1);
    World w;
    for (int i=0;i<n;i++) {
        Trial z[T]; scene(z,scenes);
        for (int t=0;t<steps;t++) {
            int a = forced || acts()%2==0 ? 0 : 1 + int(acts()%2);
            uint8_t row[] = {uint8_t(z[t].d),uint8_t(z[t].state),
                             uint8_t(a),uint8_t(w.error(z[t],a))};
            assert(fwrite(row,1,4,stdout)==4);
        }
    }
}
void pairset(int n, int mode, int seed) {
    RNG rng(seed);
    World w;
    for (int i=0;i<n;i++) {
        Pair p = mode==0 ? legacy(rng) : matched(rng,w);
        for(auto h : {p.input,p.memory}) for(int t=0;t<12;t++) {
            uint8_t row[]={uint8_t(h.d[t]),uint8_t(h.err[t])};
            assert(fwrite(row,1,2,stdout)==2);
        }
    }
}
// Retain the original uniform draws for shared, action-dependent free play.
void playset(int n,int seed) {
    RNG r(seed);
    World w;
    for(int i=0;i<n;i++) {
        Trial z[T]; scene(z,r);
        for(auto& t:z) {
            float row[]={float(t.d),float(t.state),t.u,t.b};
            assert(fwrite(row,sizeof(float),4,stdout)==4);
        }
        for(float scale:{1.f,.75f}) {
            w.scale=scale;
            Ideal bayes; bayes.W=w;
            Cycle cycle;
            Fixed acc(0);
            float check[]={float(life(bayes,z,w)),float(life(cycle,z,w)),float(life(acc,z,w))};
            assert(fwrite(check,sizeof(float),3,stdout)==3);
        }
    }
}
int main(int argc,char** argv) {
    assert(argc==2 && sizeof(float)==4);
    const int seed=atoi(argv[1]);
    sample(320*128,24,0,seed);     // model fitting
    sample(8192,13,1,seed+10);     // residual screen
    sample(2048,24,0,seed+20);     // model selection
    sample(2048,24,0,seed+30);     // predictive test
    sample(4096,13,1,seed+40);     // unit ranking
    sample(4096,13,1,seed+50);     // switching test
    pairset(2048,0,seed+60);
    pairset(2048,1,seed+70);
    playset(1024,seed+80);
    return fflush(stdout)!=0;
}
