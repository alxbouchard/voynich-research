/* The Direction Test. Original visual report of studies 159 and 160.
   CoreGraphics/CoreText helpers adapted from this project's Room for Ink (146).
   1080 x 1350 canvas, top left origin, output BGRA. */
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
#define FCOUNT 1200
#define TAU (2*M_PI)
#define NAVY 0x0D1D27
#define INK 0x0B1F2E
#define PAPER 0xFFF6E3
#define MIST 0xD5E3DF
#define BRONZE 0xFFC88D
#define MINT 0x94EDDA
#define SEA 0x116D69
#define MUTED 0xB8CED4
#define ORANGE 0xFFA185
#define SERIF "Baskerville"
#define ITALIC "Baskerville-Italic"
#define SANS "AvenirNext-Medium"
#define BOLD "AvenirNext-DemiBold"
#define HEAVY "AvenirNext-Bold"
#define MONO "Menlo-Regular"
#define TYPEB "Menlo-Bold"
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

static void line(double x,double y,double u,double v,colour c,double a,double w){
    if(a<.002||w<=0)return;
    pen(c,a,w);CGContextBeginPath(g);CGContextMoveToPoint(g,x,y);CGContextAddLineToPoint(g,u,v);CGContextStrokePath(g);
}
static void ring(double x,double y,double r,colour c,double a,double w){if(a<.003||r<.1)return;pen(c,a,w);CGContextStrokeEllipseInRect(g,CGRectMake(x-r,y-r,r*2,r*2));}
static void dot(double x,double y,double r,colour c,double a){if(a<.003||r<.1)return;fill(c,a);CGContextFillEllipseInRect(g,CGRectMake(x-r,y-r,r*2,r*2));}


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

