// UDP echo server on port 9000: replies with the same payload to the sender.
#include <arpa/inet.h>
#include <sys/socket.h>
#include <stdio.h>
int main(void) { int s = socket(AF_INET, SOCK_DGRAM, 0); struct sockaddr_in a = {.sin_family = AF_INET, .sin_port = htons(9000)};
  if (bind(s, (struct sockaddr *)&a, sizeof a)) { perror("bind"); return 1; } printf("READY\n"); fflush(stdout);
  char b[2048]; struct sockaddr_in p; socklen_t l;
  for (;;) { l = sizeof p; int n = recvfrom(s, b, sizeof b, 0, (struct sockaddr *)&p, &l); if (n > 0) sendto(s, b, n, 0, (struct sockaddr *)&p, l); } }
