// TCP echo server on port 9000: handles ONE connection, echoes until closed, then exits. No fork.
#include <arpa/inet.h>
#include <sys/socket.h>
#include <stdio.h>
#include <unistd.h>
int main(void){ int s=socket(AF_INET,SOCK_STREAM,0); int one=1; setsockopt(s,SOL_SOCKET,SO_REUSEADDR,&one,sizeof one);
  struct sockaddr_in a={.sin_family=AF_INET,.sin_port=htons(9000)};
  if(bind(s,(void*)&a,sizeof a)||listen(s,1)){perror("bind");return 1;} printf("READY\n");fflush(stdout);
  int c=accept(s,0,0); char b[64]; int n; ssize_t w;
  while((n=read(c,b,sizeof b))>0){ w=write(c,b,n); (void)w; } return 0; }
