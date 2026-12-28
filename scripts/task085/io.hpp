#pragma once
// All public paths are canonical absolute DOS paths. Hold the parent chain
// without FILE_SHARE_DELETE until each operation has finished.
#include <bcrypt.h>
#include <set>
#include <string>
#include <utility>
#include <vector>

struct Handle {
    HANDLE h;
    explicit Handle(HANDLE v = INVALID_HANDLE_VALUE) : h(v) {}
    Handle(const Handle&) = delete;
    Handle& operator=(const Handle&) = delete;
    Handle(Handle&& x) noexcept : h(x.h) { x.h = INVALID_HANDLE_VALUE; }
    Handle& operator=(Handle&& x) noexcept { std::swap(h, x.h); return *this; }
    ~Handle() { if (h && h != INVALID_HANDLE_VALUE) CloseHandle(h); }
};

namespace io85 {
using Info = BY_HANDLE_FILE_INFORMATION;
constexpr DWORD shareAll = FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE;

[[noreturn]] inline void error(const W& p, DWORD code) {
    if (code == ERROR_FILE_EXISTS || code == ERROR_ALREADY_EXISTS ||
        code == ERROR_FILE_NOT_FOUND || code == ERROR_PATH_NOT_FOUND)
        fail(12, L"路径缺失或已有冲突，请保留现场并核对路径。\n" + p);
    fail(13, L"文件访问失败，请检查占用及权限。系统错误 " + std::to_wstring(code) + L"\n" + p);
}
inline void safe(bool ok, const W& p) {
    if (!ok) fail(12, L"路径、链接或文件标识异常，请停止操作并保留现场。\n" + p);
}
inline void checkPath(const W& p) {
    safe(p.size() >= 3 && p.size() < MAX_PATH && p[0] >= L'A' && p[0] <= L'Z' &&
         p[1] == L':' && p[2] == L'\\' && (p.size() == 3 || p.back() != L'\\'), p);
    for (size_t i = 3; i < p.size();) {
        size_t j = p.find(L'\\', i);
        W s = p.substr(i, j-i);
        safe(!s.empty() && s.back() != L'.' && s.back() != L' ' &&
             s.find_first_of(L"<>:\"/|?*") == W::npos, p);
        for (auto c : s) safe(c >= 32, p);
        W base = s.substr(0, s.find(L'.'));
        while (!base.empty() && base.back() == L' ') base.pop_back();
        for (auto& c : base) if (c >= L'a' && c <= L'z') c -= 32;
        safe(base != L"CON" && base != L"PRN" && base != L"AUX" && base != L"NUL" &&
             base != L"CONIN$" && base != L"CONOUT$" &&
             !(base.size() == 4 && (base.substr(0,3) == L"COM" || base.substr(0,3) == L"LPT") &&
               W(L"0123456789¹²³").find(base[3]) != W::npos), p);
        if (j == W::npos) break;
        i = j + 1;
    }
}
inline Info inspect(HANDLE h, const W& p) {
    Info b{};
    if (!GetFileInformationByHandle(h, &b)) error(p, GetLastError());
    safe(GetFileType(h) == FILE_TYPE_DISK && !(b.dwFileAttributes & FILE_ATTRIBUTE_REPARSE_POINT) &&
         (b.nFileIndexHigh || b.nFileIndexLow) &&
         ((b.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) || b.nNumberOfLinks == 1), p);
    wchar_t buf[MAX_PATH + 8];
    DWORD n = GetFinalPathNameByHandleW(h, buf, MAX_PATH + 8, FILE_NAME_NORMALIZED | VOLUME_NAME_DOS);
    if (!n) error(p, GetLastError());
    safe(n < MAX_PATH + 8 && W(buf,n) == L"\\\\?\\" + p, p);
    return b;
}
struct Chain {
    std::vector<Handle> locks;
    Info last{};
    Chain(const W& p, bool includeLeaf) {
        checkPath(p);
        safe(includeLeaf || p.size() > 3, p);
        for (size_t end = 3;;) {
            W q = p.substr(0, end);
            Handle h(CreateFileW(q.c_str(), FILE_READ_ATTRIBUTES, FILE_SHARE_READ | FILE_SHARE_WRITE,
                nullptr, OPEN_EXISTING, FILE_FLAG_BACKUP_SEMANTICS | FILE_FLAG_OPEN_REPARSE_POINT, nullptr));
            if (h.h == INVALID_HANDLE_VALUE) error(q, GetLastError());
            last = inspect(h.h, q);
            safe((last.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) != 0, q);
            locks.emplace_back(std::move(h));
            if (end == p.size()) break;
            end = p.find(L'\\',end+1);
            if (end == W::npos) {
                if (!includeLeaf) break;
                end = p.size();
            }
        }
    }
};
inline S hex(ULONGLONG x, size_t width) {
    S s(width, '0');
    while (width) { s[--width] = "0123456789abcdef"[x & 15]; x >>= 4; }
    return s;
}
inline S key(const Info& b) {
    return hex(b.dwVolumeSerialNumber,8) + hex(b.nFileIndexHigh,8) + hex(b.nFileIndexLow,8);
}
inline ULONGLONG bytes(const Info& b) { return (ULONGLONG(b.nFileSizeHigh) << 32) | b.nFileSizeLow; }
inline S token(const Info& b) {
    return key(b) + hex(bytes(b),16) + hex(b.ftLastWriteTime.dwHighDateTime,8) +
           hex(b.ftLastWriteTime.dwLowDateTime,8);
}
struct File {
    W path;
    Chain parent;
    Handle h;
    Info initial;
    File(const W& p, DWORD access = FILE_READ_ATTRIBUTES, DWORD share = shareAll,
         DWORD creation = OPEN_EXISTING)
        : path(p), parent(p,false),
          h(CreateFileW(p.c_str(),access,share,nullptr,creation,FILE_FLAG_OPEN_REPARSE_POINT,nullptr)) {
        if (h.h == INVALID_HANDLE_VALUE) error(p, GetLastError());
        initial = inspect(h.h,p);
        safe(!(initial.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY),p);
    }
    void stable() const { safe(token(inspect(h.h,path)) == token(initial), path); }
    void put(const char* s, DWORD n) {
        DWORD out = 0;
        if (!WriteFile(h.h,s,n,&out,nullptr)) error(path,GetLastError());
        if (out != n) error(path,ERROR_WRITE_FAULT);
    }
    void flush() {
        if (!FlushFileBuffers(h.h)) error(path,GetLastError());
        safe(key(inspect(h.h,path)) == key(initial),path);
    }
};
struct Sha {
    BCRYPT_ALG_HANDLE alg = nullptr;
    BCRYPT_HASH_HANDLE hash = nullptr;
    static void check(NTSTATUS status) {
        if (status < 0) fail(14,L"SHA-256 计算失败，请停止操作并检查系统。");
    }
    Sha() {
        check(BCryptOpenAlgorithmProvider(&alg,BCRYPT_SHA256_ALGORITHM,nullptr,0));
        NTSTATUS status = BCryptCreateHash(alg,&hash,nullptr,0,nullptr,0,0);
        if (status < 0) { BCryptCloseAlgorithmProvider(alg,0); check(status); }
    }
    Sha(const Sha&) = delete;
    Sha& operator=(const Sha&) = delete;
    ~Sha() { BCryptDestroyHash(hash); BCryptCloseAlgorithmProvider(alg,0); }
    void append(const char* p, DWORD n) {
        if (n) check(BCryptHashData(hash,reinterpret_cast<PUCHAR>(const_cast<char*>(p)),n,0));
    }
    S finish() {
        UCHAR out[32];
        check(BCryptFinishHash(hash,out,sizeof out,0));
        S s;
        for (auto x : out) s += hex(x,2);
        return s;
    }
};
inline S stream(const File& src, File* dst) {
    Sha sha;
    std::vector<char> block(4*1024*1024);
    ULONGLONG total = 0;
    for (;;) {
        DWORD n = 0;
        if (!ReadFile(src.h.h,block.data(),DWORD(block.size()),&n,nullptr)) error(src.path,GetLastError());
        if (!n) break;
        total += n;
        sha.append(block.data(),n);
        if (dst) dst->put(block.data(),n);
    }
    safe(total == bytes(src.initial),src.path);
    src.stable();
    return sha.finish();
}
} // namespace io85

