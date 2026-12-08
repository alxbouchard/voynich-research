// Chaque signe -> une lettre, un groupe de deux lettres (abréviation) ou rien (nul).
// usage : solveur2 lm.bin train test graine balayages lambda T0 T1 nul(0/1) fichier_groupes|-
// Sortie JSON : bits par signe (ajustement, réserve) et clé. Options : 0..21 lettres, 22..22+K-1 groupes, puis nul.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <random>
#include <algorithm>
using namespace std;
const int A=22, K5=5;
static vector<float> lp; static float uni[A]; static double cnul;
static vector<pair<int,int>> grp; static int NOPT, OPTNUL=-1;
static vector<int> lire(const char* f){ vector<int> v; FILE* h=fopen(f,"r"); if(!h){perror(f);exit(1);} int x; while(fscanf(h,"%d",&x)==1) v.push_back(x); fclose(h); return v; }
// renvoie la log-vraisemblance (bits) ; cnt = comptes de lettres ; ntok = signes valués
static double note(const vector<int>& c, const vector<int>& key, double* cnt, long& ntok){
  double s=0; ntok=0; int ctx=0; long code=0; const long MOD=A*A*A*A; for(int l=0;l<A;l++) cnt[l]=0;
  auto emet=[&](int l){ if(ctx>=4){ s+=lp[code*A+l]; } else { s+=log2(uni[l]); } code=(code%(MOD/A))*A+l; if(ctx<4) ctx++; cnt[l]++; };
  // code garde les 4 dernières lettres
  for(int x: c){
    if(x<0||x>=(int)key.size()){ ctx=0; code=0; continue; }
    int o=key[x]; ntok++;
    if(o==OPTNUL){ s-=cnul; continue; }
    if(o<A) emet(o); else { emet(grp[o-A].first); emet(grp[o-A].second); }
  }
  return s; }
static double pen(const double* cnt){ double N=0,p=0; for(int l=0;l<A;l++) N+=cnt[l]; if(N<=0) return 0; for(int l=0;l<A;l++) if(cnt[l]>0) p+=cnt[l]*log2(cnt[l]/(N*uni[l])); return p; }
int main(int argc,char**argv){
  if(argc<11){fprintf(stderr,"usage\n");return 1;}
  FILE* h=fopen(argv[1],"rb"); size_t NL=1; for(int i=0;i<K5;i++) NL*=A; lp.resize(NL);
  if(!h||fread(uni,sizeof(float),A,h)!=(size_t)A||fread(lp.data(),sizeof(float),NL,h)!=NL){fprintf(stderr,"lm\n");return 1;} fclose(h);
  cnul=0; for(int l=0;l<A;l++) cnul-=uni[l]*log2(uni[l]);
  vector<int> c=lire(argv[2]), te=lire(argv[3]);
  unsigned seed=atoi(argv[4]); int sweeps=atoi(argv[5]); double lambda=atof(argv[6]), T0=atof(argv[7]), T1=atof(argv[8]); int nul=atoi(argv[9]);
  if(argv[10][0]!='-'){ FILE* g=fopen(argv[10],"r"); int a,b; while(g&&fscanf(g,"%d %d",&a,&b)==2) grp.push_back({a,b}); if(g) fclose(g); }
  NOPT=A+grp.size(); if(nul){ OPTNUL=NOPT; NOPT++; }
  int ns=0; for(int x:c) ns=max(ns,x+1);
  mt19937 rng(seed); discrete_distribution<int> du(uni,uni+A); uniform_real_distribution<double> U(0,1);
  vector<int> key(ns); for(int s=0;s<ns;s++) key[s]=du(rng);
  vector<int> ord(ns); for(int s=0;s<ns;s++) ord[s]=s;
  vector<double> sc(NOPT); double cnt[A]; long nt;
  for(int it=0;it<sweeps;it++){
    int demi=sweeps/2; int ph= nul? it%demi : it; int np= nul? demi : sweeps;   // avec nuls : deux recuits successifs
    double T= np>1? T0*pow(T1/T0,(double)ph/(np-1)) : T1; if(nul && it>=demi) T=min(T, 40.0*pow(T1/40.0,(double)ph/(np-1))); if(ph>=np-2) T=1e-9;
    shuffle(ord.begin(),ord.end(),rng);
    for(int s:ord){ double mx=-1e300;
      // Les nuls ne sont permis qu'en seconde moitié : sinon « tout est nul » piège la recherche dès le départ.
      int nopt = (nul && it < sweeps/2) ? NOPT-1 : NOPT;
      for(int o=0;o<nopt;o++){ key[s]=o; double v=note(c,key,cnt,nt); sc[o]=v-lambda*pen(cnt); mx=max(mx,sc[o]); }
      double z=0; for(int o=0;o<nopt;o++){ sc[o]=exp((sc[o]-mx)/T); z+=sc[o]; }
      double r=U(rng)*z; int o=0; for(;o<nopt-1;o++){ r-=sc[o]; if(r<=0) break; }
      key[s]=o; }
  }
  long n1,n2; double a=note(c,key,cnt,n1); double obj=a-lambda*pen(cnt); double b=note(te,key,cnt,n2);
  printf("{\"train_bits\":%.5f,\"objectif\":%.3f,\"test_bits\":%.5f,\"test_signes\":%ld,\"symboles\":%d,\"N\":%ld,\"cle\":[",-a/max(1L,n1),obj,-b/max(1L,n2),n2,ns,n1);
  for(int s=0;s<ns;s++) printf("%d%s",key[s],s+1<ns?",":""); printf("]}\n"); return 0; }
