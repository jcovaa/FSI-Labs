#include <stdio.h>
#include <arpa/inet.h>
#include <openssl/sha.h>

int main(int argc, const char *argv[]) {
  int i;
  unsigned char buffer[SHA256_DIGEST_LENGTH];
  SHA256_CTX c;
  SHA256_Init(&c);
  for (i = 0; i < 64; i++) SHA256_Update(&c, "*", 1);

  // MAC of the original message M (padded)
  c.h[0] = htole32(0xf90b6210);
  c.h[1] = htole32(0x4c24e5b5);
  c.h[2] = htole32(0x565ce2aa);
  c.h[3] = htole32(0x28a805ac);
  c.h[4] = htole32(0x93ce605d);
  c.h[5] = htole32(0xefb15066);
  c.h[6] = htole32(0xec6438f4);
  c.h[7] = htole32(0x739a3da7);

  // Append additional message
  SHA256_Update(&c, "&download=secret.txt", 20);
  SHA256_Final(buffer, &c);

  for(i = 0; i < 32; i++) {
    printf("%02x", buffer[i]);
  }

  printf("\n");
  return 0;
}
