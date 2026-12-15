// Independent, numbered regions for archival measurements.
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
        s.scale_num=1; s.scale_denom=1;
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

    void tile(const string &src, int n, bool top, bool yale) {
        Raster im(1,1);
        if (yale) {
            ifstream f(src);
            string name; if(!getline(f,name))abort();
            im.read(name);
            int a,b,c,d;
            while (f>>a>>b>>c>>d) {
                for(int j=max(0,b-4);j<min(im.h,d+4);j++)
                    for(int i=max(0,a-4);i<min(im.w,c+4);i++)
                        memset(im.at(i,j),213,3);
            }
            if(!f.eof())abort();
        } else im.read(src);
        int y=yale?int(.05*im.h):0;
        int h=im.h-2*y;
        int l=y+(top?0:int(.39*h)), r=y+(top?int(.39*h):int(.83*h));
        int x0=n%3*508+3, y0=n/3*341+4;
        double f=max(im.w/496.,(r-l)/303.);
        int w1=int(im.w/f),h1=int((r-l)/f);
        x0+=(500-w1)/2;
        y0+=24+(305-h1)/2;
        for(int j=0;j<h1;j++)
            for(int i=0;i<w1;i++) {
                int a=i*f,b=max(a+1,int((i+1)*f));
                int c=l+int(j*f),d=max(c+1,l+int((j+1)*f));
                int total[3]={}, m=0;
                for(int v=c;v<d;v++)
                    for(int u=a;u<b;u++){
                        auto p=im.at(u,v);
                        for(int k=0;k<3;k++)total[k]+=p[k];
                        m++;
                    }
                auto out=at(x0+i,y0+j);
                for(int k=0;k<3;k++)out[k]=total[k]/m;
            }
        label(n%3*508+8,n/3*341+4,(n+1)/10);
        label(n%3*508+24,n/3*341+4,(n+1)%10);
    }
    void write(const string& path) {
        FILE *f=fopen(path.c_str(),"wb");
        if(!f) abort();
        jpeg_compress_struct s;
        jpeg_error_mgr e;
        s.err=jpeg_std_error(&e);
        jpeg_create_compress(&s);
        jpeg_stdio_dest(&s,f);
        s.image_width=w; s.image_height=h; s.input_components=3;
        s.in_color_space=JCS_RGB;
        jpeg_set_defaults(&s);
        jpeg_set_quality(&s,93,true);
        jpeg_start_compress(&s,true);
        while(s.next_scanline<s.image_height) {
            auto k=at(0,s.next_scanline);
            jpeg_write_scanlines(&s,&k,1);
        }
        jpeg_finish_compress(&s);
        jpeg_destroy_compress(&s);
        if(fclose(f))abort();
    }
};
int main(int argc,char**argv) {
    bool yale=argc==4 && string(argv[3])=="yale";
    if((argc!=3 && !yale) || (string(argv[2])!="top" && string(argv[2])!="middle")) return 2;
    string line;
    int i=0;
    while(getline(cin,line)) {
        Raster s(1524,1364);
        for(int j=0;j<12;j++){
            if(j>0 && !getline(cin,line))return 3;
            s.tile(line,j,string(argv[2])=="top",yale);
        }
        s.write(string(argv[1])+"/"+to_string(++i)+".jpg");
    }
    return 0;
}