static int dir[3][41], hits[3], agreed, dissent, uncertain;
static void readClaims(void){
    FILE *f = result("agreement159");
    char buf[1024],*v[64];
    if(!fgets(buf,sizeof buf,f)) die("header");
    int n=0;
    while(fgets(buf,sizeof buf,f)){
        if(n>=41||csv(buf,v)<5||strcmp(v[3],v[4]))die("ring row");
        int a=0;
        for(int i=0;i<3;i++){dir[i][n]=atoi(v[i+1]);assert(abs(dir[i][n])==1);
            if(dir[i][n]>0){hits[i]++;a++;}}
        if(a==3)agreed++;else if(a==0)dissent++;else uncertain++;
        n++;
    }
    fclose(f);
    assert(n==41&&hits[0]==32&&hits[1]==38&&hits[2]==36);
    assert(agreed==31&&dissent==2&&uncertain==8);
    f=result("choices160");int matched=0;
    while(fgets(buf,sizeof buf,f)){
        if(csv(buf,v)<13||strcmp(v[1],"f70v1.12")||strcmp(v[3],"5")||strcmp(v[4],"15"))continue;
        const char*expect[]={"cheokeeo","okeodal","shol","chekey","okeolol","chees","0","tie"};
        for(int j=0;j<8;j++){if(strcmp(expect[j],v[5+j]))die("example mismatch");}
        matched++;
    }
    fclose(f);assert(matched==4);
}
static void tag(const char *left,const char *right,double a){
    txt(left,HEAVY,27,3,64,82,0,560,BRONZE,a);
    txt(right,SANS,27,1,1016,82,1,370,MIST,a);
    line(66,111,1014,111,MUTED,a*.35,1.7);
}
static void pointer(double x,double y,double r,double angle,colour c,double a,double w){
    const double px=x+r*cos(angle),py=y+r*sin(angle);
    line(px,py,px+w*4*cos(angle-.98),py+w*4*sin(angle-.98),c,a,w);
    line(px,py,px+w*4*cos(angle-2.16),py+w*4*sin(angle-2.16),c,a,w);
}
static void sweep(double x,double y,double r,double start,double end,colour c,double a,double w){
    if(a<=.003||end<=start)return;
    pen(c,a,w);CGContextBeginPath(g);CGContextAddArc(g,x,y,r,start,end,0);CGContextStrokePath(g);
}
static void disc(Photo pic,double cx,double cy,double u,double v,double radius,double zoom,double angle,double a){
    if(radius<2||a<=.002)return;
    push();CGContextAddEllipseInRect(g,CGRectMake(cx-radius,cy-radius,2*radius,2*radius));
    CGContextClip(g);frame(pic,cx,cy,u,v,zoom,angle,a);pop();
}
static void opener(void){
    double a=1-at(3.84,4.10), leg=glide(0,4.3);
    if(a<=.001)return;
    disc(book,540,548,1312,1875,410,.349+.014*leg,0,a);
    ring(540,548,421,BRONZE,.48*a,1.8);
    for(int i=0;i<120;i++){
        double t=TAU*i/120, len=i%10==0?20:5;
        line(540+426*cos(t),548+426*sin(t),540+(426+len)*cos(t),548+(426+len)*sin(t),BRONZE,a*(i%10?.39:.95),i%10?1.3:3);
    }
    double end=-M_PI_2+6.05*at(.36,3.56);
    sweep(540,548,424,-M_PI_2,end,MINT,a,5);
    if(T>.36)pointer(540,548,424,end,MINT,a*at(.36,.53),5.8);
    txt("THE VOYNICH MANUSCRIPT",HEAVY,29,5,540,74,.5,940,BRONZE,a);
    middle("Can we tell which way",SERIF,88,1094,PAPER,a);
    middle("the groups run?",ITALIC,94,1191,MINT,a);
    middle("Yale MS 408     /     f67r1",SANS,31,1282,MIST,a);
}
static void transcribe(double x,double y,const char *s,int left,int right,double a,double highlight,double size){
    int n=(int)strlen(s);
    double dx=size*.602;
    for(int j=0;j<n;j++){
        char ch[]={s[j],0}; double cx=x+(j-(n-1)*.5)*dx;
        bool edge=(j==0&&left)||(j==n-1&&right);
        txt(ch,TYPEB,size,0,cx,y,.5,size*1.05,edge?BRONZE:PAPER,a);
        if(edge)line(cx-dx*.35,y+16,cx+dx*.35,y+16,BRONZE,a*highlight,4);
    }
}
static void edges(void){
    double a=win(4.04,4.32,9.78,10.04);if(a<=.001)return;
    tag("01    /    THE TEST","f67r1   •   OUTER RING",a);
    middle("Start anywhere.",SERIF,85,238,PAPER,a);
    middle("Reverse the order, keeping each group intact.",SANS,41,311,MIST,a);
    push();CGContextClipToRect(g,CGRectMake(0,396,1080,345));
    frame(book,540,575,1734,900,1.39+.037*glide(4.25,10.2),-.452,a);pop();
    line(66,766,1014,766,MUTED,.45*a,1);
    double t=at(5.03,5.7), u=at(5.65,6.38);
    transcribe(179,881,"shdy",0,1,a,t,57);
    transcribe(496,881,"chokeody",1,1,a,t,57);
    transcribe(875,881,"ykeedal",1,0,a,u,57);
    for(int i=0;i<2;i++){
        double cx=i?694:303;
        double r=(i?u:t);
        sweep(cx,897,i?78:73,0,M_PI*r,MINT,a*r,4.4);
    }
    rise("Which order better matches",BOLD,51,1084,PAPER,5.63,a,18);
    rise("the joins in the paragraphs?",BOLD,51,1152,PAPER,5.86,a,18);
    txt("EVA transcription   /   ZL 3b",SANS,30,.3,540,1270,.5,910,MUTED,a);
}
static void dots(void){
    double a=win(10.00,10.25,15.26,15.52);if(a<.001)return;
    tag("02    /    THE RESULT","41 RINGS    •    4 SHEETS",a);
    middle("Which order fits better?",SERIF,75,232,PAPER,a);
    middle("Clockwise as recorded, or the reverse?",SANS,40,303,MIST,a);
    const char *names[]={"ZL joined","ZL split","IT"};
    for(int j=0;j<3;j++){
        double y=481+j*157;
        double shift=10.36+j*.39;
        txt(names[j],BOLD,33,0,65,y-13,0,187,PAPER,a);
        char count[32];snprintf(count,32,"%d / 41",hits[j]);
        txt(count,TYPEB,36,0,1016,y-13,1,171,MINT,a*at(shift+.82,shift+1.2));
        for(int i=0;i<41;i++){
            double x=263+27.5*(i%21), r=y-42+39*(i/21);
            double t=at(shift+i*.018,shift+i*.018+.26);
            ring(x,r,9,MUTED,a*.22,1.7);
            if(dir[j][i]>0)dot(x,r,8*t,MINT,t*a);
            else {double b=t*6.2;line(x-b,r-b,x+b,r+b,ORANGE,a*t,3.6);line(x-b,r+b,x+b,r-b,ORANGE,a*t,3.6);}
        }
    }
    dot(182,913,9,MINT,a);txt("Recorded",SANS,34,0,208,925,0,265,MIST,a);
    line(555,905,569,919,ORANGE,a,4);line(555,919,569,905,ORANGE,a,4);
    txt("Reverse",SANS,34,0,589,925,0,282,MIST,a);
    line(66,980,1014,980,MUTED,.32*a,1.5);
    rise("31 favour the recorded order",SERIF,71,1089,PAPER,11.91,a,22);
    rise("in all three settings.",ITALIC,73,1170,MINT,12.14,a,22);
    middle("2 favour the reverse. 8 change with the setting.",SANS,32,1273,MUTED,a);
}
static void trap(void){
    double a=win(15.48,15.72,20.96,21.22);if(a<=.001)return;
    tag("03    /    THE CONTROL","SYNTHETIC GROUPS",a);
    middle("What if there’s no message?",SERIF,75,234,PAPER,a);
    middle("We made up strings with two rules.",SANS,43,326,MIST,a);
    double r=at(15.83,16.37),s=at(16.1,16.76);
    transcribe(355,526,"oeey",0,1,a*r,1,80);
    transcribe(727,526,"qshl",1,0,a*r,1,80);
    transcribe(355,699,"qshl",0,1,a*s,1,80);
    transcribe(727,699,"oeel",1,0,a*s,1,80);
    for(int i=0;i<2;i++){
        double y=505+173*i,f=i?s:r;
        line(488,y,582,y,MINT,a*f,5);
        line(582,y,564,y-16,MINT,a*f,5);line(582,y,564,y+16,MINT,a*f,5);
    }
    middle("After “y” comes “q”. After “l” comes “o”.",SANS,40,812,MIST,a);
    line(65,885,1015,885,MUTED,a*.3,1.6);
    rise("1,000 / 1,000",SERIF,116,1046,MINT,17.08,a,25);
    rise("It picked the right direction",BOLD,46,1152,PAPER,17.37,a,20);
    rise("every single time.",BOLD,46,1213,PAPER,17.52,a,20);
}

