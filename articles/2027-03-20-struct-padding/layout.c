#include <stdio.h>
#include <stdint.h>
#include <stddef.h>
#include <limits.h>
#include <assert.h>
struct TIFC { uint8_t tag; uint64_t id; uint16_t flags; uint32_t count; };
struct TICF { uint8_t tag; uint64_t id; uint32_t count; uint16_t flags; };
struct TFIC { uint8_t tag; uint16_t flags; uint64_t id; uint32_t count; };
struct TFCI { uint8_t tag; uint16_t flags; uint32_t count; uint64_t id; };
struct TCIF { uint8_t tag; uint32_t count; uint64_t id; uint16_t flags; };
struct TCFI { uint8_t tag; uint32_t count; uint16_t flags; uint64_t id; };
struct ITFC { uint64_t id; uint8_t tag; uint16_t flags; uint32_t count; };
struct ITCF { uint64_t id; uint8_t tag; uint32_t count; uint16_t flags; };
struct IFTC { uint64_t id; uint16_t flags; uint8_t tag; uint32_t count; };
struct IFCT { uint64_t id; uint16_t flags; uint32_t count; uint8_t tag; };
struct ICTF { uint64_t id; uint32_t count; uint8_t tag; uint16_t flags; };
struct ICFT { uint64_t id; uint32_t count; uint16_t flags; uint8_t tag; };
struct FTIC { uint16_t flags; uint8_t tag; uint64_t id; uint32_t count; };
struct FTCI { uint16_t flags; uint8_t tag; uint32_t count; uint64_t id; };
struct FITC { uint16_t flags; uint64_t id; uint8_t tag; uint32_t count; };
struct FICT { uint16_t flags; uint64_t id; uint32_t count; uint8_t tag; };
struct FCTI { uint16_t flags; uint32_t count; uint8_t tag; uint64_t id; };
struct FCIT { uint16_t flags; uint32_t count; uint64_t id; uint8_t tag; };
struct CTIF { uint32_t count; uint8_t tag; uint64_t id; uint16_t flags; };
struct CTFI { uint32_t count; uint8_t tag; uint16_t flags; uint64_t id; };
struct CITF { uint32_t count; uint64_t id; uint8_t tag; uint16_t flags; };
struct CIFT { uint32_t count; uint64_t id; uint16_t flags; uint8_t tag; };
struct CFTI { uint32_t count; uint16_t flags; uint8_t tag; uint64_t id; };
struct CFIT { uint32_t count; uint16_t flags; uint64_t id; uint8_t tag; };
struct Inner { uint64_t id; uint8_t tag; };
struct Outer { uint8_t first; struct Inner inner; uint16_t last; };
struct Outer2 { struct Inner inner; uint16_t last; uint8_t first; };
struct __attribute__((packed)) Packed { uint8_t tag; uint64_t id; uint16_t flags; uint32_t count; };
static void write_be(uint8_t *p, uint64_t x, size_t n) { for(size_t i=0;i<n;i++) p[n-1-i]=(uint8_t)(x>>(8*i)); }
int main(void) {
printf("CHAR_BIT %d\n", CHAR_BIT);
printf("TYPE T %zu %zu\n", sizeof(uint8_t), _Alignof(uint8_t));
printf("TYPE I %zu %zu\n", sizeof(uint64_t), _Alignof(uint64_t));
printf("TYPE F %zu %zu\n", sizeof(uint16_t), _Alignof(uint16_t));
printf("TYPE C %zu %zu\n", sizeof(uint32_t), _Alignof(uint32_t));
printf("ARRAY_TYPE %zu %zu\n",sizeof(uint8_t[3]),_Alignof(uint8_t[3]));
printf("REC TIFC %zu %zu %zu %zu %zu %zu\n",sizeof(struct TIFC),_Alignof(struct TIFC),offsetof(struct TIFC,tag),offsetof(struct TIFC,id),offsetof(struct TIFC,flags),offsetof(struct TIFC,count));
printf("REC TICF %zu %zu %zu %zu %zu %zu\n",sizeof(struct TICF),_Alignof(struct TICF),offsetof(struct TICF,tag),offsetof(struct TICF,id),offsetof(struct TICF,flags),offsetof(struct TICF,count));
printf("REC TFIC %zu %zu %zu %zu %zu %zu\n",sizeof(struct TFIC),_Alignof(struct TFIC),offsetof(struct TFIC,tag),offsetof(struct TFIC,id),offsetof(struct TFIC,flags),offsetof(struct TFIC,count));
printf("REC TFCI %zu %zu %zu %zu %zu %zu\n",sizeof(struct TFCI),_Alignof(struct TFCI),offsetof(struct TFCI,tag),offsetof(struct TFCI,id),offsetof(struct TFCI,flags),offsetof(struct TFCI,count));
printf("REC TCIF %zu %zu %zu %zu %zu %zu\n",sizeof(struct TCIF),_Alignof(struct TCIF),offsetof(struct TCIF,tag),offsetof(struct TCIF,id),offsetof(struct TCIF,flags),offsetof(struct TCIF,count));
printf("REC TCFI %zu %zu %zu %zu %zu %zu\n",sizeof(struct TCFI),_Alignof(struct TCFI),offsetof(struct TCFI,tag),offsetof(struct TCFI,id),offsetof(struct TCFI,flags),offsetof(struct TCFI,count));
printf("REC ITFC %zu %zu %zu %zu %zu %zu\n",sizeof(struct ITFC),_Alignof(struct ITFC),offsetof(struct ITFC,tag),offsetof(struct ITFC,id),offsetof(struct ITFC,flags),offsetof(struct ITFC,count));
printf("REC ITCF %zu %zu %zu %zu %zu %zu\n",sizeof(struct ITCF),_Alignof(struct ITCF),offsetof(struct ITCF,tag),offsetof(struct ITCF,id),offsetof(struct ITCF,flags),offsetof(struct ITCF,count));
printf("REC IFTC %zu %zu %zu %zu %zu %zu\n",sizeof(struct IFTC),_Alignof(struct IFTC),offsetof(struct IFTC,tag),offsetof(struct IFTC,id),offsetof(struct IFTC,flags),offsetof(struct IFTC,count));
printf("REC IFCT %zu %zu %zu %zu %zu %zu\n",sizeof(struct IFCT),_Alignof(struct IFCT),offsetof(struct IFCT,tag),offsetof(struct IFCT,id),offsetof(struct IFCT,flags),offsetof(struct IFCT,count));
printf("REC ICTF %zu %zu %zu %zu %zu %zu\n",sizeof(struct ICTF),_Alignof(struct ICTF),offsetof(struct ICTF,tag),offsetof(struct ICTF,id),offsetof(struct ICTF,flags),offsetof(struct ICTF,count));
printf("REC ICFT %zu %zu %zu %zu %zu %zu\n",sizeof(struct ICFT),_Alignof(struct ICFT),offsetof(struct ICFT,tag),offsetof(struct ICFT,id),offsetof(struct ICFT,flags),offsetof(struct ICFT,count));
printf("REC FTIC %zu %zu %zu %zu %zu %zu\n",sizeof(struct FTIC),_Alignof(struct FTIC),offsetof(struct FTIC,tag),offsetof(struct FTIC,id),offsetof(struct FTIC,flags),offsetof(struct FTIC,count));
printf("REC FTCI %zu %zu %zu %zu %zu %zu\n",sizeof(struct FTCI),_Alignof(struct FTCI),offsetof(struct FTCI,tag),offsetof(struct FTCI,id),offsetof(struct FTCI,flags),offsetof(struct FTCI,count));
printf("REC FITC %zu %zu %zu %zu %zu %zu\n",sizeof(struct FITC),_Alignof(struct FITC),offsetof(struct FITC,tag),offsetof(struct FITC,id),offsetof(struct FITC,flags),offsetof(struct FITC,count));
printf("REC FICT %zu %zu %zu %zu %zu %zu\n",sizeof(struct FICT),_Alignof(struct FICT),offsetof(struct FICT,tag),offsetof(struct FICT,id),offsetof(struct FICT,flags),offsetof(struct FICT,count));
printf("REC FCTI %zu %zu %zu %zu %zu %zu\n",sizeof(struct FCTI),_Alignof(struct FCTI),offsetof(struct FCTI,tag),offsetof(struct FCTI,id),offsetof(struct FCTI,flags),offsetof(struct FCTI,count));
printf("REC FCIT %zu %zu %zu %zu %zu %zu\n",sizeof(struct FCIT),_Alignof(struct FCIT),offsetof(struct FCIT,tag),offsetof(struct FCIT,id),offsetof(struct FCIT,flags),offsetof(struct FCIT,count));
printf("REC CTIF %zu %zu %zu %zu %zu %zu\n",sizeof(struct CTIF),_Alignof(struct CTIF),offsetof(struct CTIF,tag),offsetof(struct CTIF,id),offsetof(struct CTIF,flags),offsetof(struct CTIF,count));
printf("REC CTFI %zu %zu %zu %zu %zu %zu\n",sizeof(struct CTFI),_Alignof(struct CTFI),offsetof(struct CTFI,tag),offsetof(struct CTFI,id),offsetof(struct CTFI,flags),offsetof(struct CTFI,count));
printf("REC CITF %zu %zu %zu %zu %zu %zu\n",sizeof(struct CITF),_Alignof(struct CITF),offsetof(struct CITF,tag),offsetof(struct CITF,id),offsetof(struct CITF,flags),offsetof(struct CITF,count));
printf("REC CIFT %zu %zu %zu %zu %zu %zu\n",sizeof(struct CIFT),_Alignof(struct CIFT),offsetof(struct CIFT,tag),offsetof(struct CIFT,id),offsetof(struct CIFT,flags),offsetof(struct CIFT,count));
printf("REC CFTI %zu %zu %zu %zu %zu %zu\n",sizeof(struct CFTI),_Alignof(struct CFTI),offsetof(struct CFTI,tag),offsetof(struct CFTI,id),offsetof(struct CFTI,flags),offsetof(struct CFTI,count));
printf("REC CFIT %zu %zu %zu %zu %zu %zu\n",sizeof(struct CFIT),_Alignof(struct CFIT),offsetof(struct CFIT,tag),offsetof(struct CFIT,id),offsetof(struct CFIT,flags),offsetof(struct CFIT,count));
struct TIFC a[8]; struct ICFT b[8];
printf("ARRAY %zu %zu %td %td\n",sizeof a,sizeof b,(&a[1]-&a[0])*(ptrdiff_t)sizeof(a[0]),(&b[1]-&b[0])*(ptrdiff_t)sizeof(b[0]));
printf("INNER %zu %zu %zu %zu\n",sizeof(struct Inner),_Alignof(struct Inner),offsetof(struct Inner,id),offsetof(struct Inner,tag));
printf("OUTER %zu %zu %zu %zu %zu\n",sizeof(struct Outer),_Alignof(struct Outer),offsetof(struct Outer,first),offsetof(struct Outer,inner),offsetof(struct Outer,last));
printf("OUTER2 %zu %zu %zu %zu %zu\n",sizeof(struct Outer2),_Alignof(struct Outer2),offsetof(struct Outer2,first),offsetof(struct Outer2,inner),offsetof(struct Outer2,last));
printf("PACK %zu %zu %zu %zu %zu %zu\n",sizeof(struct Packed),_Alignof(struct Packed),offsetof(struct Packed,tag),offsetof(struct Packed,id),offsetof(struct Packed,flags),offsetof(struct Packed,count));
struct TIFC aa={.tag=0x12,.id=UINT64_C(0x0102030405060708),.flags=0x9abc,.count=UINT32_C(0xdeadbeef)};
struct ICFT bb={.tag=aa.tag,.id=aa.id,.flags=aa.flags,.count=aa.count};
uint8_t s1[15],s2[15]; s1[0]=aa.tag; write_be(s1+1,aa.id,8);write_be(s1+9,aa.flags,2);write_be(s1+11,aa.count,4);
s2[0]=bb.tag; write_be(s2+1,bb.id,8);write_be(s2+9,bb.flags,2);write_be(s2+11,bb.count,4);
for(size_t j=0;j<15;j++) { assert(s1[j]==s2[j]); } printf("WIRE");for(size_t j=0;j<15;j++) { printf(" %02x",(unsigned)s1[j]); } puts("");return 0;}
