// Task085: shared transaction engine. No argument ever supplies a file path.
#define _WIN32_WINNT 0x0602
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <tlhelp32.h>
#include <algorithm>
#include <array>
#include <memory>
#include <set>
#include <string>
#include <vector>
using S=std::string;
using W=std::wstring;
static_assert(sizeof(void*)==8,"x64 only");
#ifndef OAG_INSTALL
#error Choose one entry at compile time
#endif
struct Error {int code; W message;};
[[noreturn]] void fail(int code,const W& text) {throw Error{code,text};}
void need(bool ok,int code,const W& text) {if(!ok) fail(code,text);}
struct Pin {const wchar_t* name; ULONGLONG bytes; const char* sha[2];};
#include "pins.hpp"
#include "io.hpp"
#include "steam.hpp"
#include "fixture.hpp"
#include "journal.hpp"

S utf8(const W& w) {
    int size=WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,w.data(),int(w.size()),nullptr,0,nullptr,nullptr);
    need(size>0,12,L"文本编码无效，请检查路径。");
    S s(size,'\0');
    WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,w.data(),int(w.size()),&s[0],size,nullptr,nullptr);
    return s;
}
W wide(const S& s) {return W(s.begin(),s.end());}
void output(W text) {
    text=L"【Task085 隔离测试，禁止用于实装】"+text+L"\r\n";
    HANDLE out=GetStdHandle(STD_OUTPUT_HANDLE);
    DWORD n=0;
    if (GetConsoleMode(out,&n)) WriteConsoleW(out,text.data(),DWORD(text.size()),&n,nullptr);
    else {
        S bytes=utf8(text);
        WriteFile(out,bytes.data(),DWORD(bytes.size()),&n,nullptr);
    }
}
W filename(const W& d,int i) {return d+L"\\"+PINS[i].name;}
W tmp(const W& d,int i) {return filename(d,i)+L".oag.tmp";}
std::set<W> names() {
    std::set<W> out;
    for (auto& p:PINS) out.insert(p.name);
    return out;
}
void pins() {
    for (int k=0;k<2;++k) {
        S json="{";
        for (int i=0;i<6;++i) {
            const auto& p=PINS[i];
            proof(p.bytes>0 && S(p.sha[0])!=p.sha[1] && S(p.sha[k]).size()==64);
            if (i) json+=",";
            json+="\""+utf8(p.name)+"\":\""+p.sha[k]+"\"";
        }
        proof(hashBytes(json+"}")== (k?PIN_T:PIN_A) && names().size()==6);
    }
}
S inspectFile(const W& p,int i,int k) {
    S before=stamp(p);
    need(fileBytes(p)==PINS[i].bytes && digest(p)==PINS[i].sha[k] && stamp(p)==before,
         14,L"文件缺损、版本未知或混装。请保留原件，核对备份和版本。\n"+p);
    return before;
}
Six inspectSet(const W& d,int k,bool exact=true) {
    if (exact) need(entries(d)==names(),14,L"文件集合不完整或有额外内容。请检查六件原件。\n"+d);
    Six result;
    for (int i=0;i<6;i++) result[i]=inspectFile(filename(d,i),i,k);
    return result;
}
void checkIDs(const W& d,const Six& ids) {
    for (int i=0;i<6;i++) proof(stamp(filename(d,i))==ids[i]);
}
void unique(std::initializer_list<Six> groups) {
    std::set<S> keys;
    for (auto& group:groups)
        for (auto& val:group) if(!val.empty()) proof(keys.insert(val.substr(0,24)).second);
}
std::set<W> staging(const W& d) {
    std::set<W> found;
    for (auto& file:entries(d)) {
        if(file.size()>=4 && _wcsicmp(file.c_str()+file.size()-4,L".tmp")==0) found.insert(d+L"\\"+file);
    }
    return found;
}
struct Engine {
    const Profile& cfg;
    const W self, data, recovery, backup, payload, file, acf;
    const S target, acfStamp;
    DWORD childPID=0;
    Engine(const Profile& profile,const W& exe)
        :cfg(profile),self(exe),data(cfg.data),recovery(cfg.recovery),backup(recovery+L"\\A"),
         payload(cfg.tools+L"\\T"),file(recovery+L"\\journal.bin"),
         acf(cfg.apps+L"\\appmanifest_"+wide(APP_ID)+L".acf"),
         target(dirId(data)),acfStamp(stamp(acf)) {}
    void guard() const {
        cfg.verify();
        cfg.conditions();
        steamGuard(cfg.apps,cfg.process);
        need(stamp(acf)==acfStamp && dirId(data)==target,11,L"安装目录或更新状态已变化，请停止并复核。");
    }
    S binding() const {
        return hashBytes(cfg.binding+"|"+utf8(data)+"|"+target+"|"+APP_ID+"|"+BUILD_ID+"|"+
                         PIN_A+PIN_T+dirId(recovery)+dirId(backup));
    }
    void space(bool first,bool staged=false) const {
        ULONGLONG total=0;
        if (!staged) for (const auto& p:PINS) total+=p.bytes;
        bool shared=target.substr(0,8)==dirId(recovery).substr(0,8);
        auto enough=[&](const W& p,ULONGLONG bytes) {
            ULARGE_INTEGER free{};
            need(GetDiskFreeSpaceExW(p.c_str(),&free,nullptr,nullptr)!=0,13,L"无法确认可用空间，请检查磁盘权限。");
            const auto want=bytes+(64ULL<<20);
            need(cfg.available(free.QuadPart)>=want,16,p.substr(0,2)+L" 空间不足，请至少留出 "+
                 std::to_wstring((want+1048575)/1048576)+L" MiB 后重试。");
        };
        enough(data,total*(1+(first && shared)));
        if (!shared) enough(recovery,first?total:0);
    }
    void access() const {
        for (int i=0;i<6;i++) exclusive(filename(data,i));
    }
    // Verify the entire actual prefix before writing a missing completion.
    // If a staged name is gone, only its recorded identity at the target
    // together with the pending intent may account for its disappearance.
    void observe(Journal& j,bool repairRecord) const {
        proof(binding()==j.binding && j.backup==inspectSet(backup,0));
        bool moved=false;
        std::set<W> expectedTemps;
        Six actual{},remaining{};
        for (int i=0;i<6;i++) {
            W p=filename(data,i),t=tmp(data,i);
            if (j.intent==i && !exists(t)) {
                proof(!j.staged[i].empty() && inspectFile(p,i,j.goal)==j.staged[i]);
                moved=true;
                actual[i]=j.staged[i];
            } else {
                actual[i]=inspectFile(p,i,j.kind[i]);
                proof(actual[i]==j.live[i]);
                if (!j.staged[i].empty()) {
                    remaining[i]=inspectFile(t,i,j.goal);
                    proof(remaining[i]==j.staged[i]);
                    expectedTemps.insert(t);
                }
            }
        }
        unique({actual,remaining,j.backup});
        proof(expectedTemps==staging(data));
        checkIDs(data,actual);
        checkIDs(backup,j.backup);
        j.stable();
        guard();
        if (moved) {
            proof(repairRecord);
            j.append("DONE "+std::to_string(j.intent));
        }
    }
    void verifyOnly() const {
        guard();
        Journal j(file,binding());
        j.load();
        proof((j.complete() || !j.active()) && (j.all(0)||j.all(1)));
        observe(j,false);
    }
    void fresh() {
        W cmd=L"\""+self+L"\" --readback";
        STARTUPINFOW si{}; si.cb=sizeof(si);
        PROCESS_INFORMATION pi{};
        need(CreateProcessW(self.c_str(),&cmd[0],nullptr,nullptr,FALSE,CREATE_NO_WINDOW,nullptr,
                            cfg.tools.c_str(),&si,&pi)!=0,17,L"无法启动独立回读。请勿启动游戏，保留现场。");
        Handle child(pi.hProcess),thread(pi.hThread);
        DWORD code=1;
        childPID=pi.dwProcessId;
        need(childPID!=GetCurrentProcessId() && WaitForSingleObject(child.h,INFINITE)==WAIT_OBJECT_0 &&
             GetExitCodeProcess(child.h,&code) && code==0,17,L"独立回读失败。请勿启动游戏，保留日志后复核。");
    }
    void settle(Journal& j) {
        proof(j.complete() && j.all(j.goal) && staging(data).empty());
        fresh();
        guard();
        checkIDs(data,j.live);
        checkIDs(backup,j.backup);
        proof(staging(data).empty() && binding()==j.binding);
        j.append(j.goal?"END T":"END A");
    }
    void cancel(Journal& j) const {
        // observe already proved every residual temporary file. Never erase
        // unknown staging or overwrite a destination while cancelling.
        for (int n:j.order) if(!j.staged[n].empty()) {
            guard(); j.stable();
            checkIDs(data,j.live);
            W p=tmp(data,n);
            proof(inspectFile(p,n,j.goal)==j.staged[n]);
            removeOwned(p,j.staged[n]);
        }
        proof(staging(data).empty());
        j.append("CANCEL");
    }
    void transition(Journal& j,int k,const Six& source) {
        const W from=k?payload:backup;
        unique({j.live,j.backup,k?source:Six{}});
        guard();
        checkIDs(from,source);
        checkIDs(data,j.live);
        proof(staging(data).empty());
        j.append(k?"BEGIN T":"BEGIN A");
        for (int n:j.order) {
            guard();
            W src=filename(from,n),t=tmp(data,n);
            proof(stamp(src)==source[n]);
            copyNew(src,t,PINS[n].sha[k]);
            S tk=stamp(t);
            proof(tk.substr(0,8)==target.substr(0,8) && stamp(src)==source[n]);
            j.append("READY "+std::to_string(n)+" "+tk);
            cfg.cut(true,j.ready,int(j.order.size()));
        }
        // At the barrier, all changed files have independent verified copies.
        // During owned recovery unchanged originals are verified in place.
        observe(j,false);
        unique({j.live,j.backup,j.staged,k?source:Six{}});
        while (!j.complete()) {
            int n=j.order[j.done];
            W p=filename(data,n),t=tmp(data,n);
            proof(inspectFile(p,n,j.kind[n])==j.live[n] && inspectFile(t,n,k)==j.staged[n]);
            guard();
            j.append("INTENT "+std::to_string(n));
            checkIDs(data,j.live);
            checkIDs(backup,j.backup);
            checkIDs(from,source);
            std::set<W> waiting;
            for (int i=0;i<6;++i) if(!j.staged[i].empty()) {
                proof(stamp(tmp(data,i))==j.staged[i]);
                waiting.insert(tmp(data,i));
            }
            proof(staging(data)==waiting && binding()==j.binding);
            guard();
            space(false,true);
            j.stable();
            swapOne(t,p,j.staged[n],j.live[n]);
            cfg.cut(false,j.done+1,int(j.order.size()));
            proof(inspectFile(p,n,k)==j.staged[n]);
            j.append("DONE "+std::to_string(n));
        }
        settle(j);
    }
    W run(int k) {
        W lock=L"Global\\OAG-2026000-"+wide(hashBytes(utf8(data)));
        Handle mutex(CreateMutexW(nullptr,TRUE,lock.c_str()));
        DWORD err=GetLastError();
        need(mutex.h && err!=ERROR_ALREADY_EXISTS,10,L"已有操作进行中，请等待结束。");
        cfg.serializeTest();
        io85::Chain pinData(data,true),pinStore(recovery,true);
        guard();
        const bool first=!exists(file);
        need(exists(backup)!=first,15,L"备份与安装记录不配套。请保留现场，勿覆盖备份。");
        Six src{};
        if (first) {
            proof(entries(recovery).empty() && staging(data).empty());
            Six original=inspectSet(data,0,false);
            if (!k) return L"已核实原版 A，未替换文件。";
            src=inspectSet(payload,1);
            unique({original,src});
            access(); space(true); guard();
            checkIDs(data,original);
            mkdirNew(backup);
            for (int i=0;i<6;++i) {
                guard();
                proof(stamp(filename(data,i))==original[i]);
                copyNew(filename(data,i),filename(backup,i),PINS[i].sha[0]);
            }
            Six saved=inspectSet(backup,0);
            checkIDs(data,original);
            checkIDs(payload,src);
            unique({original,saved,src});
            guard();
            Journal initial(file,binding());
            initial.create(original,saved);
        }
        io85::Chain pinBackup(backup,true);
        proof(entries(recovery)==std::set<W>{L"A",L"journal.bin"});
        Journal j(file,binding());
        j.load();
        observe(j,true);
        if (j.complete()) settle(j);
        if (!j.all(0) && !j.all(1) && k)
            fail(15,L"上次替换中断。请勿启动游戏，使用卸载入口恢复原版。");
        if (j.active()) {
            if (j.goal==0 && k) fail(15,L"上次卸载中断，请先重新运行卸载。");
            cancel(j);
        }
        if (j.all(k)) {
            proof(staging(data).empty());
            return k?L"已核实安装 T，无需重复安装。":L"已核实原版 A，无需重复卸载。";
        }
        if (k) {
            proof(j.all(0));
            if(!first) src=inspectSet(payload,1);
        } else src=j.backup;
        access(); space(false);
        transition(j,k,src);
        return k?L"安装完成。六件文件独立校验通过。":L"卸载完成。原版六件文件独立校验通过。";
    }
};

