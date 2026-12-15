// Render a numbered, class-free audit sheet from unmasked pixels.
// Needs libjpeg. No projection of the automatic glyph masks into the image.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <string>
#include <algorithm>
#include <fstream>
#include <iostream>
#include <sstream>
#include <jpeglib.h>
using namespace std;
struct Raster {
    int w,h;
    vector<unsigned char> a;
    Raster(int x,int y):w(x),h(y),a(3*x*y,248) {}
    unsigned char* at(int x,int y){
        if(x<0||x>=w||y<0||y>=h) abort();
        return a.data()+3*(y*w+x);
    }
    void read(const string& file) {
        FILE *p=fopen(file.c_str(),"rb");
        if(!p) abort();
        jpeg_decompress_struct s;
        jpeg_error_mgr e;
        s.err=jpeg_std_error(&e);
        jpeg_create_decompress(&s);
        jpeg_stdio_src(&s,p);
        jpeg_read_header(&s,true);
        s.out_color_space=JCS_RGB;
        jpeg_start_decompress(&s);
        w=s.output_width; h=s.output_height;
        a.resize(3*w*h);
        while(s.output_scanline<s.output_height) {
            auto k=at(0,s.output_scanline);
            jpeg_read_scanlines(&s,&k,1);
        }
        jpeg_finish_decompress(&s);
        jpeg_destroy_decompress(&s);
        fclose(p);
    }
    void label(int x,int y,int n) {
        static const int dig[10]={31599,11415,29671,29647,23497,31183,31215,29257,31727,31695};
        for(int j=0;j<15;j++) if((dig[n]>>(14-j))&1)
            for(int t=0;t<4;t++)for(int u=0;u<4;u++)
                memset(at(x+4*(j%3)+u,y+4*(j/3)+t),25,3);
    }
    void patch(Raster& img,double cx,double cy,double size,double deg,int n){
        const double r=deg*acos(-1)/180, c=cos(r),s=sin(r);
        int x0=n%5*209+9,y0=n/5*187+7;
        label(x0,y0+53,(n+1)/10);label(x0+16,y0+53,(n+1)%10);
        x0+=38;
        for(int i=0;i<164;i++) for(int j=0;j<146;j++){
            double a=(j+0.5-73)*size/164,b=(i+0.5-82)*size/164;
            double x=cx+c*a+s*b-0.5, y=cy-s*a+c*b-0.5;
            int q=floor(x),p=floor(y);
            double u=x-q,v=y-p;
            for(int k=0;k<3;k++){
                auto lerp=[&](int yy){return img.at(q,yy)[k]*(1-u)+u*img.at(q+1,yy)[k];};
                at(x0+j,y0+i)[k]=lround((1-v)*lerp(p)+v*lerp(p+1));
            }
        }
    }
    void write() {
        printf("P6\n%d %d\n255\n",w,h);
        fwrite(a.data(),1,a.size(),stdout);
    }
};
int main(){
    string row,file;
    struct Crop {string file; double x,y,s,a; int n;};
    vector<Crop> v;
    while(getline(cin,row)){
        istringstream in(row);
        Crop r={};
        getline(in,r.file,'\t');
        if(!(in>>r.x>>r.y>>r.s>>r.a)) return 2;
        r.n=v.size();v.push_back(r);
    }
    if(v.empty())return 3;
    sort(v.begin(),v.end(),[](const auto&a,const auto&b){return a.file<b.file;});
    Raster board(1045,187*((v.size()+4)/5)),img(1,1);
    for(auto r:v){
        if(file!=r.file)img.read(file=r.file);
        board.patch(img,r.x,r.y,r.s,r.a,r.n);
    }
    board.write();
}
