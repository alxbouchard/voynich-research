// A fixed-key matcher with no access to text strings, token identity or word order.
// Input contains only aggregate counts and integer weights. Reproducible MT draws.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <random>
#include <vector>
using I=std::int64_t;
constexpr int S=44,A=22;
constexpr double SCALE=100000.;
int n;
int freq[S];
I one[S][A];
I edge[S][S][A][A];
std::vector<I> penalty;
std::mt19937 rng;

template<typename T> void fetch(T &x){
    if(!std::cin.read(reinterpret_cast<char*>(&x),sizeof(T))) throw std::runtime_error("short input");
}
int pick(int k){return int(rng()%k);}
struct State{
    int y[S]{},size[A]{},total[A]{};
    I score=0;
    void initialise(){
        for(int i=0;i<n;++i)y[i]=i%A;
        for(int i=A;i<n;++i){
            int j=pick(A-i+A);
            int used[A]={};
            for(int a=A;a<i;++a)used[y[a]]=1;
            for(int a=0;a<A;++a)if(!used[a] && j--==0){y[i]=a;break;}
        }
        for(int i=n-1;i>0;--i)std::swap(y[i],y[pick(i+1)]);
        for(int i=0;i<n;++i){++size[y[i]]; total[y[i]]+=freq[i];}
        score=full();
    }
    I full()const{
        I s=0;
        int mass[A]={},card[A]={};
        for(int i=0;i<n;++i){
            s+=one[i][y[i]];
            mass[y[i]]+=freq[i];
            ++card[y[i]];
            for(int j=0;j<=i;++j)s+=edge[i][j][y[i]][y[j]];
        }
        for(int a=0;a<A;++a){
            if(mass[a]!=total[a]||card[a]!=size[a]||card[a]<1||card[a]>2)throw std::runtime_error("inconsistent key");
            s-=penalty[total[a]];
        }
        return s;
    }
    // Change one assignment, or exchange two, obtaining the exact change of score.
    I delta(int i,int j,int u,int v)const{
        int x=y[i],d=freq[i]-(j<0?0:freq[j]);
        I diff=penalty[total[x]]+penalty[total[u]]-penalty[total[x]-d]-penalty[total[u]+d];
        diff+=one[i][u]-one[i][x]+edge[i][i][u][u]-edge[i][i][x][x];
        if(j>=0){
            diff+=one[j][v]-one[j][u]+edge[j][j][v][v]-edge[j][j][u][u];
            diff+=edge[i][j][u][v]-edge[i][j][x][u];
        }
        for(int k=0;k<n;++k){
            if(k==i||k==j)continue;
            int a=y[k];
            diff+=edge[i][k][u][a]-edge[i][k][x][a];
            if(j>=0)diff+=edge[j][k][v][a]-edge[j][k][u][a];
        }
        return diff;
    }
    void apply(int i,int j,int u,int v,I gain){
        int x=y[i],d=freq[i]-(j<0?0:freq[j]);
        total[x]-=d;total[u]+=d;
        if(j<0){--size[x];++size[u];}else y[j]=v;
        y[i]=u;
        score+=gain;
    }
};
int main(){
    std::ios::sync_with_stdio(false);
    int loops,it;
    unsigned seed;
    double high,low;
    fetch(n);fetch(loops);fetch(it);fetch(seed);fetch(high);fetch(low);
    if(n<A||n>S||loops<1||it<1||low<=0||high<=0)return 2;
    int mass=0;
    for(int i=0;i<n;i++){
        fetch(freq[i]);
        if(freq[i]<1||freq[i]>1000000)return 2;
        mass+=freq[i];
    }
    penalty.resize(mass+1);
    for(int i=1;i<=mass;++i)penalty[i]=std::llround(SCALE*i*std::log(double(i)));
    for(int i=0;i<n;++i)fetch(one[i]);
    for(int i=0;i<n;++i)for(int j=0;j<=i;++j){
        fetch(edge[i][j]);
        for(int a=0;a<A;++a)for(int b=0;b<A;++b)edge[j][i][b][a]=edge[i][j][a][b];
    }
    if(std::cin.peek()!=EOF)return 3;
    rng.seed(seed);
    const double ratio=std::pow(low/high,1./it);
    for(int trial=0;trial<loops;++trial){
        State now;
        now.initialise();
        State best=now;
        double temp=high;
        for(int h=0;h<it;++h,temp*=ratio){
            int i=pick(n),j=-1,u,v=now.y[i];
            if(n>A && now.size[v]>1 && pick(2)){
                u=pick(A);
                if(now.size[u]==2)continue;
            }else{
                j=pick(n);
                u=now.y[j];
                if(u==v)continue;
            }
            I d=now.delta(i,j,u,v);
            if(d>=0||std::log((double(rng())+.5)/4294967296.)*temp*SCALE<double(d)){
                now.apply(i,j,u,v,d);
                if(now.score>best.score)best=now;
            }
            if((h&2047)==0 && now.full()!=now.score)throw std::runtime_error("delta mismatch");
        }
        if(now.full()!=now.score||best.full()!=best.score)throw std::runtime_error("bad sum");
        // Polish the best key to a local optimum, deterministically.
        for(;;){
            I max=0;
            int ii=0,jj=0,uu=0,vv=0;
            for(int i=0;i<n;++i){
                int v=best.y[i];
                for(int j=0;j<i;++j)if(best.y[j]!=v){
                    int u=best.y[j];
                    I d=best.delta(i,j,u,v);
                    if(d>max){max=d;ii=i;jj=j;uu=u;vv=v;}
                }
                if(best.size[v]>1)for(int u=0;u<A;++u)if(best.size[u]==1){
                    I d=best.delta(i,-1,u,v);
                    if(d>max){max=d;ii=i;jj=-1;uu=u;vv=v;}
                }
            }
            if(max==0)break;
            best.apply(ii,jj,uu,vv,max);
        }
        if(best.full()!=best.score)throw std::runtime_error("polish mismatch");
        std::cout<<best.score;
        for(int i=0;i<n;++i)std::cout<<" "<<best.y[i];
        std::cout<<"\n";
    }
}