int wmain(int argc,wchar_t** argv) {
    int code=0;
    W text,logDir;
    DWORD child=0;
    try {
        wchar_t buf[MAX_PATH];
        DWORD n=GetModuleFileNameW(nullptr,buf,MAX_PATH);
        need(n && n<MAX_PATH,12,L"入口路径异常。请核对测试目录。");
        W self(buf,n);
        Profile profile(self);
        pins();
        const bool reader=argc==2 && W(argv[1])==L"--readback";
        need(argc==1 || reader,12,L"不接受外部目标、参数或故障开关。");
        if (!reader) {
            dir(profile.logs);
            logDir=profile.logs;
        }
        Engine core(profile,self);
        if(reader) {core.verifyOnly();return 0;}
        text=core.run(OAG_INSTALL);
        child=core.childPID;
    } catch(const Error& e) {
        code=e.code;
        text=e.message;
    } catch(...) {
        code=19;
        text=L"未预期错误。请停止操作并保留日志。";
    }
    if (code!=0 && code!=10) text+=L"\n未确认完成，请勿启动游戏。";
    if (child) text+=L" 回读进程 "+std::to_wstring(child);
    if (!logDir.empty()) {
        try {
            FILETIME t;
            GetSystemTimeAsFileTime(&t);
            W name=std::to_wstring(t.dwHighDateTime)+L"-"+std::to_wstring(t.dwLowDateTime)
                  +L"-"+std::to_wstring(GetCurrentProcessId())+L".log";
            writeNew(logDir+L"\\"+name,utf8(W(OAG_INSTALL?L"Install ":L"Uninstall ")+
                     std::to_wstring(code)+L" "+text+L"\r\n"));
        } catch(...) {
            text+=L" 日志写入失败，请保留此消息并核对现场。";
            if(!code) code=13;
        }
    }
    output(text);
    return code;
}
