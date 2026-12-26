#define _GNU_SOURCE
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sys/wait.h>
// Only inspect the program's own private anonymous mapping.
static void report(const char *stage, unsigned char *p, size_t n) {
 FILE *f=fopen("/proc/self/smaps","r"); if(!f){perror("smaps");exit(2);}
 char line[512]; unsigned long start,end; int active=0,found=0;
 long size=-1,rss=-1,pss=-1,sc=-1,sd=-1,pc=-1,pd=-1,ks=-1,ms=-1,huge=-1;
 while(fgets(line,sizeof line,f)) {
  if(sscanf(line,"%lx-%lx",&start,&end)==2) {
   if(active)break;
   active=(start==(uintptr_t)p && end==(uintptr_t)p+n);if(active)found=1;
  } else if(active) {
   sscanf(line,"Size: %ld kB",&size);
   sscanf(line,"Rss: %ld kB",&rss);sscanf(line,"Pss: %ld kB",&pss);
   sscanf(line,"Shared_Clean: %ld kB",&sc);sscanf(line,"Shared_Dirty: %ld kB",&sd);
   sscanf(line,"Private_Clean: %ld kB",&pc);sscanf(line,"Private_Dirty: %ld kB",&pd);
   sscanf(line,"KernelPageSize: %ld kB",&ks);sscanf(line,"MMUPageSize: %ld kB",&ms);
   sscanf(line,"AnonHugePages: %ld kB",&huge);
  }
 }
 fclose(f);assert(found&&size>=0&&rss>=0&&pss>=0&&sc>=0&&sd>=0&&pc>=0&&pd>=0&&ks>=0&&ms>=0&&huge>=0);
 printf("%s,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%u,%u\n",stage,size,rss,pss,sc,sd,pc,pd,ks,ms,huge,(unsigned)p[0],(unsigned)p[n/2]);
}
static void get(int fd){char c;assert(read(fd,&c,1)==1);}
static void put(int fd){char c='!';assert(write(fd,&c,1)==1);}
int main(void){
 setvbuf(stdout,NULL,_IONBF,0);
 size_t n=16*1024*1024,pg=sysconf(_SC_PAGESIZE);assert(pg==4096);
 // Guard pages isolate the mapping so the smaps entry is exact.
 unsigned char *base=mmap(NULL,n+2*pg,PROT_NONE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);
 assert(base!=MAP_FAILED);unsigned char *p=base+pg;
 assert(mprotect(p,n,PROT_READ|PROT_WRITE)==0);
 assert(madvise(p,n,MADV_NOHUGEPAGE)==0);
 for(size_t i=0;i<n;i+=pg)p[i]=42;
 puts("stage,size_kib,rss_kib,pss_kib,shared_clean_kib,shared_dirty_kib,private_clean_kib,private_dirty_kib,kernel_page_kib,mmu_page_kib,anon_huge_kib,first_byte,mid_byte");
 report("parent_before_fork",p,n);
 int pc[2],cp[2];assert(pipe(pc)==0&&pipe(cp)==0);
 pid_t pid=fork();assert(pid>=0);
 if(pid==0){
  close(pc[1]);close(cp[0]);get(pc[0]);report("child_before_write",p,n);put(cp[1]);get(pc[0]);
  for(size_t i=0;i<n/2;i+=pg)p[i]=77;
  report("child_after_write",p,n);assert(p[0]==77&&p[n/2]==42);put(cp[1]);get(pc[0]);
  close(pc[0]);close(cp[1]);_exit(0);
 }
 close(pc[0]);close(cp[1]);report("parent_after_fork",p,n);put(pc[1]);get(cp[0]);put(pc[1]);get(cp[0]);
 report("parent_after_child_write",p,n);assert(p[0]==42&&p[n/2]==42);put(pc[1]);close(pc[1]);close(cp[0]);
 int status;assert(waitpid(pid,&status,0)==pid&&WIFEXITED(status)&&WEXITSTATUS(status)==0);
 report("parent_after_child_exit",p,n);assert(munmap(base,n+2*pg)==0);return 0;
}
