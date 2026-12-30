#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#define N 4096
static uint64_t ms(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return (uint64_t)t.tv_sec*1000000000+t.tv_nsec;}
__attribute__((noinline)) static uint64_t row(const volatile uint32_t *p){uint64_t s=0;for(int r=0;r<N;r++)for(int c=0;c<N;c++)s+=p[(size_t)r*N+c];return s;}
__attribute__((noinline)) static uint64_t col(const volatile uint32_t *p){uint64_t s=0;for(int c=0;c<N;c++)for(int r=0;r<N;r++)s+=p[(size_t)r*N+c];return s;}
int main(void){uint32_t *p=aligned_alloc(64,(size_t)N*N*4);if(!p)return 1;for(size_t i=0;i<(size_t)N*N;i++)p[i]=i%127;printf("round,order,ns,checksum\n");for(int i=0;i<7;i++){for(int j=0;j<2;j++){int k=(i+j)%2;uint64_t t=ms();uint64_t s=k?col(p):row(p);printf("%d,%s,%llu,%llu\n",i,k?"col":"row",(unsigned long long)(ms()-t),(unsigned long long)s);}}free(p);}
