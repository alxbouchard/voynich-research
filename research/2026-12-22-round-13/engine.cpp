// Round 13. Synthetic botanical controls. No manuscript input or network access.
// clang++ -std=c++17 -O3 -ffp-contract=off engine.cpp -o /tmp/r13
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using u64=uint64_t;
static void require(bool yes,const string& why){if(!yes)throw runtime_error(why);}
struct RNG{
    u64 n;
    u64 next(){
        u64 z=(n+=0x9e3779b97f4a7c15ULL);
        z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;
        z=(z^(z>>27))*0x94d049bb133111ebULL;
        return z^(z>>31);
    }
    int draw(int m){
        require(m>0,"empty draw");
        const u64 k=m,lim=(0ULL-k)%k;
        u64 x; do{x=next();}while(x<lim);
        return int(x%k);
    }
    bool coin(){return draw(2)!=0;}
};
constexpr int ROWS=21, BLOCKS=7, WORDS=64, REPS=16, MAXID=256;
constexpr int baseunits[BLOCKS]={1,2,2,4,4,3,2};
constexpr const char* fam[]={"R_direct","R_varied","R_distant","P_explicit","P_lexical",
    "N_copy","N_formulas","N_position","N_palette","N_uses","M_palette","M_twin"};
using Page=array<int,WORDS>;
using Line=array<int,8>;
struct Vocab{
    map<string,int> ids;
    vector<string> labels;
    array<int,MAXID> size{};
    int add(const string& word){
        auto it=ids.find(word); if(it!=ids.end())return it->second;
        int x=labels.size();
        require(x<MAXID && word.size()<=15,"dictionary too big");
        ids[word]=x; labels.push_back(word); size[x]=int(word.size()); return x;
    }
    Line line(string s){
        istringstream in(s); string word; int n=0; Line out{};
        while(in>>word){require(n<8,"long line "+s); out[n++]=add(word);}
        require(n==8,"short line "+s); return out;
    }
    vector<int> list(string s){
        vector<int> out;istringstream in(s);string word;while(in>>word)out.push_back(add(word));return out;
    }
};
struct Text {
    Vocab v;
    vector<int> bag=v.list("a a the the the the it with or in to and and on by for are one small large tall wide rare grows grows below under near stem leaf root buds shoots pairs seed dry wet soil land wood light side dark rich soft clay sandy open early late west east south north spring summer fall shade river marsh deep bases each short long many thin small white round tips tops edges wild local hairs area moist hills high very close found plants often three over about from this that they upon its have some few appear smooth usually along new upper year water ground lower trees yellow");
    vector<int> favourite=v.list("shade river moist early late light soil");
    vector<int> colours=v.list("blue pink gold gray rust plum buff pale");
    vector<int> lead=v.list("note find mark draw show");
    vector<int> art=v.list("the one");
    vector<int> join=v.list("and plus with");
    vector<Line> uses={
        v.line("collect the plant when the morning dew dries"),
        v.line("take a small sample from each mature plant"),
        v.line("press the leaves between sheets of dry paper"),
        v.line("store the seeds in a small paper bag"),
        v.line("keep each group apart from the other samples"),
        v.line("clean the tools before collecting the next specimen"),
        v.line("record the date and place in your notebook"),
        v.line("arrange the dried flowers on a clean sheet"),
        v.line("place a small label next to each specimen"),
        v.line("keep the book away from heat and moisture"),
        v.line("draw each leaf before it begins to fade"),
        v.line("show the stem from two or more angles")};
    vector<Line> positive={v.line("note the blue flower above the green leaves"),
         v.line("each plant has a blue flower in spring"),
         v.line("a blue flower grows above the long stem")};
    Line r0=v.line("note the blue leaf and the pink root");
    Line r2=v.line("leaf is blue here root is pink here");
    Line stencil=v.line("sena po gori veka na po julu dafi");
    Line position=v.line("dark seed grows near soft clay under shade");
    int blue=v.ids.at("blue"),pink=v.ids.at("pink");
    int pick(const vector<int>& a,RNG& r)const{return a[r.draw(int(a.size()))];}
    Line line(RNG& r,int block)const{
        Line out;
        for(int& x:out)x=r.draw(10)?pick(bag,r):favourite[block];
        return out;
    }
    static void put(Page& p,int y,const Line& l){copy(l.begin(),l.end(),p.begin()+8*y);}
    Page background(RNG& r,int b)const{
        Page p{};
        for(int y=0;y<8;y++){
            if(y && !r.draw(4)){
                int x=8*r.draw(y);copy_n(p.begin()+x,8,p.begin()+8*y);
            }else put(p,y,line(r,b));
        }
        return p;
    }
    Line sentence(RNG& r,int f,bool answer,bool reverse)const{
        Line l{};
        if(f==0 || f==1 || f==11){
            l=r0;
            if(f==1){
                l[0]=pick(lead,r); l[1]=pick(art,r);
                l[4]=pick(join,r); l[5]=pick(art,r);
            }
            if(reverse)swap(l[3],l[7]);
            if(reverse==answer)swap(l[2],l[6]);
        }else if(f==2){
            l=r2;
            if(reverse)swap(l[0],l[4]);
            if(reverse==answer)swap(l[2],l[6]);
        }else if(f==3 || f==4){
            l=positive[f==4?0:r.draw(int(positive.size()))];
            if(!answer)replace(l.begin(),l.end(),blue,pink);
        }else if(f==10){
            l=stencil;
            if(!answer)swap(l[2],l[6]);
        }else throw runtime_error("unknown sentence");
        return l;
    }
};
struct Pair{
    int block=0,sheet=0,answer=0; double weight=1;
    array<int,2> pos{};
    array<Page,2> page{};
};
using Book=array<Pair,ROWS>;
struct Series{
    int family;u64 seed;
    RNG content,display,perm;
    const Text& t;
    Vocab dict;
    Series(int f,int split,int index,const Text& table):
        family(f),seed((split?130900000ULL:130100000ULL)+10000*(f==11?0:f)+index),
        content{seed},display{seed+401000000ULL},perm{seed+801000000ULL},t(table),dict(table.v){}
    Book generate(){
        Book book{};
        RNG& r=content;
        int row=0,sheet=0;
        for(int b=0;b<BLOCKS;b++){
            array<Line,5> stock{};
            for(auto& l:stock)l=t.line(r,b);
            vector<int> pool;
            for(int u=0;u<baseunits[b];u++){
                ++sheet; const int copies=(sheet==2 || sheet==7 || sheet==12)?2:1;
                for(int k=0;k<copies;k++,row++){
                    Pair& p=book[row]; p.block=b;p.sheet=sheet;p.weight=1.0/copies;
                    bool early=family==7?r.draw(100)<85:r.coin();
                    p.pos={2*row+1,2*row+2};p.answer=early?1:-1;
                    if(family<=4 || family>=10){
                        bool matched=family!=1 && family!=3;
                        auto common=t.background(r,b); int y=r.draw(8); bool rev=r.coin();
                        for(int side=0;side<2;side++){
                            if(!matched){common=t.background(r,b);y=r.draw(8);rev=r.coin();}
                            p.page[side]=common;
                            Line l=t.sentence(r,family,early!=(side==1),rev);
                            Text::put(p.page[side],y,l);
                        }
                    }else if(family==5){
                        for(auto& a:p.page){
                            int j=0;while(j<WORDS){
                                if(pool.size()>=8 && r.draw(4)){
                                    int len=2+r.draw(5), window=min(160,int(pool.size()));
                                    int x=int(pool.size())-window+r.draw(window-len+1);
                                    for(int m=0;m<len && j<WORDS;m++){
                                        int val=pool[x+m];a[j++]=val;pool.push_back(val);
                                    }
                                }else{
                                    int val=t.pick(t.bag,r);a[j++]=val;pool.push_back(val);
                                }
                            }
                        }
                    }else if(family==6){
                        for(auto& a:p.page)for(int y=0;y<8;y++){
                            Line l=stock[r.coin()?0:1+r.draw(4)];
                            if(!r.draw(5))l[r.draw(8)]=t.pick(t.bag,r);
                            Text::put(a,y,l);
                        }
                    }else if(family==7){
                        for(int j=0;j<2;j++){
                            auto& a=p.page[j];a=t.background(r,b); Line l=t.position;
                            if(j==1){swap(l[0],l[1]);swap(l[4],l[5]);}
                            for(int y=0;y<8;y+=2)Text::put(a,y,l);
                        }
                    }else if(family==8){
                        int c1=t.pick(t.colours,r),c2=t.pick(t.colours,r);
                        for(auto& a:p.page){
                            a=t.background(r,b);
                            for(int y=0;y<8;y++){
                                int offset=r.draw(7);a[8*y+offset]=c1;a[8*y+offset+1]=c2;
                            }
                        }
                    }else if(family==9){
                        for(auto& a:p.page)for(int y=0;y<8;y++)
                            Text::put(a,y,t.uses[r.draw(int(t.uses.size()))]);
                    }else throw runtime_error("unknown family");
                    if(display.coin()){
                        swap(p.page[0],p.page[1]);swap(p.pos[0],p.pos[1]);p.answer=-p.answer;
                    }
                }
            }
        }
        require(row==21 && sheet==18,"size");
        if(family==11){
            int n=int(dict.labels.size());
            reverse(dict.size.begin(),dict.size.begin()+n);
            reverse(dict.labels.begin(),dict.labels.end());
            dict.ids.clear();
            for(int i=0;i<n;i++){dict.labels[i]="mark"+to_string(i);dict.ids[dict.labels[i]]=i;}
            for(auto& p:book)for(auto& a:p.page)for(int& w:a)w=n-1-w;
        }
        return book;
    }
};
using V=array<double,ROWS>;
using Keys=array<array<int,2*(WORDS+1)>,ROWS>;
using Counts=array<array<int,2*(WORDS+1)>,ROWS>;
inline double value(double m){return m>1e-10?1.0:(m< -1e-10?0.0:0.5);}
struct Profiles{
    // Reusable sparse work arrays. A token or token pair is only an index.
    Keys keys{};Counts counts{};
    array<int,ROWS> n{};
    V inv{};
    vector<int> active,stamp,total;
    vector<array<double,BLOCKS>> local;
    explicit Profiles(int size):active(size),stamp(size,-1),total(size),local(size){}
    void build(const Book& book,bool pairs){
        for(int i=0;i<ROWS;i++){
            int m=0;
            for(int j=0;j<2;j++){
                const Page& a=book[i].page[j];
                for(int x=0;x<WORDS-int(pairs);x++){
                    int id=pairs?(a[x]*MAXID+a[x+1]):a[x];
                    if(stamp[id]!=i){
                        keys[i][m]=id;counts[i][m]=0;active[id]=m++;stamp[id]=i;
                    }
                    counts[i][active[id]]+=(j?-1:1);
                }
            }
            int k=0,ss=0;
            for(int z=0;z<m;z++){
                int id=keys[i][z];stamp[id]=-1;int c=counts[i][z];
                if(c){
                    keys[i][k]=id;counts[i][k]=c;k++;ss+=c*c;
                    total[id]=0;local[id].fill(0.0);
                }
            }
            n[i]=k;inv[i]=ss>0?1.0/sqrt(double(ss)):0;
        }
    }
    V predict(const Book& book){
        // Explicitly sum only other blocks. No subtraction of a held-out label.
        for(int i=0;i<ROWS;i++){
            double factor=book[i].weight*book[i].answer*inv[i];
            for(int z=0;z<n[i];z++)
                local[keys[i][z]][book[i].block]+=factor*counts[i][z];
        }
        V out{};
        for(int i=0;i<ROWS;i++){
            double m=0;
            for(int z=0;z<n[i];z++){
                const auto& values=local[keys[i][z]];
                double sum=0;
                for(int b=0;b<BLOCKS;b++)if(b!=book[i].block)sum+=values[b];
                m+=counts[i][z]*sum;
            }
            out[i]=m*inv[i];
        }
        return out;
    }
};
V position_score(const Book& book,const Vocab& d){
    array<array<double,2>,ROWS> x{};
    for(int i=0;i<ROWS;i++){
        double k=(book[i].pos[0]-book[i].pos[1])/42.0;
        int delta=0;for(int j=0;j<WORDS;j++)
            delta+=d.size[book[i].page[0][j]]-d.size[book[i].page[1][j]];
        double y=delta/(64.0*8.0),norm=sqrt(k*k+y*y);
        if(norm)x[i]={k/norm,y/norm};
    }
    V out{};
    for(int i=0;i<ROWS;i++)for(int j=0;j<ROWS;j++)if(book[j].block!=book[i].block)
        out[i]+=(x[i][0]*x[j][0]+x[i][1]*x[j][1])*book[j].weight*book[j].answer;
    return out;
}
// Every group holds disjoint interior slots of the same width.
struct Slots {
    int size=0;
    array<int,6> where{};
};
struct Mixing{
    array<Slots,ROWS*2*8*3> groups{};
    int n=0;
    static int& at(Book& b,int i){return b[i/(2*WORDS)].page[(i/WORDS)%2][i%WORDS];}
    void prepare(const Book& b,const Vocab& d){
        n=0;
        for(int row=0;row<ROWS;row++)for(int side=0;side<2;side++){
            auto& a=b[row].page[side];int base=(2*row+side)*WORDS;
            for(int y=0;y<WORDS;y+=8){
                array<int,16> index{};array<Slots,6> chunk{};int u=0;
                for(int j=y+1;j<y+7;j++){
                    int len=d.size[a[j]];
                    if(index[len]==0)index[len]=++u;
                    auto& g=chunk[index[len]-1];g.where[g.size++]=base+j;
                }
                for(int z=0;z<u;z++)if(chunk[z].size>1)groups[n++]=chunk[z];
            }
        }
    }
    void mix(Book& book,RNG& r)const{
        for(int j=0;j<n;j++)for(int k=groups[j].size-1;k>0;k--){
            int u=r.draw(k+1);
            if(k!=u)swap(at(book,groups[j].where[k]),at(book,groups[j].where[u]));
        }
    }
};
struct Diff{
    vector<int> count=vector<int>(MAXID*MAXID);
    int moved=0,lost=0;
    static int id(const Page& a,int x){return a[x]*MAXID+a[x+1];}
    void compare(const Book& b,const Book& alt){
        for(int i=0;i<ROWS;i++)for(int j=0;j<2;j++){
            auto& a=b[i].page[j];auto& s=alt[i].page[j];
            for(int k=0;k<WORDS;k++)moved+=a[k]!=s[k];
            for(int k=0;k<WORDS-1;k++)count[id(a,k)]++;
            for(int k=0;k<WORDS-1;k++)lost+=count[id(s,k)]--<=0;
            for(int k=0;k<WORDS-1;k++){count[id(a,k)]=0;count[id(s,k)]=0;}
        }
    }
};
enum Field{C,U,B,L,S,NUM};
struct Result {
    array<V,NUM> credits{};
    array<double,NUM> score{};
    array<double,BLOCKS> rem{};
    double gain=0,min_rem=1,changed=0,lost=0;
    double average(const Book& book,int omit,array<double,NUM>& dest){
        double n=0;dest.fill(0);
        for(int i=0;i<ROWS;i++)if(omit!=book[i].block){
            n+=book[i].weight;
            for(int j=0;j<NUM;j++)dest[j]+=credits[j][i]*book[i].weight;
        }
        for(double& x:dest)x/=n;
        return dest[C]-max({0.5,dest[U],dest[L],dest[S]});
    }
};
struct Engine{
    Profiles unis=Profiles(MAXID),bi=Profiles(MAXID*MAXID);
    Mixing mix{};Diff diff{};
    Result evaluate(const Book& b,Series& s,bool verify=false){
        Result result;auto& c=result.credits;
        unis.build(b,false);V un=unis.predict(b);
        bi.build(b,true);V bg=bi.predict(b);
        V layout=position_score(b,s.dict);
        for(int i=0;i<ROWS;i++){
            int y=b[i].answer;
            c[C][i]=value((un[i]+bg[i])*y);c[U][i]=value(un[i]*y);
            c[B][i]=value(bg[i]*y);c[L][i]=value(layout[i]*y);
        }
        mix.prepare(b,s.dict);diff.moved=0;diff.lost=0;
        for(int rep=0;rep<REPS;rep++){
            Book alt=b;mix.mix(alt,s.perm);diff.compare(b,alt);
            if(verify){
                for(int i=0;i<ROWS;i++)for(int j=0;j<2;j++){
                    Page a=b[i].page[j],v=alt[i].page[j];
                    for(int k=0;k<WORDS;k++){
                        require(s.dict.size[a[k]]==s.dict.size[v[k]],"changed width");
                        if(k%8==0 || k%8==7)require(a[k]==v[k],"changed edge");
                    }
                    sort(a.begin(),a.end());sort(v.begin(),v.end());require(a==v,"changed counts");
                }
                unis.build(alt,false); V check=unis.predict(alt);
                V layout2=position_score(alt,s.dict);
                for(int i=0;i<ROWS;i++)
                    require(abs(check[i]-un[i])<1e-10 && abs(layout[i]-layout2[i])<1e-10,"baseline changed");
            }
            bi.build(alt,true);V now=bi.predict(alt);
            for(int i=0;i<ROWS;i++)c[S][i]+=value((un[i]+now[i])*b[i].answer)/REPS;
        }
        result.gain=result.average(b,-1,result.score);
        for(int q=0;q<BLOCKS;q++){
            array<double,NUM> a{};
            result.rem[q]=result.average(b,q,a);
            result.min_rem=min(result.min_rem,result.rem[q]);
        }
        result.changed=diff.moved/(double(REPS)*ROWS*2*WORDS);
        result.lost=diff.lost/(double(REPS)*ROWS*2*(WORDS-1));
        return result;
    }
};
void describe(ostream& o,const Book& b,const Vocab& d,int rep){
    for(int i=0;i<ROWS;i++){
        auto& p=b[i];
        for(int j=0;j<2;j++){
            o<<rep<<','<<i<<','<<p.block<<','<<p.sheet<<','<<p.weight<<','<<p.answer<<','<<j<<','<<p.pos[j]<<',';
            for(int k=0;k<WORDS;k++)o<<(k?" ":"")<<d.labels[p.page[j][k]];
            o<<',';
            for(int k=0;k<WORDS;k++)o<<(k?" ":"")<<d.size[p.page[j][k]];
            o<<'\n';
        }
    }
}
void verify_controls(const Text& t,Engine& solver){
    for(int f=0;f<12;f++){
        Series s(f,0,3500,t);Book b=s.generate();
        double w=0;
        for(auto& p:b){
            w+=p.weight;
            require(p.answer==1 || p.answer==-1,"bad answer");
            for(int j=0;j<2;j++){
                auto& a=p.page[j];
                bool yes=p.answer==(j?-1:1);
                int blue=count(a.begin(),a.end(),t.blue);
                if(f==0 || f==1 || f==2){
                    require(blue==1 && count(a.begin(),a.end(),t.pink)==1,"colours absent");
                    int slot=find(a.begin(),a.end(),t.blue)-a.begin();
                    int organ=f==2?a[slot-2]:a[slot+1];
                    require(organ==t.v.ids.at(yes?"leaf":"root"),"false caption");
                }
                if(f==3 || f==4)require(blue==int(yes),"wrong presence");
                if(f==9)require(blue==0,"usage leakage");
            }
        }
        require(w==18,"weight");
        Series s2=s; Result r=solver.evaluate(b,s,true);
        Book rev=b;
        for(auto& p:rev){
            swap(p.page[0],p.page[1]);swap(p.pos[0],p.pos[1]);p.answer=-p.answer;
        }
        // Shuffling coins act in storage order, so compare only unshuffled credits.
        Result rr=solver.evaluate(rev,s2,true);
        for(int v=0;v<S;v++)require(rr.credits[v]==r.credits[v],"presentation");
        for(int q=0;q<BLOCKS;q++){
            Book other=b;for(auto& p:other)if(p.block==q)p.answer=-p.answer;
            for(int use=0;use<2;use++){
                Profiles& reader=use?solver.bi:solver.unis;
                reader.build(b,bool(use)); auto a=reader.predict(b);
                reader.build(other,bool(use));auto c=reader.predict(other);
                for(int i=0;i<ROWS;i++)if(b[i].block==q)
                    require(abs(a[i]-c[i])<1e-10,"held-out truth leakage");
            }
            auto left=position_score(b,s.dict),right=position_score(other,s.dict);
            for(int i=0;i<ROWS;i++)if(b[i].block==q)
                require(abs(left[i]-right[i])<1e-10,"held-out layout leakage");
        }
        if(f==2)require(r.score[C]==0.5 && r.score[U]==0.5 && r.score[B]==0.5,"equal-profile counterexample");
    }
    Series a(0,0,2500,t),b(11,0,2500,t);
    Book pa=a.generate(),pb=b.generate();
    require(solver.evaluate(pa,a).credits==solver.evaluate(pb,b).credits,"twins");
    cout<<"PASS truth, weights, holdout, layout, masks, counts, shuffle, presentation, equal profiles, twins\n";
}
#ifndef ROUND13_NO_CLI
int main(int argc,char** argv){
    try{
        Text t; Engine solver;
        if(argc==2 && string(argv[1])=="verify"){verify_controls(t,solver);return 0;}
        if(argc==3 && string(argv[1])=="example"){
            int f=stoi(argv[2]);require(f>=0 && f<12,"index");
            Series s(f,0,3000,t);Book b=s.generate();describe(cout,b,s.dict,-1);return 0;
        }
        require(argc==4,"engine {development|reserved|audit-dev|audit-test} family index_or_count");
        string mode=argv[1];
        bool audit=mode=="audit-dev" || mode=="audit-test";bool split=mode=="reserved" || mode=="audit-test";
        require(audit || split || mode=="development","mode");
        int f=stoi(argv[2]),n=stoi(argv[3]);
        require(f>=0 && f<12 && n>=0 && n<=(split?1000:200),"arguments");
        if(audit){
            Series s(f,split,n,t);Book b=s.generate(); Mixing mix{};mix.prepare(b,s.dict);
            cout<<"rep,row,block,sheet,weight,answer,side,position,words,widths\n";
            describe(cout,b,s.dict,-1);
            for(int j=0;j<REPS;j++){Book alt=b;mix.mix(alt,s.perm);describe(cout,alt,s.dict,j);}
            return 0;
        }
        cout<<"family,book,seed,C,U,B,L,S,G,min_delete,moved,lost\n"<<setprecision(13);
        for(int k=0;k<n;k++){
            Series s(f,split,k,t);Book b=s.generate();Result r=solver.evaluate(b,s);
            cout<<fam[f]<<','<<k<<','<<s.seed;
            for(double a:r.score)cout<<','<<a;
            cout<<','<<r.gain<<','<<r.min_rem<<','<<r.changed<<','<<r.lost<<'\n';
        }
    }catch(const exception& e){cerr<<e.what()<<'\n';return 1;}
}
#endif
