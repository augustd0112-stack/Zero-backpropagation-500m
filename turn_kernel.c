/* Turn-boundary hard attention and sparse threshold recurrence.
   The model supplies coefficients, addresses and masks. No language logic. */
#include "kernel.c"
#define HEADS 8
#define BITS 16
#define LENGTH 48
#define WIDTH (BITS*LENGTH)
#define PITCH ((97+1)*HEADS+2*BITS)
#define EXTRA (3*HEADS+1)

/* Rows may shorten with age. Each has H*K independent bit coincidences
   and a masked max-pool per head. Every weight is stored signed int8. */
EXPORT int attend(uint8_t* out, const uint8_t *history, const uint8_t *q, const uint8_t *present,
                 const int8_t *weights, const uint8_t *lengths,int n, int32_t *scores){
    int best=0,which=-1;
    memset(out,0,WIDTH);
    for(int a=0;a<n;a++){
        int k=lengths[a];
        const uint8_t *mem=history+(size_t)a*WIDTH;
        const int8_t *w=weights;
        const int8_t *linear=w+HEADS*(98*k+2);
        int score=linear[HEADS];
        for(int h=0;h<HEADS;h++){
            const int8_t *pool=w+97*k;
            const uint8_t *key=q+h*BITS;
            int s=pool[k]*present[h];
            for(int j=0;j<k;j++){
                const uint8_t *v=mem+j*BITS;
                int sim=0;
                for(int b=0;b<BITS;b++){
                    int x=key[b],y=v[b];
                    int both=(w[0]*x+w[1]*y>=w[2]);
                    sim+=w[3]*both+w[4]*x+w[5]*y;
                    w+=6;
                }
                s+=pool[j]*(sim>=*w++);
            }
            score+=linear[h]*(s>=pool[k+1]);
            w=pool+k+2;
        }
        scores[a]=score;
        if(score>best){
            best=score; which=a;
            const int8_t *v=linear+HEADS+1;
            for(int j=0;j<BITS*k;j++)out[j]=(mem[j]*v[j])>0;
            memset(out+BITS*k,0,WIDTH-BITS*k);
        }
        weights+=PITCH*k+EXTRA;
    }
    return which;
}

EXPORT void shiftbank(uint8_t *history,const uint8_t *incoming,const int8_t *weights,
                      const uint8_t *lengths,int n){
    size_t offset=0;
    for(int i=0;i<n;i++)offset+=PITCH*lengths[i]+EXTRA;
    for(int i=n-1;i>=0;i--){
        uint8_t *row=history+(size_t)i*WIDTH;
        const uint8_t *prev=i?row-WIDTH:incoming;
        int bits=lengths[i]*BITS;
        const int8_t *links=weights+offset-bits;
        for(int j=0;j<bits;j++)row[j]=(prev[j]*links[j])>0;
        offset-=PITCH*lengths[i]+EXTRA;
    }
}

/* Tiled recurrent executor. A network can expose a boundary after
   preparation so the generic hard attention layer can supply activations. */
EXPORT void runphase(uint8_t *x,const uint8_t *inputs,int steps,int cols,
                    const int32_t *rows,const int32_t *blocks,int nb,
                    const int32_t *links,int nl,int ticks,uint8_t *scratch,int start,int finish){
    x[1]=1;
    for(int t=start;t<finish;t++){
        int phase=t==steps-1?8:t==steps-ticks?16:t>steps-ticks?4:t==steps-ticks-1?2:1;
        memcpy(x+2,inputs+t*cols,cols);
        for(int b=0;b<nb;b++){
            const int32_t *blk=blocks+b*3;
            if(!(blk[0]&phase))continue;
            const int32_t *p=rows+blk[1],*end=rows+blk[2];
            while(p<end){
                int dst=p[0],k=p[1],n=p[2]; p+=3;
                int sum=0;
                for(int j=0;j<n;j++,p+=2) sum+=x[p[0]]*p[1];
                x[dst]=(sum>=k);
            }
        }
        if(t==steps-1)break;
        for(int i=0;i<nl;i++)scratch[i]=x[links[i*3+2]];
        int changed=0;
        for(int i=0;i<nl;i++)if(links[i*3]&phase){
            int j=links[i*3+1];
            changed |= (x[j]!=scratch[i]);
            x[j]=scratch[i];
        }
        if(phase==4 && !changed)t=steps-2;
    }
}
