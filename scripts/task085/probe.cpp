#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <bcrypt.h>
#include <tlhelp32.h>
#include <string>
#include <cstdio>
static_assert(sizeof(void*) == 8, "x64 required");
#ifndef _M_X64
#error Require AMD64
#endif
int main() {
    BCRYPT_ALG_HANDLE alg = nullptr;
    if (BCryptOpenAlgorithmProvider(&alg, BCRYPT_SHA256_ALGORITHM, nullptr, 0)) return 1;
    if (BCryptCloseAlgorithmProvider(alg,0)) return 2;
    std::string ok("Task085 x64 Win32 + static CRT + BCrypt OK");
    puts(ok.c_str());
    return 0;
}
