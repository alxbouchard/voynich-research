/* Room for ink. Native CoreGraphics and CoreText visual report of study 146.
   All geometry in 1080 x 1350 top-left coordinates. Frames go to stdout. */
#include <CoreFoundation/CoreFoundation.h>
#include <CoreGraphics/CoreGraphics.h>
#include <CoreText/CoreText.h>
#include <ImageIO/ImageIO.h>
#include <math.h>
#include <stdio.h>
#include <stdarg.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>
#include <assert.h>
#include <limits.h>
#define W 1080
#define H 1350
#define RATE 30
#define FCOUNT 960
#define TAU (2*M_PI)
#define NAVY 0x081622
#define INK 0x0B1F2E
#define PAPER 0xFFF2D8
#define MIST 0xD5E3DF
#define BRONZE 0xEDB883
#define MINT 0x87E2CF
#define SEA 0x116D69
#define MUTED 0xAFCBCB
#define ORANGE 0xF6A579
#define SERIF "Baskerville"
#define ITALIC "Baskerville-Italic"
#define SANS "AvenirNext-Medium"
#define BOLD "AvenirNext-DemiBold"
#define HEAVY "AvenirNext-Bold"
#define MONO "Menlo-Regular"
#define HEB "ArialHebrew"
typedef unsigned int colour;
typedef CGImageRef Photo;
static CGContextRef g;
static CGColorSpaceRef rgb;
static Photo book,other,ground;
static uint8_t *pixels;
static double T;
static const char *sources,*csvPath;
static void die(const char*s){fprintf(stderr,"render error %s\n",s); exit(2);}
static double clamp(double x){return fmin(1.,fmax(0.,x));}
static double mix(double a,double b,double t){return a+(b-a)*t;}
static double smooth(double t){t=clamp(t);return t*t*(3-2*t);}
static double ramp(double a,double b,double t){return smooth((t-a)/(b-a));}
static double at(double a,double b){return ramp(a,b,T);}
static double glide(double a,double b){double u=clamp((T-a)/(b-a));return u*u*u*(10-15*u+6*u*u);}
static double enter(double a,double d){double u=1-clamp((T-a)/d);return 1-u*u*u*u;}
static double win(double a,double b,double c,double d){return at(a,b)*(1-at(c,d));}
static double R(colour c){return ((c>>16)&255)/255.0;}
static double G(colour c){return ((c>>8)&255)/255.0;}
static double B(colour c){return (c&255)/255.0;}
static void push(void){CGContextSaveGState(g);}
static void pop(void){CGContextRestoreGState(g);}
static void pen(colour c,double a,double w){CGContextSetRGBStrokeColor(g,R(c),G(c),B(c),clamp(a));CGContextSetLineWidth(g,w);}
static void fill(colour c,double a){CGContextSetRGBFillColor(g,R(c),G(c),B(c),clamp(a));}
static void box(double x,double y,double w,double h,colour c,double a){
    if(a<.002||w<.001||h<.001)return;
    fill(c,a);CGContextFillRect(g,CGRectMake(x,y,w,h));
}
static void line(double x,double y,double u,double v,colour c,double a,double w){
    if(a<.002||w<=0)return;
    pen(c,a,w);CGContextBeginPath(g);CGContextMoveToPoint(g,x,y);CGContextAddLineToPoint(g,u,v);CGContextStrokePath(g);
}
static void ring(double x,double y,double r,colour c,double a,double w){if(a<.003||r<.1)return;pen(c,a,w);CGContextStrokeEllipseInRect(g,CGRectMake(x-r,y-r,r*2,r*2));}
static void dot(double x,double y,double r,colour c,double a){if(a<.003||r<.1)return;fill(c,a);CGContextFillEllipseInRect(g,CGRectMake(x-r,y-r,r*2,r*2));}
static void grad(double x0,double y0,double x1,double y1,colour c,double a,double b){
    const CGFloat vals[]={R(c),G(c),B(c),a,R(c),G(c),B(c),b};
    CGGradientRef v=CGGradientCreateWithColorComponents(rgb,vals,NULL,2);
    CGContextDrawLinearGradient(g,v,CGPointMake(x0,y0),CGPointMake(x1,y1),0);CGGradientRelease(v);
}
static void shade(double y0,double y1,double amount){
    if(amount<.001)return;
    grad(0,y0,0,y1,NAVY,0,amount);
    if(y1>y0)box(0,y1,W,H-y1,NAVY,amount);
    else box(0,0,W,y1,NAVY,amount);
}
static Photo photo(const char*name,size_t w,size_t h){
    char p[PATH_MAX];snprintf(p,sizeof p,"%s/%s.jpg",sources,name);
    CFURLRef u=CFURLCreateFromFileSystemRepresentation(NULL,(const UInt8*)p,strlen(p),false);
    CGImageSourceRef s=CGImageSourceCreateWithURL(u,NULL);CFRelease(u);if(!s)die(p);
    Photo q=CGImageSourceCreateImageAtIndex(s,0,NULL);CFRelease(s);
    if(!q||CGImageGetWidth(q)!=w||CGImageGetHeight(q)!=h)die("scan dimensions");return q;
}
static void image(Photo q,double x,double y,double w,double h,double alpha){
    if(alpha<.002)return;push();CGContextSetAlpha(g,clamp(alpha));
    CGContextTranslateCTM(g,x,y+h);CGContextScaleCTM(g,1,-1);
    CGContextDrawImage(g,CGRectMake(0,0,w,h),q);pop();
}
static void frame(Photo q,double x,double y,double u,double v,double scale,double angle,double alpha){
    if(alpha<.002)return;
    push();CGContextTranslateCTM(g,x,y);CGContextRotateCTM(g,angle);
    image(q,-u*scale,-v*scale,CGImageGetWidth(q)*scale,CGImageGetHeight(q)*scale,alpha);pop();
}
static CGImageRef background(void){
    /* A deterministic navy paper grain and broad blue pool, fixed in frame. */
    uint32_t *v=malloc(W*H*4);uint32_t rs=35673;
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        rs=1664525*rs+1013904223;
        double co=(x-468.)/658.,si=(y-450.)/801.;
        double t=exp(-1.22*(co*co+si*si)),noise=(int)(rs>>28)*.27-2;
        int r=6+10*t+noise,b=26+31*t+noise,h=17+26*t+noise;
        v[y*W+x]=0xff000000u|(r<<16)|(h<<8)|b;
    }
    CGContextRef b=CGBitmapContextCreate(v,W,H,8,W*4,rgb,kCGImageAlphaPremultipliedFirst|kCGBitmapByteOrder32Little);
    CGImageRef i=CGBitmapContextCreateImage(b);CGContextRelease(b);free(v);return i;
}
static void paper(void){image(ground,0,0,W,H,1);}
static CFStringRef cfstr(const char*t){return CFStringCreateWithCString(NULL,t,kCFStringEncodingUTF8);}
typedef struct{char s[196],font[54];double size,kern,w;CTLineRef line;} Text;
static Text cache[1024];static int nc;
static Text* typeset(const char *s,const char*font,double size,double kern){
    for(int k=0;k<nc;k++)if(cache[k].size==size&&cache[k].kern==kern&&!strcmp(cache[k].font,font)&&!strcmp(cache[k].s,s))return cache+k;
    if(nc>=1024||strlen(s)>194)die("type cache");
    Text *m=cache+nc++;m->size=size;m->kern=kern;strcpy(m->font,font);strcpy(m->s,s);
    CFStringRef fn=cfstr(font);CTFontRef f=CTFontCreateWithName(fn,size,NULL);
    CFStringRef trueName=CTFontCopyPostScriptName(f);
    if(CFStringCompare(fn,trueName,0)!=kCFCompareEqualTo){
        char other[90];CFStringGetCString(trueName,other,90,kCFStringEncodingUTF8);
        fprintf(stderr,"Font %s resolved to %s\n",font,other);
    }
    CFRelease(trueName);CFRelease(fn);
    CFStringRef st=cfstr(s);
    CFNumberRef num=CFNumberCreate(NULL,kCFNumberDoubleType,&kern);
    const void *keys[]={kCTFontAttributeName,kCTForegroundColorFromContextAttributeName,kCTKernAttributeName};
    const void *vals[]={f,kCFBooleanTrue,num};
    CFDictionaryRef a=CFDictionaryCreate(NULL,keys,vals,3,&kCFTypeDictionaryKeyCallBacks,&kCFTypeDictionaryValueCallBacks);
    CFAttributedStringRef u=CFAttributedStringCreate(NULL,st,a);m->line=CTLineCreateWithAttributedString(u);
    m->w=CTLineGetTypographicBounds(m->line,NULL,NULL,NULL)-kern;
    CFRelease(num);CFRelease(u);CFRelease(a);CFRelease(st);CFRelease(f);return m;
}
static void txt(const char *s,const char *font,double size,double k,double x,double y,double align,double maxW,colour col,double a){
    if(a<.003||maxW<.01)return;Text*m=typeset(s,font,size,k);double z=fmin(1.,maxW/fmax(.01,m->w));
    push();CGContextTranslateCTM(g,x-m->w*align*z,y);CGContextScaleCTM(g,z,-z);
    CGContextSetTextMatrix(g,CGAffineTransformIdentity);CGContextSetTextPosition(g,0,0);
    fill(col,a);CTLineDraw(m->line,g);pop();
}
static void middle(const char*s,const char*f,double pt,double y,colour c,double a){
    txt(s,f,pt,0,540,y,.5,940,c,a);
}
static void cap(const char*s,double y,colour c,double a){
    txt(s,BOLD,30,4,540,y,.5,910,c,a);
}
static void rise(const char*s,const char*f,double pt,double y,colour c,double begin,double fade,double extra){
    if(T<begin||fade<=0)return;
    double p=enter(begin,.94);
    middle(s,f,pt,y+(1-p)*extra,c,fade*at(begin,begin+.36));
}

