/* General sparse threshold RNN. All topology and coefficients come from the archive.
   Synchronous latches are copied through a scratch buffer. No task operations. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT __attribute__((visibility("default")))
#endif
/* Sources tagged -i occupy four little-endian bytes at offset i.
   kind 0 thresholds at k. Kinds 1/2 add bias k then pass / rectify. */
static inline void layer(uint8_t *x,const int32_t *p,const int32_t *end){
    while(p<end){
        int dst=p[0],k=p[1],n=p[2];p+=3;
        if(n>=0){
            int sum=0;
            for(int j=0;j<n;j++,p+=2)sum+=x[p[0]]*p[1];
            x[dst]=(sum>=k);
        }else{
            int code=-(n+1),kind=code&3;
            n=code>>2;
            int64_t sum=0;
            for(int j=0;j<n;j++,p+=2){
                int32_t v;
                if(p[0]<0)memcpy(&v,x-p[0],4);
                else v=x[p[0]];
                sum+=(int64_t)v*p[1];
            }
            if(!kind)x[dst]=(sum>=k);
            else{
                sum+=k;
                int32_t out=sum>INT32_MAX?INT32_MAX:sum<INT32_MIN?INT32_MIN:(int32_t)sum;
                if(kind==2 && out<0)out=0;
                memcpy(x+dst,&out,4);
            }
        }
    }
}


EXPORT void forward(uint8_t *x,const uint8_t *inputs,int steps,int cols,
                    const int32_t *rows,const int32_t *blocks,int nb,
                    const int32_t *links,int nl,int ticks,uint8_t *scratch){
    x[1]=1;
    for(int t=0;t<steps;t++){
        int phase=t==steps-1?8:t==steps-ticks?16:t>steps-ticks?4:t==steps-ticks-1?2:1;
        memcpy(x+2,inputs+t*cols,cols);
        for(int b=0;b<nb;b++){
            const int32_t *blk=blocks+b*3;
            if((uint32_t)blk[0]>31?phase!=8:!(blk[0]&phase))continue;
            layer(x,rows+blk[1],rows+blk[2]);
        }
        if(t==steps-1)break;
        for(int i=0;i<nl;i++)scratch[i]=x[links[i*3+2]];
        int changed=0;
        for(int i=0;i<nl;i++)if(links[i*3]&phase){
            int j=links[i*3+1];
            changed |= (x[j]!=scratch[i]);
            x[j]=scratch[i];
        }
        /* With identical padding frames and deterministic recurrence, a
           fixed point is invariant. Always evaluate the final readout. */
        if(phase==4 && !changed)t=steps-2;
    }
}

/* Validate array bounds and accumulator widths once before running an archive. */
EXPORT int validate(const int32_t *rows,int nr,const int32_t *b,int nb,
                    const int32_t *l,int nl,int size){
    int64_t offset=0;
    if(size<55 || nr<0 || nl<0 || nb<0)return 0;
    for(int g=0;g<nb;g++,b+=3){
        if(b[0]==0 || ((uint32_t)b[0]>31 && ((b[0]&15)!=8 || (((uint32_t)b[0]>>5)|((b[0]&16u)<<23))>=(uint32_t)size)) || offset!=b[1] || b[2]>nr)return 0;
        while(offset<b[2]){
            if(offset+3>b[2])return 0;
            int d=rows[offset],n=rows[offset+2];
            offset+=3;
            int mixed=n<0,kind=0;
            if(mixed){int code=-(n+1);kind=code&3;n=code>>2;}
            if(kind==3 || d<55 || d>=size || (kind && d>size-4) || offset+2LL*n>b[2])return 0;
            int64_t pos=0,neg=0;
            for(int k=0;k<n;k++,offset+=2){
                int src=rows[offset];
                if(src<0 && (!mixed || src<4-d))return 0;
                if(src>=d)return 0;
                int64_t w=rows[offset+1];
                if(w<0)neg+=w;else pos+=w;
                if(!mixed && (pos>INT32_MAX || neg<INT32_MIN))return 0;
                if(mixed && pos-neg>UINT32_MAX)return 0;
            }
        }
        if(offset!=b[2])return 0;
    }
    for(int r=0;r<nl;r++,l+=3)
        if(l[0]<1 || l[0]>31 || l[1]<55 || l[1]>=size || l[2]<0 || l[2]>=size)return 0;
    return offset==nr;
}
