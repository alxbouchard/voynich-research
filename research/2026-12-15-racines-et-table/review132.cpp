// Render a numbered, class-free audit sheet of the bottom 54% with registered word boxes masked.
// Needs libjpeg. Uses rectangular masks.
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
    Raster(int x,int y):w(x),h(y),a(3*x*y,235) {}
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
        s.scale_num=1; s.scale_denom=2;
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

    void plant(const string &plan,int n) {
        ifstream h(plan);
        string name; getline(h,name);
        Raster q(1,1);
        q.read(name);
        int l,t,r,b;
        while(h>>l>>t>>r>>b)
            for(int j=max(0,t/2-2);j<min(q.h,b/2+2);j++)
                for(int i=max(0,l/2-2);i<min(q.w,r/2+2);i++)
                    memset(q.at(i,j),213,3);
        int x=n%3*476+4, y=n/3*348+4;
        const double f=max(q.w/466., q.h*.54/333.);
        int ww=floor(q.w/f),hh=floor(q.h*.54/f);
        x+=(466-ww)/2; y+=333-hh;
        for(int j=0;j<hh;j++)
            for(int i=0;i<ww;i++){
                unsigned char *dst=at(x+i,y+j);
                int u0=i*f,u1=(i+1)*f,v0=q.h-int((hh-j)*f),v1=q.h-int((hh-1-j)*f);
                int a[3]={};
                for(int v=v0;v<v1;v++)for(int u=u0;u<u1;u++){
                    auto p=q.at(u,v);for(int k=0;k<3;k++)a[k]+=p[k];
                }
                for(int k=0;k<3;k++)dst[k]=a[k]/((u1-u0)*(v1-v0));
            }
        memset(at(n%3*476+4,n/3*348+5),245,20*3);
        label(n%3*476+7,n/3*348+5,n%3+1);
    }
    void write(const string& path) {
        ofstream os(path,ios::binary);
        os<<"P6\n"<<w<<" "<<h<<"\n255\n";
        os.write((char*)a.data(),a.size());
    }
};
int main(int argc,char**argv) {
    if(argc!=2)return 1;
    string s;
    for(int i=1;i<=10;i++){
        Raster sheet(1428,1392);
        for(int j=0;j<12;j++){
            if(!getline(cin,s))return 2;
            sheet.plant(s,j);
        }
        sheet.write(string(argv[1])+"/"+to_string(i)+".ppm");
    }
}
