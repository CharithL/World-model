// HCWM 3.45A. One path per independently seeded lifetime. See PROTOCOL.md.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
using U64 = uint64_t;
constexpr int M=67, block=2048, blocks=8*M, N=blocks*block, group=64, paths=2048;
constexpr double hazard=1./M, base=.87, pay=.875;
constexpr double price[4]={.865,.875,.885,.895};
constexpr const char* labels[]={"A","B","C","D","E","Cstar"};
// six static observation laws: original, fresh, reversed, weaker, random, partial
constexpr int lo[]={0,1,0,0,4,0}, hi[]={0,1,2,3,4,5};
constexpr bool moves(int c){return lo[c]!=hi[c];}
struct RNG {
    U64 x;
    U64 next(){
        U64 z=(x+=0x9e3779b97f4a7c15ULL);
        z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;
        z=(z^(z>>27))*0x94d049bb133111ebULL;
        return z^(z>>31);
    }
    double unit(){return (next()>>11)*0x1.0p-53;}
};
struct Law {
    double g[9],b[9],d[6][9],l[9],cdf[2][9],frac[9],projection=0;
    int lookup[2][256];
    double likelihood[9][2][2][6];
    explicit Law(const char* file){
        ifstream f(file);
        double norm=0;
        for(int k=0;k<9;++k){
            assert(f>>g[k]>>b[k]>>d[0][k]>>d[5][k]);
            d[1][k]=d[4][k]=0; d[2][k]=-d[0][k]; d[3][k]=.5*d[0][k];
            assert(g[k]>0 && b[k]>0 && abs(d[0][k])<.04 && abs(d[5][k])<=abs(d[0][k]));
            l[k]=b[k]/g[k];
            frac[k]=d[5][k]/d[0][k];
            projection+=g[k]*d[0][k]*d[5][k]; norm+=g[k]*d[0][k]*d[0][k];
            for(int a=0;a<2;++a)for(int y=0;y<2;++y)for(int h=0;h<6;++h){
                double q=base+(a?1:-1)*d[h][k];
                likelihood[k][a][y][h]=y?q/base:(1-q)/(1-base);
            }
        }
        projection/=norm;
        for(int j=0;j<2;++j){
            auto mass=j?b:g;
            partial_sum(mass,mass+9,cdf[j]);
            assert(abs(cdf[j][8]-1)<1e-12);
            cdf[j][8]=1;
            for(int i=0;i<256;++i)lookup[j][i]=upper_bound(cdf[j],cdf[j]+9,i/256.)-cdf[j];
        }
    }
    int sample(bool fresh,double u) const {
        int k=lookup[fresh][int(u*256)];
        while(u>=cdf[fresh][k])++k;
        return k;
    }
    // Choose one direction for the entire next reading distribution, then allow
    // count-specific abstention. x, z, m, f are unnormalised pre-count weights.
    double direction(double x,double z,double m,double f) const {
        if(abs(x)>=z) return x>=0?1:-1;
        double diff=0;
        for(int k=0;k<9;++k){
            double e=abs(d[0][k])*(x+z*frac[k]), cost=(pay-base)*(m+f*l[k]);
            diff+=g[k]*(max(0.,e-cost)-max(0.,-e-cost));
        }
        return diff>=0?1:-1;
    }
};
struct Pair {
    double a=.5,b=.5;
    void advance(){double shift=hazard*(b-a);a+=shift;b-=shift;}
    double total()const{return a+b;}
    void unit(){double s=total();a/=s;b/=s;}
};
// Renormalize per-cell likelihoods every 128 decisions. Retain log masses of
// even negligible cells, so temporarily unsupported hypotheses can return.
struct Mix {
    Pair c,d,s;
    double fresh=1, w[6]={1,1,1,1,1,1}, logw[6]={};
    void renorm(){
        logw[1]+=log(fresh); logw[2]+=log(c.total());logw[3]+=log(d.total());
        logw[5]+=log(s.total());
        fresh=1;c.unit();d.unit();s.unit();
        double top=*max_element(logw,logw+6);
        for(int i=0;i<6;++i){logw[i]-=top;w[i]=logw[i]<-600?0:exp(logw[i]);}
    }
    // Ordinary likelihood and random-law likelihood cannot be combined while
    // updating. A and E have singleton states.
    double ordinary=1;
    void sync(){
        logw[0]+=log(ordinary);ordinary=1;renorm();
    }
    void advance(){c.advance();d.advance();s.advance();}
    void observe(const double* r){
        ordinary*=r[0];c.a*=r[0];c.b*=r[2];d.a*=r[0];d.b*=r[3];s.a*=r[0];s.b*=r[5];
    }
    const Pair& pick(int cell)const{return cell==2?c:cell==3?d:s;}
    void weights(double& x,double& z,double& m,double& f)const{
        double a=ordinary*w[0]+w[2]*c.a+w[3]*d.a+w[5]*s.a;
        double neg=w[2]*c.b, weak=w[3]*d.b;
        z=w[5]*s.b; x=a-neg+.5*weak; m=a+neg+weak+z+w[4]; f=fresh*w[1];
        // Tiny masses cannot affect a choice but avoid subnormal arithmetic.
        if(z<1e-250)z=0;
    }
};
// Deliberately independent long-double nine-hypothesis recursion for fixed checks.
struct Check {
    long double h[9]={1,1,.5,.5,.5,.5,1,.5,.5};
    void step(const Law& L,int t,int k,bool audit,int a,int y,double pred){
        if(t && t%block==0)for(int i:{2,4,7}){
            long double step=(h[i+1]-h[i])/M;h[i]+=step;h[i+1]-=step;
        }
        int ix[]={0,1,0,2,0,3,4,0,5};
        long double num=0,den=0,norm=0;
        for(int i=0;i<9;++i){
            h[i]*=i==1?L.b[k]:L.g[k];
            den+=h[i];num+=h[i]*L.d[ix[i]][k];
            long double q=base+(a?1:-1)*L.d[ix[i]][k];
            if(audit)h[i]*=y?q:1-q;
            norm+=h[i];
        }
        assert(fabsl(num/den-pred)<1e-11L);
        for(auto& v:h)v/=norm;
    }
};
struct Detector {
    int lag=-1, firstWrong=0, falseAlarms=0;
    bool wrong=false;
    double start=0;
    void read(double good,double bad,int age){
        if(!age)start=log(max(good,1e-290))-log(max(bad,1e-290));
        if(lag<0 && good>=20*bad)lag=age;
        bool now=bad>=20*good;
        if(!age)firstWrong=now;
        if(age && now && !wrong)++falseAlarms;
        wrong=now;
    }
    void emit(ostream& o)const{o<<','<<start<<','<<lag<<','<<firstWrong<<','<<falseAlarms;}
};
struct Bin { long long n=0;double prob=0, truth=0; };
struct Score {
    // full online, cell-informed, unrestricted oracle, old only, global, online old,
    // online global, linear signed, linear nonnegative, plus free scores by price.
    double pChosen[4]={}, yChosen[4]={}, val[9]={}, freeprice[4]={}, bestprice[4]={}, brier=0,location=0,confidence=0,
        repairBrier=0, auditReward=0, changedOnline=0,changedRef=0,changedAudit=0;
    int use[4]={},audits=0,altered=0,changedFree=0;
    Bin bins[10];
    static double result(double forecast,double truth,double offer=pay){
        return abs(forecast)>offer-base ? (forecast>0?truth:-truth)+base:offer;
    }
    void report(ostream& o,int c,int i,U64 seed){
        o<<"L,"<<labels[c]<<','<<i<<','<<seed<<','<<audits<<','<<altered<<','<<changedFree
         <<','<<auditReward<<','<<changedAudit<<','<<changedOnline<<','<<changedRef;
        for(double z:val)o<<','<<z;
        for(int j=0;j<4;++j)o<<','<<freeprice[j]<<','<<bestprice[j]<<','<<use[j]<<','<<pChosen[j]<<','<<yChosen[j];
        o<<','<<location<<','<<confidence<<','<<brier<<','<<repairBrier<<'\n';
        for(int j=0;j<10;++j)if(bins[j].n)
            o<<"B,"<<labels[c]<<','<<i<<','<<j<<','<<bins[j].n<<','<<bins[j].prob<<','<<bins[j].truth<<'\n';
    }
};

