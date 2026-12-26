#define _GNU_SOURCE
#include <assert.h>
#include <stdio.h>
#include <unistd.h>
#include <sys/mman.h>
#include <sys/wait.h>
static void check(int flags,const char*name,unsigned expected) {
 unsigned char *p=mmap(NULL,4096,PROT_READ|PROT_WRITE,flags|MAP_ANONYMOUS,-1,0);
 assert(p!=MAP_FAILED);p[0]=42;
 pid_t pid=fork();assert(pid>=0);
 if(pid==0){p[0]=77;printf("%s,child_after_write,%u\n",name,(unsigned)p[0]);_exit(0);}
 int status;assert(waitpid(pid,&status,0)==pid&&WIFEXITED(status)&&WEXITSTATUS(status)==0);
 printf("%s,parent_after_child_exit,%u\n",name,(unsigned)p[0]);
 assert(p[0]==expected);assert(munmap(p,4096)==0);
}
int main(void){setvbuf(stdout,NULL,_IONBF,0);puts("mapping,stage,first_byte");check(MAP_PRIVATE,"MAP_PRIVATE",42);check(MAP_SHARED,"MAP_SHARED",77);}