inline void dir(const W& p) { io85::Chain chain(p,true); }
inline S dirId(const W& p) { return io85::key(io85::Chain(p,true).last); }
inline bool exists(const W& p) {
    io85::Chain chain(p,false);
    Handle h(CreateFileW(p.c_str(),FILE_READ_ATTRIBUTES,io85::shareAll,nullptr,OPEN_EXISTING,
        FILE_FLAG_OPEN_REPARSE_POINT | FILE_FLAG_BACKUP_SEMANTICS,nullptr));
    if (h.h == INVALID_HANDLE_VALUE) {
        DWORD e = GetLastError();
        if (e == ERROR_FILE_NOT_FOUND) return false;
        io85::error(p,e);
    }
    io85::inspect(h.h,p);
    return true;
}
inline S id(const W& p) { return io85::key(io85::File(p).initial); }
inline S stamp(const W& p) { return io85::token(io85::File(p).initial); }
inline ULONGLONG fileBytes(const W& p) { return io85::bytes(io85::File(p).initial); }
inline S digest(const W& p) {
    io85::File f(p,GENERIC_READ,FILE_SHARE_READ);
    return io85::stream(f,nullptr);
}
inline S hashBytes(const S& s) {
    need(s.size() <= MAXDWORD,14,L"摘要输入过大，请核对清单。");
    io85::Sha sha;
    sha.append(s.data(),DWORD(s.size()));
    return sha.finish();
}
inline S readSmall(const W& p) {
    io85::File f(p,GENERIC_READ,FILE_SHARE_READ);
    auto len = io85::bytes(f.initial);
    need(len <= 1024*1024,12,L"记录过大，请保留现场并核对。\n" + p);
    S s(size_t(len),'\0');
    DWORD n = 0;
    if (len && !ReadFile(f.h.h,&s[0],DWORD(len),&n,nullptr)) io85::error(p,GetLastError());
    io85::safe(n == len,p);
    f.stable();
    return s;
}
inline void writeNew(const W& p, const S& s) {
    need(s.size() <= 1024*1024,12,L"记录过大，已停止写入。");
    io85::File f(p,GENERIC_WRITE | FILE_READ_ATTRIBUTES,0,CREATE_NEW);
    f.put(s.data(),DWORD(s.size()));
    f.flush();
}
inline void copyNew(const W& src, const W& dst, const S& expectedHash) {
    io85::File input(src,GENERIC_READ,FILE_SHARE_READ);
    S created;
    {
        io85::File output(dst,GENERIC_WRITE | FILE_READ_ATTRIBUTES,0,CREATE_NEW);
        created = io85::key(output.initial);
        need(io85::stream(input,&output) == expectedHash,14,L"源文件校验失败，请保留现场。\n" + src);
        output.flush();
    }
    io85::File result(dst,GENERIC_READ,FILE_SHARE_READ);
    io85::safe(io85::key(result.initial) == created,dst);
    need(io85::stream(result,nullptr) == expectedHash,14,L"副本回读失败，请停止并保留现场。\n" + dst);
    input.stable();
}
inline void exclusive(const W& p) {
    io85::File f(p,GENERIC_READ | GENERIC_WRITE | DELETE,0);
}
inline void swapOne(const W& tmp, const W& dest, const S& tmpStamp, const S& destStamp) {
    io85::Chain pin(dest,false);
    io85::safe(tmp.substr(0,tmp.rfind(L'\\')) == dest.substr(0,dest.rfind(L'\\')),tmp);
    {
        io85::File source(tmp,GENERIC_READ | GENERIC_WRITE | DELETE,0);
        io85::File old(dest,GENERIC_READ | GENERIC_WRITE | DELETE,0);
        io85::safe(io85::token(source.initial) == tmpStamp && io85::token(old.initial) == destStamp &&
                   source.initial.dwVolumeSerialNumber == old.initial.dwVolumeSerialNumber &&
                   io85::key(source.initial) != io85::key(old.initial),dest);
        source.stable();
        old.stable();
    }
    if (!MoveFileExW(tmp.c_str(),dest.c_str(),MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH))
        io85::error(dest,GetLastError());
    io85::safe(stamp(dest) == tmpStamp && !exists(tmp),dest);
}
inline void removeOwned(const W& p, const S& expectedStamp) {
    io85::File f(p,FILE_READ_ATTRIBUTES | DELETE,0);
    io85::safe(io85::token(f.initial) == expectedStamp,p);
    FILE_DISPOSITION_INFO info{};
    info.DeleteFile = TRUE;
    if (!SetFileInformationByHandle(f.h.h,FileDispositionInfo,&info,sizeof info))
        io85::error(p,GetLastError());
}
inline void mkdirNew(const W& path) {
    io85::Chain pin(path,false);
    if (!CreateDirectoryW(path.c_str(),nullptr)) io85::error(path,GetLastError());
    dir(path);
}
inline std::set<W> entries(const W& path) {
    io85::Chain pin(path,true);
    std::set<W> names;
    WIN32_FIND_DATAW fd{};
    W query = path + L"\\*";
    struct Search { HANDLE h; ~Search() { if (h != INVALID_HANDLE_VALUE) FindClose(h); } };
    Search search{FindFirstFileW(query.c_str(),&fd)};
    if (search.h == INVALID_HANDLE_VALUE) {
        DWORD e = GetLastError();
        if (e == ERROR_FILE_NOT_FOUND) return names;
        io85::error(path,e);
    }
    do {
        W name(fd.cFileName);
        if (name == L"." || name == L"..") continue;
        io85::safe(!(fd.dwFileAttributes & FILE_ATTRIBUTE_REPARSE_POINT) && names.insert(name).second,path);
    } while (FindNextFileW(search.h,&fd));
    DWORD e = GetLastError();
    if (e != ERROR_NO_MORE_FILES) io85::error(path,e);
    return names;
}
