/* Turn-boundary hard attention and sparse threshold recurrence.
   The model supplies coefficients, addresses and masks. No language logic. */
#include "kernel.c"
#define HEADS 8
#define BITS 16
#define LENGTH 48
#define WIDTH (BITS*LENGTH)
#define PITCH (6*HEADS+4)
#define EXTRA (2*HEADS+1)
#define PACK ((LENGTH+HEADS)*17)
#define CODEC (PACK+LENGTH*77)
EXPORT int scalar_memory_abi(void){return CODEC;}

static int32_t pack_code(const uint8_t *bits,const int32_t *row){
    int32_t code=row[BITS];
    for(int b=0;b<BITS;b++)code+=bits[b]*row[b];
    return code;
}

/* Query and write projections consume the original 16 activation bits.
   Every history cell is now one uint16, with ordered signed int32
   arithmetic. A positive tie keeps the earliest winning age. */
EXPORT int attend(uint8_t* out, const uint16_t *history, const uint8_t *q, const uint8_t *present,
                 const int32_t *weights, const uint8_t *lengths,int n, int32_t *scores){
    int best=0,which=-1;
    int32_t key[HEADS];
    const int32_t *values=NULL;
    const int32_t *decode=weights+PACK;
    memset(out,0,WIDTH);
    if(!n)return which;
    for(int h=0;h<HEADS;h++)key[h]=pack_code(q+h*BITS,weights+17*h);
    weights+=CODEC;
    for(int a=0;a<n;a++){
        int k=lengths[a];
        const uint16_t *mem=history+(size_t)a*LENGTH;
        const int32_t *w=weights;
        const int32_t *linear=w+HEADS*(6*k+1);
        int score=linear[HEADS];
        for(int h=0;h<HEADS;h++){
            const int32_t *pool=w+5*k;
            int s=0;
            for(int j=0;j<k;j++,w+=5){
                const int delta=w[0]*key[h]+w[1]*mem[j];
                s+=pool[j]*(w[2]*abs(delta)+w[3]*present[h]>=w[4]);
            }
            score+=linear[h]*(s>=pool[k]);
            w=pool+k+1;
        }
        scores[a]=score;
        if(score>best){
            best=score; which=a;
            values=linear+HEADS+1;
        }
        weights+=PITCH*k+EXTRA;
    }
    if(which>=0){
        const uint16_t *winner=history+(size_t)which*LENGTH;
        for(int j=0;j<lengths[which];j++,values+=2){
            int32_t residual=winner[j]*values[0]+values[1];
            for(int b=BITS-1;b>=0;b--){
                int32_t bit=(residual*decode[0]>=decode[1]);
                out[j*BITS+b]=(uint8_t)bit;
                decode+=2;
                if(b){
                    residual=decode[0]*residual+decode[1]*bit+decode[2];
                    decode+=3;
                }
            }
        }
    }
    return which;
}

EXPORT void shiftbank(uint16_t *history,const uint8_t *incoming,const int32_t *weights,
                      const uint8_t *lengths,int n){
    size_t offset=CODEC;
    for(int i=0;i<n;i++)offset+=PITCH*lengths[i]+EXTRA;
    for(int i=n-1;i>=0;i--){
        uint16_t *row=history+(size_t)i*LENGTH;
        const int32_t *links=weights+offset-2*lengths[i];
        for(int j=0;j<lengths[i];j++,links+=2){
            const int32_t code=i?(row-LENGTH)[j]:pack_code(incoming+j*BITS,weights+17*(HEADS+j));
            row[j]=(uint16_t)(code*links[0]+links[1]);
        }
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
            uint32_t tag=blk[0];
            if(tag>31){
                /* Only final-stage blocks have a conditional address.
                   Reuse bit 4 for the high bit of a 28-bit byte offset. */
                if(phase!=8 || !x[(tag>>5)|((tag&16u)<<23)])continue;
            }else if(!(tag&phase))continue;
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
        if(phase==4 && !changed)t=steps-2;
    }
}
