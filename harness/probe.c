// probe <dst_ip> <interval_us> <count> <log_file>: UDP probes to port 9000, payload = seq (be32) + send time (ns).
// Logs seq and CLOCK_MONOTONIC immediately before each sendto().
#include <arpa/inet.h>
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <sys/socket.h>
static uint64_t now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (uint64_t)t.tv_sec * 1000000000ull + t.tv_nsec; }
int main(int argc, char **argv) {
  int s = socket(AF_INET, SOCK_DGRAM, 0); struct sockaddr_in d = {.sin_family = AF_INET, .sin_port = htons(9000)};
  inet_pton(AF_INET, argv[1], &d.sin_addr); long iv = atol(argv[2]), n = atol(argv[3]);
  FILE *lf = fopen(argv[4], "w"); char buf[64]; memset(buf, 0, sizeof buf);
  struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t);
  printf("START %llu\n", (unsigned long long)now()); fflush(stdout);
  for (long i = 0; i < n; i++) {
    t.tv_nsec += iv * 1000; while (t.tv_nsec >= 1000000000) { t.tv_nsec -= 1000000000; t.tv_sec++; }
    clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &t, NULL);
    uint32_t seq = htonl((uint32_t)i); uint64_t ts = now(); memcpy(buf, &seq, 4); memcpy(buf + 4, &ts, 8);
    sendto(s, buf, 32, 0, (struct sockaddr *)&d, sizeof d); fprintf(lf, "%ld %llu\n", i, (unsigned long long)ts); }
  fclose(lf); return 0; }
