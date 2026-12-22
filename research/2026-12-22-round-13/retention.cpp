// Post-result measurement of the existing randomizations, no additional predictor.
#define ROUND13_NO_CLI
#include "engine.cpp"
#undef ROUND13_NO_CLI

struct Census{
    long pages=0,same=0,adjacent=0,fixed=0;
};
int main(){
    Text t;
    cout<<"family,template_index,comparisons,colour_same_position,original_neighbour_after_anywhere,original_pair_same_slots\n";
    for (int f:{0,1,3,4}){
        array<Census,4> counts{};
        for(int k=0;k<1000;k++){
            Series s(f,1,k,t);
            Book original=s.generate();Mixing mixing{};
            mixing.prepare(original,s.dict);
            for(int j=0;j<REPS;j++){
                Book alt=original;
                mixing.mix(alt,s.perm);
                for(int i=0;i<ROWS;i++)for(int side:{0,1}){
                    const auto& a=original[i].page[side];
                    const auto& b=alt[i].page[side];
                    bool yes=original[i].answer==(side?-1:1);
                    int word=f<=1 || yes?t.blue:t.pink;
                    require(count(a.begin(),a.end(),word)==1 && count(b.begin(),b.end(),word)==1,"not unique");
                    int before=find(a.begin(),a.end(),word)-a.begin();
                    int after=find(b.begin(),b.end(),word)-b.begin();
                    require(before+1<WORDS && after+1<WORDS,"edge");
                    int g=0;
                    if(f>=3){
                        require(a[before+1]==t.v.ids.at("flower"),"flower");
                        int start=before-before%8;
                        for(int z=0;z<3;z++){
                            Line l=t.positive[z];
                            if(!yes)replace(l.begin(),l.end(),t.blue,t.pink);
                            if(equal(l.begin(),l.end(),a.begin()+start))g=z+1;
                        }
                        require(g!=0,"template");
                    }else require(a[before+1]==t.v.ids.at(yes?"leaf":"root"),"wrong organ");
                    auto& c=counts[g];++c.pages;
                    c.same+=before==after;
                    c.adjacent+=a[before+1]==b[after+1];
                    c.fixed+=before==after && a[before+1]==b[after+1];
                }
            }
        }
        for(int x=0;x<4;x++){
            auto& c=counts[x];
            if(c.pages)cout<<fam[f]<<','<<x<<','<<c.pages<<','<<c.same<<','<<c.adjacent<<','<<c.fixed<<'\n';
        }
    }
    return 0;
}
