/* Count row coefficients independently of the graph compiler.
   One link is a unit-gain latch, with one gate connection per skip mask
   reported separately. No data-dependent traversal is done here. */
#include <stdint.h>
__declspec(dllexport) int count_rows(const int32_t* r,int n,int64_t* out){
    for(int64_t i=0;i<n;){
        if(i+3>n)return 0;
        int h=r[i+2],op=0;
        if(h<0){int tag=-(h+1);h=tag>>2;op=1+(tag&3);}
        if(op>3 || i+3+2LL*h>n)return 0;
        out[op]++;
        out[4]+=h;
        i+=3+2LL*h;
    }
    return 1;
}
