// SPDX-License-Identifier: MIT
// Project original CAD triangles into the technical drawing depth buffer.
#include <algorithm>
#include <cmath>
#include <cstdint>
using namespace std;
extern "C" void mesh(int w,int h,int n,float* vs,int* faces,uint8_t* rgb,float* z,uint8_t* pix){
for(int t=0;t<n;t++){
 float *a=vs+3*faces[3*t],*b=vs+3*faces[3*t+1],*c=vs+3*faces[3*t+2];
 float x=b[0]-a[0],y=b[1]-a[1],u=c[0]-a[0],v=c[1]-a[1],s=b[2]-a[2],r=c[2]-a[2],d=x*v-y*u;
 if(abs(d)<.0001)continue;
 float nx=y*r-s*v,ny=s*u-x*r,nz=d;
 float q=.64+.36*max(0.f,((-nx*.3f-ny*.68f+nz*.66f)*(d>0?1:-1))/sqrt(nx*nx+ny*ny+nz*nz));
 int x0=max(0,(int)ceil(min({a[0],b[0],c[0]}))),x1=min(w-1,(int)floor(max({a[0],b[0],c[0]})));
 int y0=max(0,(int)ceil(min({a[1],b[1],c[1]}))),y1=min(h-1,(int)floor(max({a[1],b[1],c[1]})));
 for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){
 float l=((i-a[0])*v-(j-a[1])*u)/d,m=((j-a[1])*x-(i-a[0])*y)/d;
 if(l<0||m<0||l+m>1)continue;
 float e=a[2]+l*s+m*r;int p=j*w+i;
 if(e<=z[p])continue;
 z[p]=e;
 for(int k=0;k<3;k++)pix[p*3+k]=q*rgb[k];
 }}}

