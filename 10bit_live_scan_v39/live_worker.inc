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
#define LIVE_NAME "10bit_live_scan_v38.bin"
#define LIVE_SAMPLES 200u
#define LIVE_INTERVAL_NS 20000000u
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
    u8 yc[5][60], yc_code[8], input_code[32], imola[6], pad2[2];
    u32 hashes[162];
};
struct live_footer { u32 magic, count, reason, reserved; };
static const u32 live_candidates[162][2]={
    {0x20200000u,0x00030000u},
    {0x2029f700u,0x00040000u},
    {0x202e0000u,0x02000000u},
    {0x222e0000u,0x007a0000u},
    {0x22a80000u,0x00096000u},
    {0x22b16000u,0x00096000u},
    {0x22bb1000u,0x00080000u},
    {0x22c31000u,0x00080000u},
    {0x22cb1000u,0x00080000u},
    {0x22d31000u,0x00080000u},
    {0x22db1000u,0x00400000u},
    {0x231b1000u,0x00400000u},
    {0x235b1000u,0x0084f000u},
    {0x10000000u,0x00880000u},
    {0x10880000u,0x0006ddd0u},
    {0x108ede00u,0x00064000u},
    {0x109b0800u,0x00089800u},
    {0x10a48280u,0x000c8000u},
    {0x10b14540u,0x00010000u},
    {0x10b24540u,0x00010000u},
    {0x10b34580u,0x00c00000u},
    {0x11748000u,0x00020000u},
    {0x11768000u,0x00200000u},
    {0x11968000u,0x00200000u},
    {0x11b68000u,0x00200000u},
    {0x11d68000u,0x00020000u},
    {0x11d88000u,0x00020000u},
    {0x11da8000u,0x00020000u},
    {0x11dc8000u,0x00020000u},
    {0x11e05000u,0x00015800u},
    {0x11e20c00u,0x00015800u},
    {0x11e36400u,0x00015800u},
    {0x11e71c00u,0x000a0800u},
    {0x11f12400u,0x000a0800u},
    {0x11fc1a00u,0x00080000u},
    {0x12041a00u,0x00160000u},
    {0x121a1a00u,0x000ae2e0u},
    {0x1224fd00u,0x000ae2e0u},
    {0x122fe000u,0x00270000u},
    {0x1256e000u,0x00270000u},
    {0x127de000u,0x00270000u},
    {0x12a4e000u,0x003a8000u},
    {0x12df6000u,0x003a8000u},
    {0x1319e000u,0x003a8000u},
    {0x13546000u,0x003a8000u},
    {0x138ee000u,0x003a8000u},
    {0x13cd7000u,0x00329000u},
    {0x222e0000u,0x00400000u},
    {0x226e0000u,0x001a0000u},
    {0x22880000u,0x00200000u},
    {0x14000000u,0x00e90000u},
    {0x14e90000u,0x0012c000u},
    {0x14fbc000u,0x0012c000u},
    {0x150e8000u,0x0012c000u},
    {0x15214000u,0x0012c000u},
    {0x15340000u,0x0012c000u},
    {0x1546c000u,0x0012c000u},
    {0x15598000u,0x0012c000u},
    {0x156c4000u,0x0012c000u},
    {0x157f0000u,0x0012c000u},
    {0x1591c000u,0x0012c000u},
    {0x15a48000u,0x0012c000u},
    {0x15b74000u,0x0012c000u},
    {0x15ca0000u,0x0012c000u},
    {0x15dcc000u,0x0012c000u},
    {0x15f05000u,0x00010000u},
    {0x15f15000u,0x00200000u},
    {0x16118f00u,0x0012c000u},
    {0x16244f00u,0x00096000u},
    {0x162daf00u,0x00096000u},
    {0x16370f00u,0x00096000u},
    {0x16406f00u,0x000c6000u},
    {0x16500000u,0x00096000u},
    {0x16600000u,0x00096000u},
    {0x16700000u,0x00096000u},
    {0x16796000u,0x00025800u},
    {0x167c5200u,0x000cb700u},
    {0x16890a00u,0x000cb700u},
    {0x1695c200u,0x000cb700u},
    {0x16a27a00u,0x000cb700u},
    {0x16af3200u,0x000cb700u},
    {0x16bbea00u,0x000cb700u},
    {0x16c8c480u,0x00080000u},
    {0x16d0c480u,0x00080000u},
    {0x16d8c480u,0x00080000u},
    {0x16e0e000u,0x00151000u},
    {0x16f60000u,0x00151000u},
    {0x170b2000u,0x00151000u},
    {0x17204000u,0x00151000u},
    {0x17356000u,0x00151000u},
    {0x174a8000u,0x00151000u},
    {0x175fa000u,0x00151000u},
    {0x17800000u,0x00096000u},
    {0x17896000u,0x0024d000u},
    {0x17ae3000u,0x00025800u},
    {0x17b08800u,0x00025800u},
    {0x17b80000u,0x00080000u},
    {0x17c00000u,0x0002f000u},
    {0x17c2f000u,0x0002f000u},
    {0x17c5e000u,0x0002f000u},
    {0x17c8d000u,0x0002f000u},
    {0x17ccb000u,0x00080000u},
    {0x17d4b000u,0x0020bf80u},
    {0x17f56f80u,0x0020bf80u},
    {0x18162f00u,0x0020bf80u},
    {0x1836ee80u,0x0020bf80u},
    {0x1857ae00u,0x00096000u},
    {0x18610e00u,0x00096000u},
    {0x186a6e00u,0x00096000u},
    {0x1873ce00u,0x00096000u},
    {0x187d2e00u,0x0002f000u},
    {0x18801e00u,0x0002f000u},
    {0x18830e00u,0x0002f000u},
    {0x1885fe00u,0x0002f000u},
    {0x1888ee00u,0x0002f000u},
    {0x188bde00u,0x0002f000u},
    {0x188ece00u,0x0002f000u},
    {0x1891c000u,0x00140000u},
    {0x18a5c000u,0x00140000u},
    {0x18b9c000u,0x002cd400u},
    {0x18e69400u,0x002cd400u},
    {0x19136800u,0x003f4800u},
    {0x1952b000u,0x003f4800u},
    {0x1991f800u,0x00018000u},
    {0x19937800u,0x006c8800u},
    {0x23f00000u,0x000a0000u},
    {0x23fa0000u,0x00040000u},
    {0x23feb000u,0x00010000u},
    {0x3c000000u,0x00400000u},
    {0x3c400000u,0x00400000u},
    {0x3c800000u,0x00400000u},
    {0x3cc00000u,0x00400000u},
    {0x3d000000u,0x00400000u},
    {0x3d400000u,0x00400000u},
    {0x3d800000u,0x00400000u},
    {0x3dc00000u,0x00400000u},
    {0x3c800000u,0x003fc000u},
    {0x3e000000u,0x00753000u},
    {0x3e785000u,0x00015400u},
    {0x3e79a400u,0x000a0000u},
    {0x3e842400u,0x0010e000u},
    {0x3e950400u,0x00024000u},
    {0x3e980a00u,0x000fa000u},
    {0x3ea7b000u,0x00040000u},
    {0x3eabb000u,0x00040000u},
    {0x3eafc200u,0x0007d000u},
    {0x3eb79200u,0x0007d000u},
    {0x3ebf6200u,0x0007d000u},
    {0x3ec73200u,0x0138ce00u},
    {0x3e000000u,0x001c0000u},
    {0x3e1c0000u,0x001c0000u},
    {0x3e380000u,0x000a0000u},
    {0x3e420000u,0x000a0000u},
    {0x3e4c0000u,0x00050000u},
    {0x3e510000u,0x00050000u},
    {0x3e566000u,0x00100000u},
    {0x3e666000u,0x00080000u},
    {0x3e6e6000u,0x0006d000u},
    {0x3c000000u,0x003fc000u},
    {0x1a000000u,0x03200000u},
    {0x1d200000u,0x00500000u},
    {0x1d700000u,0x02900000u},
};
_Static_assert(sizeof(struct live_record)==1460, "record layout");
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
    return h->magic==0x31564333u && h->version==38 && h->record_size==sizeof(struct live_record) && h->max_samples==LIVE_SAMPLES && h->interval_ns==LIVE_INTERVAL_NS && h->ctx==LIVE_CTX && h->resource==LIVE_RES && h->copy==LIVE_COPY && h->profile==LIVE_PROFILE && h->sync==LIVE_SYNC && h->outsync==LIVE_OUTSYNC;
}
#if LIVE_MODE == 1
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
    struct live_time start,now,delay={0,LIVE_INTERVAL_NS};
    if(!reason&&!live_clock(&start))reason=4;
    if(!reason) for(u32 i=0;i<LIVE_SAMPLES;i++) {
        struct live_record r;memset(&r,0,sizeof r);
        if(!live_clock(&now)){reason=4;break;}
        if(now.sec-start.sec>=12u){break;}
        r.seq=i;r.sec=now.sec;r.nsec=now.nsec;
        if(mem_rd(LIVE_SYNC-PHYS_DELTA,(u8*)&r.sync,4))r.status|=1u;
        if(mem_rd(LIVE_OUTSYNC-PHYS_DELTA,(u8*)&r.outsync,4))r.status|=2u;
        if(mem_rd(LIVE_CTX-PHYS_DELTA,r.ctx,sizeof r.ctx))r.status|=4u;
        if(mem_rd(LIVE_RES-PHYS_DELTA,r.resource,sizeof r.resource))r.status|=8u;
        if(mem_rd(LIVE_COPY-PHYS_DELTA,r.copy,sizeof r.copy))r.status|=16u;
        if(mem_rd(LIVE_PROFILE-PHYS_DELTA,r.profile,sizeof r.profile))r.status|=32u;
        if(mem_rd(LIVE_SYNC-PHYS_DELTA,(u8*)&r.sync_after,4))r.status|=64u;
        if(mem_rd(LIVE_OUTSYNC-PHYS_DELTA,(u8*)&r.outsync_after,4))r.status|=128u;
        static const u32 extra[5]={0x641a1de8u,0x641deed4u,0x641def30u,0x641e5998u,0x64356e58u};
        for(u32 j=0;j<5;j++)if(mem_rd(extra[j]-PHYS_DELTA,r.yc[j],60))r.status|=256u<<j;
        if(mem_rd(0x63922d80u-PHYS_DELTA,r.yc_code,8))r.status|=8192u;
        if(mem_rd(0x63689904u-PHYS_DELTA,r.input_code,32))r.status|=16384u;
        if(mem_rd(0x63e38bfcu-PHYS_DELTA,r.imola,6))r.status|=32768u;
        int pixels_ok=1;u8 pixel_probe[256];
        for(u32 j=0;j<162u;j++){
            u32 at=live_candidates[j][0]+((live_candidates[j][1]/2u)&~255u);
            if(!mem_rd(at,pixel_probe,sizeof pixel_probe)){pixels_ok=0;break;}
            u32 h=2166136261u;for(u32 q=0;q<sizeof pixel_probe;q++){h^=pixel_probe[q];h*=16777619u;}r.hashes[j]=h;
        }
        if(!pixels_ok){reason=8;break;}
        if(!live_write_all(fd,&r,sizeof r)){reason=5;break;}count++;
        if(r.status!=65535u){reason=6;break;}
        if(sc3(LIVE_NR_nanosleep,&delay,0,0)<0){reason=7;break;}
    }
    struct live_footer f={0x31444e45u,count,reason,0};
    (void)live_write_all(fd,&f,sizeof f);sys_close(fd);sys_close(mem_fd);
    sc3(LIVE_NR_exit,reason?1:0,0,0);for(;;){}
}
static void live_arm(int dir) {
    /* Fixed, previously observed addresses: verify context points into AVC table,
       dimensions agree with that table; refuse if known layout moved. */
    u8 c[304],rec[100],a[60],b[60];
    if(!probe_reservation()||!mem_rd(LIVE_CTX-PHYS_DELTA,c,sizeof c)) {ps("LIVE REFUSED: reservation/context\n");return;}
    u32 ptr=le32(c+0xfc);
    if(ptr<AVC_LO || ptr>=AVC_END || (ptr-AVC_LO)%100u || !mem_rd(ptr-PHYS_DELTA,rec,sizeof rec) || le32(c+0x14)!=le32(rec) || !same(c+8,rec+4,4)) {ps("LIVE REFUSED: context layout\n");return;}
    if(ptr!=0x63e34568u || !same(c+8,(const u8[]){0x80,0x07,0x38,0x04},4) || (!same(rec+0x25,(const u8[]){0x64,0x29,1,0,5,7},6) && !same(rec+0x25,(const u8[]){0x7a,0x2a,2,1,4,4},6))) {ps("LIVE REFUSED: expected Full HD profile 13 in stock or 10-bit state\n");return;}
    if(!mem_rd(LIVE_RES-PHYS_DELTA,a,sizeof a)||!mem_rd(LIVE_COPY-PHYS_DELTA,b,sizeof b)||!same(a,b,sizeof a)||!same(a+0x18,c+8,4)){ps("LIVE REFUSED: resource copies differ\n");return;}
    int fd=live_openat(dir,LIVE_NAME,O_WRONLY|O_CREAT|O_EXCL);
    if(fd<0){ps("LIVE REFUSED: output exists or cannot create\n");return;}
    struct live_header h={0x31564333u,38,sizeof(struct live_record),LIVE_SAMPLES,LIVE_INTERVAL_NS,LIVE_CTX,LIVE_RES,LIVE_COPY,LIVE_PROFILE,LIVE_SYNC,LIVE_OUTSYNC,0};
    if(!live_write_all(fd,&h,sizeof h)){sys_close(fd);sc3(LIVE_NR_unlinkat,dir,LIVE_NAME,0);ps("LIVE REFUSED: header write\n");return;}
    long pid=sc3(LIVE_NR_fork,0,0,0);
    if(pid==0)live_child(fd);
    sys_close(fd);
    if(pid<0){sc3(LIVE_NR_unlinkat,dir,LIVE_NAME,0);ps("LIVE REFUSED: fork failed ");px((u32)pid);nl();return;}
    ps("LIVE ARMED child pid ");pdec((u32)pid);ps("; max 120 seconds; status not yet known\n");
}
#else
/* Validate whole record sequence and footer. No delete during collection. */
static void live_collect_or_clear(int dir) {
    int fd=live_openat(dir,LIVE_NAME,O_RDONLY);
    if(fd<0){ps("LIVE NOT FOUND (tmpfs may have been reset)\n");return;}
    struct live_header h;
    if(!live_read_at(fd,&h,sizeof h,0)||!live_header_ok(&h)){ps("LIVE REFUSED: bad header\n");sys_close(fd);return;}
    u32 count=0,off=sizeof h;struct live_record r;struct live_footer f;
    int complete=0;
    for(;count<=LIVE_SAMPLES;) {
        if(live_read_at(fd,&f,sizeof f,off) && f.magic==0x31444e45u && f.count==count && f.reason<=8u && f.reserved==0){u8 extra; if(sys_pread(fd,&extra,1,off+sizeof f)==0)complete=1;break;}
        if(count==LIVE_SAMPLES || !live_read_at(fd,&r,sizeof r,off) || r.seq!=count || r.nsec>=1000000000u || r.status>65535u)break;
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
