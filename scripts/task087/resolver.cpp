// Same pure resolver as both entries. Synthetic strings only, no drive access.
#define _WIN32_WINNT 0x0602
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <string>
#include <cstdio>
using W=std::wstring;
using S=std::string;
[[noreturn]] void fail(int c,const W&) {throw c;}
void need(bool ok,int c,const W& w){if (!ok) fail(c,w);}
#include "../task085/io.hpp"
#include "layout.hpp"
int main() {
    for (W prefix:{L"X:\\",L"M:\\Games\\本地 库\\",L"R:\\Games\\本地 库\\"}) {
        Layout i(prefix+L"OAG-Portable\\Install.exe",true);
        Layout u(prefix+L"OAG-Portable\\Uninstall.exe",false);
        if (i.data!=prefix+L"steamapps\\common\\Our Adventurer Guild\\Our Adventuring Guild_Data" ||
            i.active!=prefix+L"OAG-Portable\\State\\Active.bin" || u.data!=i.data || u.active!=i.active ||
            i.acf!=prefix+L"steamapps\\appmanifest_2026000.acf") return 1;
    }
    for (W invalid:{L"M:\\NotOAG-Portable\\Install.exe",L"X:\\..\\OAG-Portable\\Install.exe",
                    L"X:\\wrong\\Install.exe",L"OAG-Portable\\Install.exe"}) {
        try { Layout reject(invalid,true); return 2; } catch(int code) { if(code!=12) return 3; }
    }
    puts("PASS: same resolver, synthetic X root + M and R prefix, 4 invalid paths refused");
}
