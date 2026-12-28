// Task086: shared transaction engine. No argument ever supplies a file path.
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
#include "../task085/io.hpp"
#include "../task085/steam.hpp"
#include "profile.hpp"
#include "../task085/journal.hpp"

S utf8(const W& w) {
    int size=WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,w.data(),int(w.size()),nullptr,0,nullptr,nullptr);
    need(size>0,12,L"文本编码无效，请检查路径。");
    S s(size,'\0');
    WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,w.data(),int(w.size()),&s[0],size,nullptr,nullptr);
    return s;
}
W wide(const S& s) {return W(s.begin(),s.end());}
#include "feedback.hpp"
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
    Feedback& ui;
    DWORD childPID=0;
    Engine(const Profile& profile,const W& exe,Feedback& feedback)
        :cfg(profile),self(exe),data(cfg.data),recovery(cfg.recovery),backup(recovery+L"\\A"),
         payload(cfg.tools+L"\\T"),file(recovery+L"\\journal.bin"),
         acf(cfg.acf),target(dirId(data)),acfStamp(stamp(acf)),ui(feedback) {}
    void guard() const {
        cfg.verify();
#if defined(OAG_ISOLATED) && TEST_SMALL
        need(cfg.fault()!="game",11,L"游戏正在运行。请退出后重试。");
#endif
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
        auto enough=[&](const W& p,ULONGLONG bytes,bool original) {
            ULARGE_INTEGER free{};
            need(GetDiskFreeSpaceExW(p.c_str(),&free,nullptr,nullptr)!=0,13,L"无法确认可用空间，请检查磁盘权限。");
            const auto want=bytes+(64ULL<<20);
#if defined(OAG_ISOLATED) && TEST_SMALL
            if(cfg.fault()==(original?"backup-space":"stage-space")) free.QuadPart=0;
#endif
            need(free.QuadPart>=want,16,p.substr(0,2)+(original?L" 备份盘":L" 游戏盘")+
                 L"空间不足，请至少留出 "+std::to_wstring((want+1048575)/1048576)+L" MiB 后重试。");
        };
        enough(data,total,false);
        enough(cfg.logs,first?total:0,true);
        if (first && target.substr(0,8)==dirId(cfg.logs).substr(0,8)) enough(data,2*total,false);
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
    bool noHistory() const {
        return !directoryTree(recovery,false) || entries(recovery).empty();
    }
    void verifyOnly(bool originalOnly) const {
        guard();
#if defined(OAG_ISOLATED) && TEST_SMALL
        if (cfg.fault()=="child") fail(17,L"读回失败");
#endif
        if (originalOnly) {
            proof(noHistory() && staging(data).empty());
            Six a=inspectSet(data,0,false);
            unique({a});
            checkIDs(data,a);
            guard();
            return;
        }
        proof(entries(recovery)==std::set<W>{L"A",L"journal.bin"});
        Journal j(file,binding());
        j.load();
        proof((j.complete() || !j.active()) && (j.all(0)||j.all(1)));
        observe(j,false);
    }
    void fresh(bool originalOnly=false) {
        ui.progress(L"正在用独立进程回读全部六件文件，请等待最终结果。");
        W cmd=L"\""+self+L"\" "+(originalOnly?L"--readback-original":L"--readback");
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
        ui.progress(L"正在游戏盘暂存并校验完整目标集合。");
        j.append(k?"BEGIN T":"BEGIN A");
        for (int n:j.order) {
            guard();
            ui.progress(L"暂存 "+std::to_wstring(j.ready+1)+L"/"+std::to_wstring(j.order.size())+L"  "+PINS[n].name);
            W src=filename(from,n),t=tmp(data,n);
            proof(stamp(src)==source[n]);
            copyNew(src,t,PINS[n].sha[k]);
            S tk=stamp(t);
            proof(tk.substr(0,8)==target.substr(0,8) && stamp(src)==source[n]);
            j.append("READY "+std::to_string(n)+" "+tk);

        }
        // At the barrier, all changed files have independent verified copies.
        // During owned recovery unchanged originals are verified in place.
        observe(j,false);
        unique({j.live,j.backup,j.staged,k?source:Six{}});
        while (!j.complete()) {
            int n=j.order[j.done];
            ui.progress(L"替换 "+std::to_wstring(j.done+1)+L"/"+std::to_wstring(j.order.size())+L"  "+PINS[n].name);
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
#if defined(OAG_ISOLATED) && TEST_SMALL
            if (cfg.fault()=="swap" && j.done==2) ExitProcess(90);
#endif
            proof(inspectFile(p,n,k)==j.staged[n]);
            j.append("DONE "+std::to_string(n));
        }
        settle(j);
    }
    W run(int k) {
        io85::Chain pinData(data,true);
        ui.progress(L"正在检查 Steam 版本、更新状态和目标文件。");
        guard();
        const bool first=noHistory();
        Six src{};
        if (first) {
            proof(staging(data).empty());
            Six original=inspectSet(data,0,false);
            unique({original});
            if (!k) {
                fresh(true);
                guard();
                checkIDs(data,original);
                proof(noHistory() && staging(data).empty());
                return L"已核实原版 A，无需卸载，未创建备份。";
            }
            ui.progress(L"正在校验美化包及两盘剩余空间。");
            src=inspectSet(payload,1);
            unique({original,src});
            access(); space(true); guard();
            checkIDs(data,original);
            directoryTree(recovery,true);
            io85::Chain pinInitial(recovery,true);
            proof(entries(recovery).empty());
            ui.progress(L"正在保存首次原版备份。全部备份回读通过后才会替换。");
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
        io85::Chain pinStore(recovery,true);
        need(exists(file) && exists(backup),15,L"备份或安装记录缺失。请保留现场，不要覆盖或重建备份。");
        io85::Chain pinBackup(backup,true);
        proof(entries(recovery)==std::set<W>{L"A",L"journal.bin"});
        Journal j(file,binding());
        j.load();
        ui.progress(L"正在逐件核对备份与当前安装记录。");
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
            if (!childPID) fresh();
            guard();
            j.stable();
            checkIDs(data,j.live);
            checkIDs(backup,j.backup);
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
    const bool original=argc==2 && !wcscmp(argv[1],L"--readback-original");
    const bool reader=original || (argc==2 && !wcscmp(argv[1],L"--readback"));
    SetErrorMode(SEM_FAILCRITICALERRORS|SEM_NOGPFAULTERRORBOX|SEM_NOOPENFILEERRORBOX);
    int code=0;
    W text;
    Feedback ui;
    Handle mutex;
    try {
        if (!reader) {
#ifdef OAG_ISOLATED
            output(L"【隔离测试】");
#endif
            output(OAG_INSTALL?L"OAG 美化安装   正在检查，请勿启动游戏或关闭窗口。":
                               L"OAG 美化卸载   正在检查，请勿启动游戏或关闭窗口。");
        }
        need(argc==1 || reader,12,L"不接受外部参数。请直接双击原程序。");
        normalUser();
        wchar_t buf[MAX_PATH];
        DWORD n=GetModuleFileNameW(nullptr,buf,MAX_PATH);
        need(n && n<MAX_PATH,12,L"入口路径异常。请核对程序位置。");
        W self(buf,n);
        Profile profile(self);
        pins();
        if(reader) {
            Engine core(profile,self,ui);
            core.verifyOnly(original);
            return 0;
        }
        // Serialize before creating even the first log or recovery parent.
        W lock=L"Global\\OAG-2026000-"+wide(hashBytes(utf8(profile.data)));
        SetLastError(0);
        mutex.h=CreateMutexW(nullptr,TRUE,lock.c_str());
        DWORD err=GetLastError();
        need(mutex.h && err!=ERROR_ALREADY_EXISTS,10,L"操作正在进行或无法取得独占锁，请等待原窗口完成后复核。");
        ui.open(profile.logs);
#if defined(OAG_ISOLATED) && TEST_SMALL
        if(profile.fault()=="hold") Sleep(3500);
#endif
        Engine core(profile,self,ui);
        text=core.run(OAG_INSTALL);
        proof(core.childPID!=0);
        text+=L" 回读进程 "+std::to_wstring(core.childPID);
    } catch(const Error& e) {
        if(reader) return e.code;
        code=e.code;
        text=e.message;
    } catch(...) {
        if(reader) return 19;
        code=19;
        text=L"未预期错误。请停止操作并保留日志。";
    }
    W finalText=ui.finish(code,text);
    ui.stream.reset();
    if(mutex.h && mutex.h!=INVALID_HANDLE_VALUE) {
        if(code!=10) ReleaseMutex(mutex.h);
        CloseHandle(mutex.h);
        mutex.h=INVALID_HANDLE_VALUE;
    }
    dismiss(finalText);
    return code;
}