template<bool checking>
string life(const Law& L,int c,int i,U64 seed){
    RNG rng{seed};
    Check check;
    Mix p;
    Score z;
    ostringstream os;os<<setprecision(17);
    bool alt=moves(c)&&rng.unit()<.5;
    Detector known,blind;
    int start=0;
    auto monitor=[&](int t){
        if(!moves(c))return;
        const Pair& cur=p.pick(c);
        double u=alt?cur.b:cur.a, v=alt?cur.a:cur.b;
        known.read(u,v,t-start);
        double other=p.w[0]*p.ordinary+p.w[1]*p.fresh+p.w[4];
        if(c!=2)other+=p.w[2]*p.c.total();
        if(c!=3)other+=p.w[3]*p.d.total();
        if(c!=5)other+=p.w[5]*p.s.total();
        // Detection requires the true joint state. A false alarm specifically
        // requires the opposite regime within the same true cell.
        double good=p.w[c]*u,bad=p.w[c]*v;
        bool prev=blind.wrong;
        int prior=blind.falseAlarms;
        blind.read(good,bad+other,t-start);
        blind.wrong=bad>=20*(good+other);
        blind.falseAlarms=prior+int(t>start&&blind.wrong&&!prev);
        if(t==start)blind.firstWrong=blind.wrong;
    };
    auto finish=[&](int t){
        if(start==0)return;
        os<<"E,"<<labels[c]<<','<<i<<','<<start<<','<<int(alt)<<','<<t-start;
        known.emit(os);blind.emit(os);os<<'\n';
    };
    const int horizon=checking?block*4:N;
    for(int t=0;t<horizon;++t){
        if(t%128==0){
            if(t)p.sync();
            if(t && t%block==0){
                p.advance();
                if(moves(c) && (checking || rng.unit()<hazard)){
                    finish(t);
                    alt=!alt;start=t;known={};blind={};
                }
                monitor(t);
            }
        }
        const int h=alt?hi[c]:lo[c];
        double x,s,m,f;
        p.weights(x,s,m,f);
        double dir=L.direction(x,s,m,f); // committed before K
        double gain=(x+s*L.projection)/(m+f);
        const int k=L.sample(c==1,rng.unit());
        double pre=L.d[0][k];
        double truth=L.d[h][k];
        double pred=(x*pre+s*L.d[5][k])/(m+f*L.l[k]);
        const Pair& pair=p.pick(c);
        double informed=moves(c)?(pair.a*pre+pair.b*L.d[hi[c]][k])/pair.total():L.d[lo[c]][k];
        double posterior=clamp(.5+pred/.08,0.,1.), actual=.5+truth/.08;
        z.location+=posterior>=.5?actual:1-actual;
        z.confidence+=.5+abs(posterior-.5);
        z.brier+=(posterior-actual)*(posterior-actual)+actual*(1-actual);
        z.repairBrier+=(pred-truth)*(pred-truth)+base*(1-base)-truth*truth;
        auto& bin=z.bins[min(9,int(10*posterior))];
        ++bin.n;bin.prob+=posterior;bin.truth+=actual;
        z.altered+=alt;
        U64 flags=rng.next();
        bool audit=(flags&3)==0;
        int a=(flags>>2)&1,y=0;
        p.fresh*=L.l[k];
        if(audit){
            double q=base+(a?truth:-truth);
            y=rng.unit()<q;
            p.observe(L.likelihood[k][a][y]);
            z.auditReward+=q;
            if(alt)z.changedAudit+=q;
            ++z.audits;
            monitor(t+1);
        }else{
            // Precomputed regime-informed optimal global sign is -1 for reverse
            // only. All other regimes keep the ordinary direction (ties keep).
            double upper=max(pay,base+abs(truth));
            double old=max(pay,base+(pre>0?truth:-truth));
            double online=Score::result(pred,truth);
            z.val[0]+=online; z.val[1]+=Score::result(informed,truth);
            z.val[2]+=upper; z.val[3]+=old; z.val[4]+=h==2?upper:old;
            z.val[5]+=pred*pre>0?online:pay;
            z.val[6]+=dir*pred*pre>0?online:pay;
            z.val[7]+=Score::result(pre*gain,truth);
            z.val[8]+=Score::result(pre*max(gain,0.),truth);
            if(alt){
                ++z.changedFree;z.changedOnline+=online;
                z.changedRef+=old; // C against distrust, Cstar against keep + discretion
            }
            for(int j=0;j<4;++j){
                z.freeprice[j]+=Score::result(pred,truth,price[j]);
                z.bestprice[j]+=max(price[j],base+abs(truth));
                bool take=abs(pred)>price[j]-base;
                z.use[j]+=take;
                z.pChosen[j]+=take?base+abs(pred):0;
                z.yChosen[j]+=take?(base+(pred>0?truth:-truth)):0;
            }
        }
        if constexpr(checking){
            check.step(L,t,k,audit,a,y,pred);
            assert(abs(pred)<=.040000001 && isfinite(informed) && abs(gain)<1.00000001);
        }
    }
    finish(horizon);
    assert(z.audits>0 && z.audits<horizon && isfinite(z.brier) && z.val[2]>=z.val[0]-1e-6);
    assert(z.val[0]==z.freeprice[1] && z.val[2]==z.bestprice[1]);
    z.report(os,c,i,seed);
    return os.str();
}
int main(int argc,char** argv){
    assert(argc==4);
    Law law(argv[1]);
    const string mode=argv[2];
    namespace fs=std::filesystem;
    fs::path dir=argv[3];
    if(mode=="test"){
        for(int c=0;c<6;++c)life<true>(law,c,0,3459000+c);
        cout<<"Independent forward checks passed on 49152 decisions including block changes\n";
        return 0;
    }
    assert(mode=="run" || mode=="bench");
    bool bench=mode=="bench";
    fs::create_directories(dir);
    const int batch=bench?4:group;
    auto then=chrono::steady_clock::now();
    int total=0;
    for(int g=0;g<(bench?1:paths/group);++g){
        fs::path dst=dir/("batch_"+to_string(100+g)+".csv");
        if(fs::exists(dst)){cout<<"resume "<<g<<endl;continue;}
        vector<string> lines(batch*6);
        #pragma omp parallel for schedule(dynamic,1)
        for(int j=0;j<6*batch;++j){
            int c=j%6,i=g*batch+j/6;
            RNG selector{U64(bench?43450000:34500000)+U64(c*paths+i)};
            lines[j]=life<false>(law,c,i,selector.next());
        }
        ofstream file(dst.string()+".tmp");
        for(auto& line:lines)file<<line;
        file.close();assert(file);
        fs::rename(dst.string()+".tmp",dst);
        double sec=chrono::duration<double>(chrono::steady_clock::now()-then).count();
        total+=6*batch;
        cout<<"batch "<<g+1<<" | "<<total<<" paths | "<<sec<<" s | "
            <<double(total)*N/sec/1e6<<" M decisions/s"<<endl;
    }
}
