// Engineering views of the projected model, one triangle at a time.
#include <algorithm>
#include <cmath>
#include <cstdint>
using namespace std;
extern "C" void fill_mesh(int n,int w,int h,const float* mesh,int rgb,float* depth,uint8_t* pixels) {
 for(int j=0;j<n;j++){
    const auto p=mesh+j*9;
    const float x=p[0],y=p[1],z=p[2];
    const float ax=p[3]-x,ay=p[4]-y,az=p[5]-z,bx=p[6]-x,by=p[7]-y,bz=p[8]-z;
    const float a=ay*bz-az*by,b=az*bx-ax*bz,c=ax*by-ay*bx;
    if(c>=-1.e-8f)continue;
    int l=max(0,int(ceil(min({x,p[3],p[6]})))),r=min(w-1,int(floor(max({x,p[3],p[6]}))));
    int t=max(0,int(ceil(min({y,p[4],p[7]})))),u=min(h-1,int(floor(max({y,p[4],p[7]}))));
    float f=1.f/sqrt(a*a+b*b+c*c),dx=-a*f,dy=-b*f,dz=-c*f;
    float sun=clamp(-.41f*dx-.72f*dy+.55f*dz,0.f,1.f);
    float light=.59f+.54f*sun-.07f*dy+.12f*max(0.f,dx);
    float rim=26.f*pow(1.f-dz,3.f)+12.f*pow(max(0.f,-.24f*dx-.4f*dy+.883f*dz),22.f);
    int color[3];for(int k=0;k<3;k++)color[k]=min(255,int(rim+light*((rgb>>(16-8*k))&255)));
    for(int Y=t;Y<=u;Y++)for(int X=l;X<=r;X++){
        float U=((X-x)*by-(Y-y)*bx)/c,V=(ax*(Y-y)-ay*(X-x))/c;
        if(U<-.00001f||V<-.00001f||U+V>1.00001f)continue;
        int i=Y*w+X;float d=z+U*az+V*bz;
        if(d>depth[i]){depth[i]=d;for(int k=0;k<3;k++)pixels[3*i+k]=color[k];}
    }
 }
}