static void crop(Photo src,double cx,double cy,double zoom,double ang,double x,double y,double width,double height,double a){
    push();CGContextClipToRect(g,CGRectMake(x,y,width,height));
    frame(src,x+width/2,y+height/2,cx,cy,zoom,ang,a);pop();
}
static void swap(void){
    double a=win(21.18,21.42,28.67,28.93);if(a<=.001)return;
    tag("04    /    TWO PLACES","f70v1.12   •   INNER RING",a);
    middle("Can we put them back?",SERIF,83,238,PAPER,a);
    middle("Both start with “o” and end with “l”.",SANS,41,318,MIST,a);
    double z=1.77+.12*at(21.35,24);
    crop(other,2132,1192,z,-.72,65,391,463,235,a);
    crop(other,1191,2141,z,2.45,552,391,463,235,a);
    const char*left[]={"cheokeeo","chekey"};
    const char*right[]={"shol","chees"};
    const char*words[]={"okeodal","okeolol"};
    const char*l[]={"3/4","6/7"},*r[]={"5/7","6/7"};
    double spin=glide(24.48,25.82);
    for(int i=0;i<2;i++){
        double x=296+i*488,y=840+180*i;
        double k=at(21.62+i*.25,21.99+i*.25);
        txt(words[i],TYPEB,46,0,x,691,.5,432,i?BRONZE:MINT,a*k);
        txt(left[i],MONO,41,0,204,y,.5,295,MIST,a*k);
        txt(right[i],MONO,41,0,868,y,.5,222,MIST,a*k);
        double d=at(22.65,23.18);
        txt(l[i],BOLD,36,0,204,y+59,.5,170,PAPER,a*d);
        txt(r[i],BOLD,36,0,868,y+59,.5,170,PAPER,a*d);
        double u=sin(spin*M_PI)*(i?136:-136);
        double v=(i?1:-1)*cos(spin*M_PI)*90;
        txt(words[i],TYPEB,47,0,548+u,930+v,.5,269,i?BRONZE:MINT,a*k);
        line(443+u,945+v,653+u,945+v,i?BRONZE:MINT,a*k,.5+3*k);
    }
    double f=win(22.40,22.80,24.21,24.48);
    middle("Compare each group with its neighbours.",SANS,42,1207,PAPER,a*f);
    rise("Swap them. All four distances",BOLD,46,1180,PAPER,25.15,a,24);
    rise("stay exactly the same.",BOLD,46,1243,PAPER,25.36,a,24);
}
static void proof(void){
    double a=win(28.89,29.12,34.42,34.68);if(a<=.001)return;
    tag("05    /    THE LIMIT","f67r1   •   OUTER RING",a);
    middle("One ring. 37 groups.",SERIF,81,233,PAPER,a);
    middle("How many orders tie on edge scores?",SANS,43,305,MIST,a);
    double p=glide(29.,33.6);
    disc(book,540,643,1312,1875,281,.242,0,a);
    for(int i=0;i<37;i++){
        double t=-M_PI_2+TAU*(i+.5)/37;
        double d=at(29.1+i*.03,29.25+i*.03);
        double rad=296+4*sin(t*4-p*TAU);
        bool mark=(i==2||i==9||i==22);
        dot(540+cos(t)*rad,643+sin(t)*rad,mark?11:5,mark?BRONZE:MINT,a*d);
    }
    double f=at(30.38,30.8);
    txt("AT LEAST",HEAVY,31,4,540,1023,.5,885,BRONZE,a*f);
    rise("14,376,960",SERIF,127,1153,PAPER,30.62,a,30);
    rise("orders, including the original. ZL joined.",SANS,40,1243,MIST,31.05,a,15);
}
static void ending(void){
    double a=at(34.64,34.89);if(a<=.001)return;
    tag("THE VOYNICH MANUSCRIPT","STUDIES 159 & 160",a);
    crop(book,1266,913,1.06+.05*at(34.48,39.8),-.06,0,172,1080,349,a);
    txt("WHAT WE CAN TELL",BOLD,29,4,540,627,.5,920,BRONZE,a);
    middle("Order alone can mislead.",SERIF,82,764,PAPER,a);
    middle("The text remains",ITALIC,88,892,MINT,a);
    middle("undeciphered.",ITALIC,88,989,MINT,a);
    line(104,1073,976,1073,MUTED,.36*a,1.8);
    middle("github.com/alxbouchard/voynich-research",BOLD,40,1160,PAPER,a);
    middle("Beinecke MS 408   /   Yale University",SANS,32,1230,MIST,a);
    middle("ZL 3b  ·  IT 2a  ·  Ryan Allen glyph map  /  CC BY 4.0",SANS,26,1283,MUTED,a);
}
static void draw(int idx){
    T=idx/(double)RATE; push();paper();
    opener();edges();dots();trap();swap();proof();ending();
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
    book=photo("1006194",4972,3738);other=photo("1006201",2979,3700);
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
