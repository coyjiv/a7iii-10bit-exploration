/* Pure parsing helpers; only accept the exact live AVC-input DMM shape
 * captured by v34: three open 2 MiB units of type 0x34a inside pool 0004. */
#define V16_POOL_BASE 0x10000000u
#define V16_BASE 0x11768000u
#define V16_SIZE 0x00200000u
#define V16_POOL_SIZE 0x04000000u
#define V16_COUNT 3u
struct v16_extent {u32 id,parent,attr,type,table,pict,relation,serial,pa,base,offset,size;};
struct v16_unit {u32 handle,type,status,alloc,open,rdv,serial,relation,pa,size,extent;};
struct v16_state {struct v16_extent parent, e[V16_COUNT]; struct v16_unit u[V16_COUNT]; u32 parent_count,ec[V16_COUNT],uc[V16_COUNT];};
static int v16_space(char c){return c==' '||c=='\t'||c=='\r';}
static void v16_skip(const char **p,const char *end){while(*p<end&&v16_space(**p))++*p;}
static int v16_hex(const char **p,const char *end,u32 *v){
    v16_skip(p,end);u32 x=0,n=0;
    while(*p<end){char c=**p;u32 d;
        if(c>='0'&&c<='9')d=(u32)(c-'0');
        else if(c>='a'&&c<='f')d=(u32)(c-'a'+10);
        else if(c>='A'&&c<='F')d=(u32)(c-'A'+10);
        else break;
        if(n==8)return 0;
        x=(x<<4)|d;++n;++*p;
    }
    if(!n)return 0;
    *v=x;return 1;
}
static int v16_char(const char **p,const char *end,char c){v16_skip(p,end);if(*p==end||**p!=c)return 0;++*p;return 1;}
static int v16_extent_line(const char *p,const char *end,struct v16_extent *e){
    u32 *a[]={&e->id,&e->parent,&e->attr,&e->type,&e->table,&e->pict,&e->relation,&e->serial,&e->pa};
    for(u32 i=0;i<9;i++)if(!v16_hex(&p,end,a[i])||p==end||!v16_space(*p))return 0;
    if(!v16_char(&p,end,'(')||!v16_hex(&p,end,&e->base)||!v16_char(&p,end,'+')||!v16_hex(&p,end,&e->offset)||!v16_char(&p,end,')')||!v16_hex(&p,end,&e->size))return 0;
    v16_skip(&p,end);return p==end && e->base<=e->pa && e->offset==e->pa-e->base;
}
static int v16_unit_line(const char *p,const char *end,struct v16_unit *u){
    u32 *a[]={&u->handle,&u->type,&u->status,&u->alloc,&u->open,&u->rdv,&u->serial,&u->relation,&u->pa,&u->size,&u->extent};
    for(u32 i=0;i<11;i++){if(!v16_hex(&p,end,a[i]))return 0;if(i!=10&&(p==end||!v16_space(*p)))return 0;}
    v16_skip(&p,end);return p==end||*p=='<';
}
static int v16_iomem_line(const char *p,const char *end){
    /* Require top-level System RAM, not nested resource or peripheral. */
    if(p==end||v16_space(*p))return 0;
    u32 lo,hi;if(!v16_hex(&p,end,&lo)||!v16_char(&p,end,'-')||!v16_hex(&p,end,&hi)||!v16_char(&p,end,':'))return 0;
    v16_skip(&p,end);const char label[]="System RAM";
    for(u32 i=0;i<sizeof(label)-1;i++)if(p==end||*p++!=label[i])return 0;
    v16_skip(&p,end);
    return p==end&&lo<=V16_POOL_BASE&&hi>=V16_POOL_BASE+V16_POOL_SIZE-1u;
}
static void v16_add_extent(struct v16_state *s,const struct v16_extent *e){
    if(e->pa==V16_POOL_BASE&&e->size==V16_POOL_SIZE&&e->type==0x1du){s->parent=*e;++s->parent_count;}
    if(e->type!=0x48cu||e->size!=V16_SIZE)return;
    for(u32 i=0;i<V16_COUNT;i++)if(e->pa==V16_BASE+i*V16_SIZE){s->e[i]=*e;++s->ec[i];}
}
static void v16_add_unit(struct v16_state *s,const struct v16_unit *u){
    for(u32 i=0;i<V16_COUNT;i++)if(u->pa==V16_BASE+i*V16_SIZE&&u->size==V16_SIZE){s->u[i]=*u;++s->uc[i];}
}
/* 0 = refuse, 1 = occupied extent only, 2 = matched open unit. */
static u32 v16_grade(const struct v16_state *s,u32 i){
    const struct v16_extent *e=&s->e[i];const struct v16_unit *u=&s->u[i];
    if(s->parent_count!=1||s->ec[i]!=1||e->parent!=s->parent.id||e->base!=V16_POOL_BASE||e->offset!=e->pa-V16_POOL_BASE||e->attr!=0x01000001u||e->relation==0xffffffffu||!e->relation||s->uc[i]>1)return 0;
    if(!s->uc[i])return 1;
    return u->extent==e->id&&u->relation==e->relation&&u->type==0x34au&&u->alloc==1&&u->open==1&&u->status==2?2:0;
}
static int v16_unchanged(const struct v16_state *a,const struct v16_state *b,u32 i){
    u32 ga=v16_grade(a,i),gb=v16_grade(b,i);
    if(!ga||ga!=gb||a->parent.id!=b->parent.id||a->parent.serial!=b->parent.serial||a->e[i].id!=b->e[i].id||a->e[i].relation!=b->e[i].relation||a->e[i].serial!=b->e[i].serial)return 0;
    return ga==1||(a->u[i].handle==b->u[i].handle&&a->u[i].serial==b->u[i].serial&&a->u[i].type==b->u[i].type);
}
