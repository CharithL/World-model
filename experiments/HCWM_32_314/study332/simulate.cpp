// 48 uninterrupted responses. Apply one common exogenous query to saved states.
// The query, candidate outcomes and selector scores never affect history.
#include "base/contrast/net.hpp"

int main(int argc,char** argv) {
    assert(argc==5);
    int pair=stoi(argv[1]);
    Model model;
    model.load(argv[2]);
    ofstream trace(argv[3],ios::binary), probes(argv[4],ios::binary);
    assert(trace && probes);
    Tape t(model);
    Env env(1180000000+pair);
    RNG rng(1190000000+pair);
    int tasks[]={0,3,4};
    for(int i=0;i<8192;++i) {
        V saved[49];
        t.reset();
        env.mode=env.g.draw(3);
        for(int step=0;step<48;++step) {
            after=rng.bit();
            int task=tasks[rng.draw(3)];
            Trial r=env.gen(0,-1,task);
            t.push(0,r.mask,r.randomBits,8*task+(r.b^r.ext));
            float row[37];
            copy_n(t.state().a,32,row);
            t.push(6);
            float p=t.values()[0];
            auto v=decide(t);
            int a=choice(v);
            row[32]=p; row[33]=v[2]; row[34]=v[3];
            row[35]=p>0; row[36]=a>1;
            trace.write((char*)row,sizeof row);
            play(t,r,p,a);
            saved[step+1]=t.state();
        }
        after=rng.bit();
        int task=1+i%2;
        Trial r=env.gen(0,-1,task);
        unsigned masks[2]={};
        for(int k=0;k<2;k++) {
            int a,b;
            do {
                a=rng.draw(8); b=rng.draw(8);
                masks[k]=(1u<<a)|(1u<<b);
            } while(a==b || a/2!=b/2 || (k && masks[k]==masks[0]));
        }
        for(int step=16;step<=48;++step) {
            t.reset(saved[step]);
            t.push(0,r.mask,r.randomBits,8*task+(r.b^r.ext));
            V h=t.state();
            t.push(6);
            float p=t.values()[0];
            auto v=decide(t);
            float row[75]={p,v[2],v[3],float(task),float(r.answer())};
            for(int k=0;k<2;k++){
                V q=h;
                for(int j=0;j<32;j++)if((masks[k]>>(j%8))&1)q[j]=-q[j];
                t.reset(q); t.push(6);
                auto target=row+5+35*k;
                copy_n(q.a,32,target);
                target[32]=t.values()[0]>0;
                target[33]=choice(decide(t))>1;
                target[34]=masks[k];
            }
            probes.write((char*)row,sizeof row);
        }
        assert(trace && probes);
    }
    trace.close(); probes.close();
    assert(trace && probes);
}