/* All plotted marks follow the archived table, in source order. */
static int csv(char *line,char *fields[]){
    int n=0;char *p=line,*f;
    while((f=strsep(&p,",\r\n"))!=NULL && n<64)fields[n++]=f;
    return n;
}
static FILE* result(const char*name){char p[PATH_MAX];snprintf(p,PATH_MAX,"%s/%s.csv",csvPath,name);FILE *f=fopen(p,"r");if(!f)die(name);return f;}
typedef struct {
    const char *key;
    double x,base,slope,bar,left,right;
    int side;
} Mark;
static Mark m[]={{.key="f104r.36.w7"},{.key="f104r.36.w8"},
                 {.key="f112v.30.w3"},{.key="f112v.30.w8"}};
static int upper[2][72],cnt[2],nUp[2],cut;
static double ratio[2][72];
static void readClaims(void){
    char row[2048], *d[64];
    FILE*f=result("crossbar");
    if(!fgets(row,sizeof row,f))die("crossbar header");
    while(fgets(row,sizeof row,f)){
        if(csv(row,d)<9)die("crossbar row");
        for(int j=0;j<4;j++)if(!strcmp(d[0],m[j].key)){
            Mark *q=&m[j]; q->x=atof(d[1]); q->base=atof(d[2]); q->slope=atof(d[3]);
            q->bar=atof(d[6]); q->left=atof(d[7]); q->right=atof(d[8]);
        }
    }
    fclose(f);
    f=result("observations");
    int n=0;
    if(!fgets(row,sizeof row,f))die("observations header");
    while(fgets(row,sizeof row,f)){
        if(csv(row,d)<13)die("observations row");
        n++;
        for(int j=0;j<4;j++)if(!strcmp(d[3],m[j].key)){
            if(strcmp(d[7],"k"))die("glyph mismatch");
            m[j].side=atoi(d[11]);
        }
    }
    if(n!=949)die("unexpected selection");fclose(f);
    f=result("lines");if(!fgets(row,sizeof row,f))die("lines header");
    while(fgets(row,sizeof row,f)){
        if(csv(row,d)<7)die("lines row");
        if(!strcmp(d[2],"f104r.36"))cut=atoi(d[6]);
    }
    if(cut!=1929)die("unexpected end of line");fclose(f);
    f=result("crossbar_pairs");if(!fgets(row,sizeof row,f))die("pair header");
    while(fgets(row,sizeof row,f)){
        if(csv(row,d)<8)die("pair row");
        if(strcmp(d[0],"px"))continue;
        int s=strcmp(d[1],"k")!=0;
        if((s&&strcmp(d[1],"t"))||cnt[s]>=72)die("pair count");
        int j=cnt[s]++;
        ratio[s][j]=atof(d[7]);
        upper[s][j]=atof(d[6])>atof(d[5]);
        nUp[s]+=upper[s][j];
    }
    if(cnt[0]!=72||cnt[1]!=38||nUp[0]!=61||nUp[1]!=27)die("results changed");
    fclose(f);
    const double expect[]={39.3,48.4,45.4,41.4};
    for(int j=0;j<4;j++){
        if(m[j].side!=(j%2?1:-1)||fabs(m[j].bar-expect[j])>.05)die("example");
    }
}
#define LEMON 0xF7D299
#define GOLD 0xF3BD78
#define SKY 0xA8ECE2
#define SEAL 0x873B21
#define AQUA 0x006758
static void crop(Photo q, double px,double py,double x,double y,double w,double h,double zoom,double alpha){
    push();CGContextClipToRect(g,CGRectMake(x,y,w,h));
    frame(q,x+w/2,y+h/2,px,py,zoom,0,alpha);pop();
}
static void rule(double x0,double x1,double y,colour c,double a){
    line(x0,y,x1,y,c,a,1.6);
}
static void dotted(double x,double y0,double y1,colour c,double a,double w){
    if(y1<y0)return;
    push();CGFloat dash[]={7,9};CGContextSetLineDash(g,0,dash,2);
    line(x,y0,x,y1,c,a,w);pop();
}
static void label(const char*s,double x,double y,colour c,double a){
    txt(s,BOLD,29,2,x,y,.5,455,c,a);
}
static void openbook(){
    double a=1-at(3.34,3.67);
    double u=glide(1.44,3.85);
    double v=glide(0,2.08);
    if(a<=0)return;
    double zoom=mix(.473+.074*v,1.86,u);
    double cx=mix(1210-128*v,1929,u),cy=mix(2248+200*v,2422,u);
    frame(book,540,571,cx,cy,zoom,0,1);
    shade(569,1030,.987);shade(336,0,.84);
    cap("THE VOYNICH MANUSCRIPT",113,LEMON,a);
    double x=540+(327-cx)*zoom,y=571+(2518-cy)*zoom;
    double w=win(.39,1.1,1.84,2.12);
    ring(x,y,55*zoom+13+16*(1-enter(.39,.89)),SEAL,w,5.5);
    ring(x,y,55*zoom+15+16*(1-enter(.39,.89)),PAPER,.89*w,2.);
    middle("What changes",SERIF,114,936-18*enter(0,.66),PAPER,a);
    middle("when there’s room?",ITALIC,106,1044+18*(1-enter(0,.73)),LEMON,a);
    txt("BEINECKE MS 408     /     FOLIO 104r",BOLD,27,2,540,1216,.5,950,MIST,a);
    box(0,0,W,H,NAVY,at(3.31,3.68));
}
static void cutscene(){
    double a=win(3.67,3.97,7.64,7.9);
    if(a<=0)return;
    cap("FOLIO 104r     /     LINES 35–36",113,LEMON,a);
    middle("Find the end",SERIF,93,248,PAPER,a);
    middle("of the line above.",ITALIC,92,344,PAPER,a);
    double z=1.86+.43*glide(3.75,6.98);
    double x0=1929.,y0=2474.;
    crop(book,x0,y0,0,442,W,451,z,a);
    double X=540+(cut-x0)*z,Y=667.5+(2458-y0)*z;
    double q=enter(4.43,.93),l=enter(5.42,.76);
    double p=q*a;
    double b=at(4.29,4.55);
    box(X,442,W-X,451,0x008973,.082*a*b);
    line(X,Y-90*q,X,Y+5*q,NAVY,p,8);line(X,Y-90*q,X,Y+5*q,LEMON,p,4.5);
    dot(X,Y,10,INK,p);dot(X,Y,6,LEMON,p);
    dotted(X,Y+11,Y+11+174*q,INK,p,3);
    for(int i=0;i<2;i++){
        Mark v=m[i];double CX=540+(v.x-x0-9)*z,CY=667.5+(v.base-v.bar*.57-y0)*z;
        double r=(1-l)*27+79;
        ring(CX,CY,r,NAVY,.9*a*l,7.3);ring(CX,CY,r,i?SKY:LEMON,a*l,4);
        line(CX,CY+r,CX,876,i?AQUA:SEAL,a*l,3.);
        dot(CX,879,6,i?AQUA:SEAL,a*l);
    }
    label("UNDER TEXT",280,968,LEMON,a*at(5.39,5.89));
    label("OPEN SPACE",800,968,SKY,a*at(5.39,5.89));
    rise("Compare these two signs.",SANS,49,1102,PAPER,4.54,a,12);
    rise("Both are transcribed as “k”.",SANS,43,1177,MIST,5.32,a,12);
}
static void measure(int j,double a,double start){
    if(a<=0)return;
    int i=j%2;Mark v=m[j];
    colour hue=i?SKY:LEMON;
    colour stroke=i?AQUA:SEAL;
    double x=i?797:283;
    double z=4.42,b0=822;
    double bar=b0-v.bar*z;
    double ref=v.x+(v.left+v.right)/2;
    double px=ref-8;
    double py=v.base+v.slope*(ref-v.x)-(b0-676)/z;
    crop(j<2?book:other,px,py,x-240,435,480,482,z,a);
    double h=enter(start,.67);
    double cx=x+(ref-px)*z;
    double dx=i?x+174:x-156;
    double xt=i?cx+37:cx-37;
    double y=b0+(dx-cx)*v.slope-h*(b0-bar);
    double p=a*at(start,start+.16);
    // Horizontal guide is anchored at the local baseline beneath the bridge.
    double yy=b0+(dx-cx)*v.slope;
    line(x-223,b0+(x-223-cx)*v.slope,x+223,b0+(x+223-cx)*v.slope,NAVY,p*.74,2.6);
    double xend=dx+(i?16:-16);
    line(xt,bar+(xt-cx)*v.slope,xend,bar+(xend-cx)*v.slope,stroke,p*h,4.1);
    line(dx,y,dx,yy,PAPER,p,9);
    line(dx,y,dx,yy,stroke,p,5.2);
    line(dx-13,yy,dx+13,yy,stroke,p,5.2);
    line(dx-13,y,dx+13,y,stroke,p,5.2);
    dot(cx,bar,10,NAVY,p*h);dot(cx,bar,6,hue,p*h);
    char s[24];snprintf(s,sizeof s,"%.1f px",v.bar);
    txt(s,BOLD,55,0,x,1003,.5,420,hue,a*at(start+.29,start+.72));
}
static void pairscene(int which){
    double start=which?14.92:7.90;
    double a=win(start,start+.25,which?18.10:14.67,which?18.36:14.92);
    if(a<=0)return;
    cap(which?"COUNTEREXAMPLE     /     112v, LINE 30":"SAME LINE     /     SAME SCALE",110,LEMON,a);
    middle(which?"Sometimes it goes":"How high is",SERIF,88,224,PAPER,a);
    middle(which?"the other way.":"the crossbar?",ITALIC,93,318,PAPER,a);
    label("UNDER TEXT",283,396,LEMON,a);
    label("OPEN SPACE",797,396,SKY,a);
    measure(which*2,a,which?15.10:8.95);measure(which*2+1,a,which?15.34:10.14);
    if(!which){
        double h=win(8.19,8.52,11.10,11.32);
        middle("Measure up from the estimated baseline.",SANS,45,1144,MIST,a*h);
        rise("Here it sits higher",SERIF,70,1135,PAPER,11.32,a,18);
        rise("in the open space.",ITALIC,69,1211,SKY,11.60,a,18);
    }else{
        rise("How often is it higher?",SERIF,74,1160,PAPER,15.72,a,16);
    }
}
static void group(int s,double y,double a){
    double start=s?21.30:19.17;
    int ncol=s?19:24;
    char txtbuf[55];
    snprintf(txtbuf,sizeof txtbuf,"“%c”",s?'t':'k');
    txt(txtbuf,SERIF,89,0,70,y,.0,149,PAPER,a);
    const double center=300;
    for(int j=0;j<cnt[s];j++){
        double x=center+j%ncol*(s?37:30),yy=y-47+(j/ncol)*35+(s?19:0);
        double u=enter(start+.018*j,.32);
        double w=(upper[s][j]?1:0);
        if(w)dot(x,yy,10.6*u,SKY,a*u);
        else ring(x,yy,8.3*u,ORANGE,a*u,3.7);
    }
    double fade=at(start+(s?.66:1.24),start+(s?1.08:1.69));
    snprintf(txtbuf,sizeof txtbuf,"%d of %d",nUp[s],cnt[s]);
    txt(txtbuf,BOLD,42,0,76,y+71,0,200,SKY,a*fade);
}
static void counts(){
    double a=win(18.36,18.66,25.23,25.49);
    if(a<=0)return;
    cap("99 LINES     /     21 PAGE SIDES",111,LEMON,a);
    middle("The same sign,",SERIF,92,237,PAPER,a);
    middle("on the same line.",ITALIC,90,335,PAPER,a);
    middle("Each dot compares crossbar heights.",SANS,43,439,MIST,a);
    dot(96,535,11,SKY,a);
    txt("Higher in open space",BOLD,36,0,127,549,0,493,SKY,a);
    ring(642,535,9,ORANGE,a,4);
    txt("Lower",BOLD,36,0,673,549,0,300,ORANGE,a);
    rule(75,1005,611,MIST,.25*a);
    group(0,746,a);
    rule(75,1005,895,MIST,.25*a);
    group(1,1018,a);
    rule(75,1005,1151,MIST,.25*a);
    middle("“k” and “t” are labels for shapes.",SANS,40,1238,MIST,a*at(19.37,19.72));
}
static void endplate(){
    double a=at(25.49,25.84),p=glide(25.10,32.0);
    crop(book,mix(307,348,p),mix(2498,2524,p),0,0,W,715,mix(1.70,2.18,p),a);
    grad(0,242,0,716,NAVY,0,a);box(0,715,W,H-715,NAVY,a);
    shade(277,0,.88*a);
    cap("THE VOYNICH MANUSCRIPT",107,PAPER,a);
    rise("The writing varies",SERIF,87,698,PAPER,25.49,a,16);
    rise("with the space above.",ITALIC,91,794,LEMON,25.74,a,17);
    rise("Its meaning is still unknown.",SANS,49,914,PAPER,26.84,a,14);
    double f=at(27.43,28.14);
    rule(130,950,997,SKY,a*.65*f);
    txt("github.com/alxbouchard/voynich-research",BOLD,42,0,540,1086,.5,966,SKY,f);
    txt("Study 146    ·    Beinecke MS 408, Yale University",SANS,31,.1,540,1176,.5,949,MIST,f);
    txt("Ryan Allen    ·    Voynich glyph map    ·    CC BY 4.0",SANS,29,.2,540,1233,.5,940,MIST,f);
}
static void draw(int idx){
    T=idx/(double)RATE; push();paper();
    if(T<3.93)openbook();
    cutscene();
    pairscene(0);pairscene(1);
    counts();
    if(T>=25.30)endplate();
    pop();
}
int main(int argc,char **argv){
    if(argc<3)die("film scan-folder tables-folder [comma-separated frame numbers]");
    sources=argv[1];csvPath=argv[2];readClaims();
    rgb=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
    pixels=calloc(W*H,4);
    g=CGBitmapContextCreate(pixels,W,H,8,W*4,rgb,kCGImageAlphaPremultipliedFirst|kCGBitmapByteOrder32Little);
    if(!g)die("bitmap");
    CGContextTranslateCTM(g,0,H);CGContextScaleCTM(g,1,-1);
    CGContextSetLineCap(g,kCGLineCapRound);CGContextSetLineJoin(g,kCGLineJoinRound);
    CGContextSetInterpolationQuality(g,kCGInterpolationMedium);
    CGContextSetShouldSmoothFonts(g,0);CGContextSetShouldAntialias(g,1);
    CGContextSetShouldSubpixelPositionFonts(g,1);CGContextSetShouldSubpixelQuantizeFonts(g,0);
    book=photo("1006256",2677,3811);other=photo("1006269",2664,3697);
    ground=background();
    bool subset=argc>3;
    char *arg=subset?argv[3]:NULL;
    for(int iter=0;iter<FCOUNT;iter++){
        int i=iter;
        if(subset){if(!arg)break;char*f=strsep(&arg,",");if(!f||!*f)die("frame id");i=atoi(f);}
        if(i<0||i>=FCOUNT)die("frame out of range");draw(i);
        if(fwrite(pixels,4,W*H,stdout)!=W*H)die("output pipe");
        if(!subset&&i%150==149)fprintf(stderr,"rendered %d / %d\n",i+1,FCOUNT);
    }
    for(int j=0;j<nc;j++)CFRelease(cache[j].line);
    CGImageRelease(ground);CGImageRelease(book);CGImageRelease(other);
    CGContextRelease(g);free(pixels);CGColorSpaceRelease(rgb);
    return fflush(stdout)?2:0;
}
