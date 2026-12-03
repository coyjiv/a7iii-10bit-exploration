/* Live read-only polling, not an av-cam instruction hook. ARM EABI Linux. */
#ifndef LIVE_MODE
#define LIVE_MODE 1
#endif
#define LIVE_NR_exit 1
#define LIVE_NR_fork 2
#define LIVE_NR_setsid 66
#define LIVE_NR_fstatfs 100
#define LIVE_NR_nanosleep 162
#define LIVE_NR_clock_gettime 263
#define LIVE_NR_openat 322
#define LIVE_NR_unlinkat 328
#define LIVE_NR_setpriority 97
#define LIVE_TMPFS_MAGIC 0x01021994u
#define LIVE_NOFOLLOW 0x8000
#define LIVE_NAME "10bit_vbb_array_v2.bin"
#define LIVE_SAMPLES 5u
#define LIVE_INTERVAL_NS 0u
#define LIVE_INTERVAL_MS 8000u
#define ARRAY_VA 0x71772ed8u
#define ARRAY_END 0x71780f88u
#define ARRAY_N 20u
#define ARRAY_STRIDE 0xb3cu
#define ARRAY_PHYS (ARRAY_VA-PHYS_DELTA)
#define LIVE_CTX 0x64134e84u
#define LIVE_RES 0x64193c60u
#define LIVE_COPY 0x641dd308u
#define LIVE_PROFILE 0x63e3458du
#define LIVE_SYNC 0x6435643cu
#define LIVE_OUTSYNC 0x64356064u
struct live_time { u32 sec, nsec; };
struct live_header { u32 magic, version, record_size, max_samples, interval_ns, ctx, resource, copy, profile, sync, outsync, reserved; };
struct live_record {
    u32 seq, sec, nsec, status, sync, outsync, sync_after, outsync_after;
    u8 ctx[304], resource[60], copy[60], profile[6], pad[2];
    u8 prefix[0x6e4], around_a[256], around_b[256];
    u32 frame_after;
    u8 records[ARRAY_N][ARRAY_STRIDE];
};
struct live_footer { u32 magic, count, reason, reserved; };
_Static_assert(sizeof(struct live_record)==60264, "record layout");
_Static_assert(sizeof(struct live_header)==48, "header layout");
_Static_assert(sizeof(struct live_footer)==16, "footer layout");
static int live_dir(void) {
    int fd=sys_open("/tmp_network", O_RDONLY|O_DIRECTORY|LIVE_NOFOLLOW,0);
    if(fd<0) return -1;
    u32 buf[32]; memset(buf,0,sizeof buf);
    if(sc3(LIVE_NR_fstatfs,fd,buf,0)!=0 || buf[0]!=LIVE_TMPFS_MAGIC) {sys_close(fd);return -1;}
    return fd;
}
static int live_openat(int dir,const char *name,int flags) {
    return (int)sc6(LIVE_NR_openat,dir,(long)name,flags|LIVE_NOFOLLOW,0600,0,0);
}
static int live_write_all(int fd,const void *data,u32 len) {
    const u8 *p=data;
    while(len) {long n=sys_write(fd,p,len);if(n<=0 || (u32)n>len)return 0;p+=n;len-=(u32)n;}
    return 1;
}
static int live_read_at(int fd,void *data,u32 len,u32 off) {
    return sys_pread(fd,data,len,off)==(long)len;
}
static int live_header_ok(const struct live_header *h) {
    return h->magic==0x32415256u && h->version==2 && h->record_size==sizeof(struct live_record) && h->max_samples==LIVE_SAMPLES && h->interval_ns==LIVE_INTERVAL_NS && h->ctx==LIVE_CTX && h->resource==LIVE_RES && h->copy==LIVE_COPY && h->profile==LIVE_PROFILE && h->sync==LIVE_SYNC && h->outsync==LIVE_OUTSYNC && h->reserved==LIVE_INTERVAL_MS;
}
#if LIVE_MODE == 1
static int array_reservation(void) {
    static const char token[] = "memrsv=0xA6EB000@0x09915000";
    int fd=sys_open("/proc/cmdline",O_RDONLY,0);
    if(fd<0)return 0;
    long n=sys_read(fd,fbuf,FILE_CAP);sys_close(fd);
    for(long i=0;i+(long)sizeof(token)-1<=n;i++) {
        long e=i+sizeof(token)-1;
        if((i==0||fbuf[i-1]==' ') && (e==n||fbuf[e]==' '||fbuf[e]=='\n'||fbuf[e]==0) && same(fbuf+i,(const u8*)token,sizeof(token)-1))return 1;
    }
    return 0;
}
static int array_layout(const u8 *c) {
    return le32(c+0x8c)==ARRAY_END && le32(c+0x94)==ARRAY_VA && le32(c+0x98)==ARRAY_N && ARRAY_END-ARRAY_VA==ARRAY_N*ARRAY_STRIDE && ARRAY_PHYS>=0x09915000u && ARRAY_END-PHYS_DELTA<=0x14000000u;
}
/* Child uses only raw syscalls after fork. Close inherited service handles, not just stdout. */
static int live_close_inherited(int output) {
    int dir=sys_open("/proc/self/fd",O_RDONLY|O_DIRECTORY,0);
    if(dir<0)return 0;
    union { u64 align; u8 bytes[4096]; } b;
    long n;
    while((n=sc3(NR_getdents64,dir,b.bytes,sizeof b.bytes))>0) {
        for(long off=0;off<n;) {
            if(n-off<20){sys_close(dir);return 0;}
            struct dirent64 *d=(struct dirent64 *)(b.bytes+off);
            u32 size=d->reclen;
            if(size<20 || size>(u32)(n-off)){sys_close(dir);return 0;}
            int fd=0,valid=0;u32 i;
            for(i=0;i<size-19 && d->name[i];i++) {
                if(d->name[i]<'0'||d->name[i]>'9'||fd>1000000){valid=0;break;}
                fd=fd*10+d->name[i]-'0';valid=1;
            }
            if(i==size-19){sys_close(dir);return 0;}
            if(valid && fd!=dir && fd!=output && fd!=mem_fd)sys_close(fd);
            off+=size;
        }
    }
    sys_close(dir);return n==0;
}
static int live_clock(struct live_time *t){return sc3(LIVE_NR_clock_gettime,1,t,0)==0;}
static void __attribute__((noreturn)) live_child(int fd) {
    u32 count=0,reason=0;
    if(!live_close_inherited(fd))reason=1;
    if(!reason && sc3(LIVE_NR_setsid,0,0,0)<0)reason=2;
    if(!reason && sc3(LIVE_NR_setpriority,0,0,10)<0)reason=3;
    struct live_time start,now,delay={8,0};
    if(!reason&&!live_clock(&start))reason=4;
    if(!reason) for(u32 i=0;i<LIVE_SAMPLES;i++) {
        static struct live_record r;memset(&r,0,sizeof r);
        if(!live_clock(&now)){reason=4;break;}
        if(now.sec-start.sec>=45u){break;}
        r.seq=i;r.sec=now.sec;r.nsec=now.nsec;
        if(mem_rd(LIVE_SYNC-PHYS_DELTA,(u8*)&r.sync,4))r.status|=1u;
        if(mem_rd(LIVE_OUTSYNC-PHYS_DELTA,(u8*)&r.outsync,4))r.status|=2u;
        if(mem_rd(LIVE_CTX-PHYS_DELTA,r.ctx,sizeof r.ctx))r.status|=4u;
        if(mem_rd(LIVE_RES-PHYS_DELTA,r.resource,sizeof r.resource))r.status|=8u;
        if(mem_rd(LIVE_COPY-PHYS_DELTA,r.copy,sizeof r.copy))r.status|=16u;
        if(mem_rd(LIVE_PROFILE-PHYS_DELTA,r.profile,sizeof r.profile))r.status|=32u;
        if(mem_rd(LIVE_SYNC-PHYS_DELTA,(u8*)&r.sync_after,4))r.status|=64u;
        if(mem_rd(LIVE_OUTSYNC-PHYS_DELTA,(u8*)&r.outsync_after,4))r.status|=128u;
        if(mem_rd(0x641347a0u-PHYS_DELTA,r.prefix,sizeof r.prefix))r.status|=256u;
        if(mem_rd(0x64193be4u-PHYS_DELTA,r.around_a,sizeof r.around_a))r.status|=512u;
        if(mem_rd(0x641dd280u-PHYS_DELTA,r.around_b,sizeof r.around_b))r.status|=1024u;
        if((r.status&4u) && array_layout(r.ctx)) {
            u32 ok=1;
            for(u32 j=0;j<ARRAY_N;j++) {
                if(!mem_rd(ARRAY_PHYS+j*ARRAY_STRIDE,r.records[j],ARRAY_STRIDE)){ok=0;break;}
            }
            if(ok)r.status|=2048u;
            u8 check[16],frame[2];
            if(mem_rd(0x64134f10u-PHYS_DELTA,check,sizeof check) && same(check,r.ctx+0x8c,sizeof check) && mem_rd(0x64134fa6u-PHYS_DELTA,frame,2)) {
                r.frame_after=(u32)frame[0]|(u32)frame[1]<<8;r.status|=4096u;
            }
        }
        if(!live_write_all(fd,&r,sizeof r)){reason=5;break;}count++;
        if(r.status!=8191u){reason=6;break;}
        if(sc3(LIVE_NR_nanosleep,&delay,0,0)<0){reason=7;break;}
    }
    struct live_footer f={0x32455256u,count,reason,0};
    (void)live_write_all(fd,&f,sizeof f);sys_close(fd);sys_close(mem_fd);
    sc3(LIVE_NR_exit,reason?1:0,0,0);for(;;){}
}
static void live_arm(int dir) {
    /* Fixed, previously observed addresses: verify context points into AVC table,
       dimensions agree with that table; refuse if known layout moved. */
    u8 c[304],rec[100],a[60],b[60];
    if(!probe_reservation()||!array_reservation()||!mem_rd(LIVE_CTX-PHYS_DELTA,c,sizeof c)) {ps("LIVE REFUSED: reservation/context\n");return;}
    if(!array_layout(c)){ps("LIVE REFUSED: array layout moved\n");return;}
    u32 ptr=le32(c+0xfc);
    if(ptr<AVC_LO || ptr>=AVC_END || (ptr-AVC_LO)%100u || !mem_rd(ptr-PHYS_DELTA,rec,sizeof rec) || le32(c+0x14)!=le32(rec) || !same(c+8,rec+4,4)) {ps("LIVE REFUSED: context layout\n");return;}
    if(ptr!=0x63e34568u || !same(c+8,(const u8[]){0x80,0x07,0x38,0x04},4) || (!same(rec+0x25,(const u8[]){0x64,0x29,1,0,5,7},6) && !same(rec+0x25,(const u8[]){0x7a,0x2a,2,1,4,4},6))) {ps("LIVE REFUSED: expected Full HD profile 13 in stock or 10-bit state\n");return;}
    if(!mem_rd(LIVE_RES-PHYS_DELTA,a,sizeof a)||!mem_rd(LIVE_COPY-PHYS_DELTA,b,sizeof b)||!same(a,b,sizeof a)||!same(a+0x18,c+8,4)){ps("LIVE REFUSED: resource copies differ\n");return;}
    int fd=live_openat(dir,LIVE_NAME,O_WRONLY|O_CREAT|O_EXCL);
    if(fd<0){ps("LIVE REFUSED: output exists or cannot create\n");return;}
    struct live_header h={0x32415256u,2,sizeof(struct live_record),LIVE_SAMPLES,LIVE_INTERVAL_NS,LIVE_CTX,LIVE_RES,LIVE_COPY,LIVE_PROFILE,LIVE_SYNC,LIVE_OUTSYNC,LIVE_INTERVAL_MS};
    if(!live_write_all(fd,&h,sizeof h)){sys_close(fd);sc3(LIVE_NR_unlinkat,dir,LIVE_NAME,0);ps("LIVE REFUSED: header write\n");return;}
    long pid=sc3(LIVE_NR_fork,0,0,0);
    if(pid==0)live_child(fd);
    sys_close(fd);
    if(pid<0){sc3(LIVE_NR_unlinkat,dir,LIVE_NAME,0);ps("LIVE REFUSED: fork failed ");px((u32)pid);nl();return;}
    ps("LIVE ARMED child pid ");pdec((u32)pid);ps("; max 45 seconds; status not yet known\n");
}
#else
/* Validate whole record sequence and footer. No delete during collection. */
static void live_collect_or_clear(int dir) {
    int fd=live_openat(dir,LIVE_NAME,O_RDONLY);
    if(fd<0){ps("LIVE NOT FOUND (tmpfs may have been reset)\n");return;}
    struct live_header h;
    if(!live_read_at(fd,&h,sizeof h,0)||!live_header_ok(&h)){ps("LIVE REFUSED: bad header\n");sys_close(fd);return;}
    u32 count=0,off=sizeof h;static struct live_record r;struct live_footer f;
    int complete=0;
    for(;count<=LIVE_SAMPLES;) {
        if(live_read_at(fd,&f,sizeof f,off) && f.magic==0x32455256u && f.count==count && f.reason<=7u && f.reserved==0){u8 extra; if(sys_pread(fd,&extra,1,off+sizeof f)==0)complete=1;break;}
        if(count==LIVE_SAMPLES || !live_read_at(fd,&r,sizeof r,off) || r.seq!=count || r.nsec>=1000000000u || r.status>8191u)break;
        off+=sizeof r;count++;
    }
    ps(complete?"LIVE COMPLETE samples ":"LIVE PARTIAL samples ");pdec(count);if(complete){ps(" reason ");pdec(f.reason);}nl();
#if LIVE_MODE == 2
    /* Partial traces are useful but not a completed capture. Bounded read of only validated records. */
    ps("== live_binary\n");pbytes((const u8*)&h,sizeof h);nl();
    for(u32 i=0;i<count;i++){if(!live_read_at(fd,&r,sizeof r,sizeof h+i*sizeof r)){ps("!! live read failed\n");break;}pbytes((const u8*)&r,sizeof r);nl();}
    if(complete){pbytes((const u8*)&f,sizeof f);nl();}
    ps("== end\n");
#else
    if(complete){long rc=sc3(LIVE_NR_unlinkat,dir,LIVE_NAME,0);ps(rc==0?"LIVE CLEARED\n":"LIVE CLEAR FAILED\n");}
    else ps("LIVE CLEAR REFUSED: worker may still be running\n");
#endif
    sys_close(fd);
}
#endif
static void input_origin(void) {
    int dir=live_dir();if(dir<0){ps("LIVE REFUSED: /tmp_network is not verified tmpfs\n");return;}
#if LIVE_MODE == 1
    live_arm(dir);
#else
    live_collect_or_clear(dir);
#endif
    sys_close(dir);
}
