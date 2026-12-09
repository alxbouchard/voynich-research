// Anagrammes : chaque signe -> une lettre ; les lettres de chaque mot sont triées avant notation.
// usage : solveur3 lm23.bin train test graine balayages lambda T0 T1
// flux : entiers ; -1 = fin de mot, -2 = coupure (page, mot illisible). Alphabet du modèle : 22 lettres + espace (22).
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <random>
#include <algorithm>
using namespace std;
const int A=22, B=23;
static vector<float> lp; static float uni[B];
static vector<int> lire(const char* f){ vector<int> v; FILE* h=fopen(f,"r"); if(!h){perror(f);exit(1);} int x; while(fscanf(h,"%d",&x)==1) v.push_back(x); fclose(h); return v; }
static double note(const vector<int>& c, const vector<int>& key, double* cnt, long& nsig){
  double s=0; nsig=0; for(int l=0;l<A;l++) cnt[l]=0;
  int ctx=0; long code=0; const long M3=(long)B*B*B; int bag[A]; for(int l=0;l<A;l++) bag[l]=0; int nb=0; bool ok=true;
  auto emet=[&](int l){ if(ctx>=4) s+=lp[code*B+l]; else s+=log2(uni[l]); code=(code%M3)*B+l; if(ctx<4) ctx++; };
  for(int x: c){
    if(x>=0){ if(x<(int)key.size()){ bag[key[x]]++; nb++; } else ok=false; continue; }
    if(ok && nb>0){ for(int l=0;l<A;l++){ for(int k=0;k<bag[l];k++){ emet(l); cnt[l]++; } } emet(A); nsig+=nb; }
    else if(!ok){ ctx=0; code=0; }
    for(int l=0;l<A;l++) bag[l]=0; nb=0; ok=true;
    if(x==-2){ ctx=0; code=0; }
  }
  return s; }
static double pen(const double* cnt){ double N=0,p=0,q=0; for(int l=0;l<A;l++){ N+=cnt[l]; q+=uni[l]; } if(N<=0) return 0; for(int l=0;l<A;l++) if(cnt[l]>0) p+=cnt[l]*log2(cnt[l]/(N*uni[l]/q)); return p; }
int main(int argc,char**argv){
  if(argc<9){fprintf(stderr,"usage\n");return 1;}
  FILE* h=fopen(argv[1],"rb"); size_t NL=1; for(int i=0;i<5;i++) NL*=B; lp.resize(NL);
  if(!h||fread(uni,sizeof(float),B,h)!=(size_t)B||fread(lp.data(),sizeof(float),NL,h)!=NL){fprintf(stderr,"lm\n");return 1;} fclose(h);
  vector<int> c=lire(argv[2]), te=lire(argv[3]);
  unsigned seed=atoi(argv[4]); int sweeps=atoi(argv[5]); double lambda=atof(argv[6]), T0=atof(argv[7]), T1=atof(argv[8]);
  int ns=0; for(int x:c) if(x<100000) ns=max(ns,x+1);   // un numéro >= 100000 désigne un signe écarté (rare)
  mt19937 rng(seed); discrete_distribution<int> du(uni,uni+A); uniform_real_distribution<double> U(0,1);
  vector<int> key(ns); for(int s=0;s<ns;s++) key[s]=du(rng);
  vector<int> ord(ns); for(int s=0;s<ns;s++) ord[s]=s;
  vector<double> sc(A); double cnt[A]; long nt;
  for(int it=0;it<sweeps;it++){
    double T= sweeps>1? T0*pow(T1/T0,(double)it/(sweeps-1)) : T1; if(it>=sweeps-2) T=1e-9;
    shuffle(ord.begin(),ord.end(),rng);
    for(int s:ord){ double mx=-1e300;
      for(int o=0;o<A;o++){ key[s]=o; double v=note(c,key,cnt,nt); sc[o]=v-lambda*pen(cnt); mx=max(mx,sc[o]); }
      double z=0; for(int o=0;o<A;o++){ sc[o]=exp((sc[o]-mx)/T); z+=sc[o]; }
      double r=U(rng)*z; int o=0; for(;o<A-1;o++){ r-=sc[o]; if(r<=0) break; }
      key[s]=o; }
  }
  long n1,n2; double a=note(c,key,cnt,n1); double obj=a-lambda*pen(cnt); double b=note(te,key,cnt,n2);
  printf("{\"train_bits\":%.5f,\"objectif\":%.3f,\"test_bits\":%.5f,\"test_signes\":%ld,\"symboles\":%d,\"N\":%ld,\"cle\":[",-a/max(1L,n1),obj,-b/max(1L,n2),n2,ns,n1);
  for(int s=0;s<ns;s++) printf("%d%s",key[s],s+1<ns?",":""); printf("]}\n"); return 0; }
