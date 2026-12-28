// Task087: shared transaction engine. No argument ever supplies a file path.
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
#include "layout.hpp"
#include "journal.hpp"
#include "pack.hpp"

S utf8(const W& w) {
    int size=WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,w.data(),int(w.size()),nullptr,0,nullptr,nullptr);
    need(size>0,12,L"文本编码无效，请检查路径。");
    S s(size,'\0');
    WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,w.data(),int(w.size()),&s[0],size,nullptr,nullptr);
    return s;
}
W wide(const S& s) {return W(s.begin(),s.end());}
#include "../task086/feedback.hpp"
W filename(const W& d,int i) {return d+L"\\"+PINS[i].name;}
W tmp(const W& d,int i) {return filename(d,i)+L".oag.tmp";}
void pins() {
    for (int k=0;k<2;++k) {
        S json="{";
        for (int i=0;i<6;++i) {
            const auto& p=PINS[i];
            proof(p.bytes>0 && S(p.sha[0])!=p.sha[1] && S(p.sha[k]).size()==64);
            if (i) json+=",";
            json+="\""+utf8(p.name)+"\":\""+p.sha[k]+"\"";
        }
        proof(hashBytes(json+"}")== (k?PIN_T:PIN_A));
    }
}
S inspectFile(const W& p,int i,int k) {
    S before=stamp(p);
    need(fileBytes(p)==PINS[i].bytes && digest(p)==PINS[i].sha[k] && stamp(p)==before,
         14,L"文件缺损、版本未知或混装。请保留原件，核对备份和版本。\n"+p);
    return before;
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
    const Layout& paths;
    const W self,data,file;
    const S target,acfStamp,gameStamp,stateId,folderId;
    Feedback& ui;
    DWORD childPID=0;
    Engine(const Layout& p,const W& entry,Feedback& f)
        :paths(p),self(entry),data(p.data),file(p.active),target(dirId(data)),
         acfStamp(stamp(p.acf)),gameStamp(stamp(p.exe)),stateId(dirId(p.state)),
         folderId(dirId(p.tools)),ui(f) {}
    S binding() const {
        return hashBytes(S("OAG-P1|")+APP_ID+"|"+BUILD_ID+PIN_A+PIN_T+target+stateId+folderId);
    }
    void guard() const {
        steamGuard(paths.apps,L"Our Adventuring Guild.exe");
        need(stamp(paths.acf)==acfStamp && stamp(paths.exe)==gameStamp && dirId(data)==target &&
             dirId(paths.state)==stateId && dirId(paths.tools)==folderId &&
             target.substr(0,8)==folderId.substr(0,8),11,
             L"游戏、库目录或 Steam 状态已变化，请保留现场并复核。");
    }
    void space(bool staged) const {
        ULONGLONG want=64ULL<<20;
        if(!staged) for(const auto& p:PINS) want+=p.bytes;
        ULARGE_INTEGER free{};
        need(GetDiskFreeSpaceExW(data.c_str(),&free,nullptr,nullptr)!=0,13,L"无法确认磁盘空间，请检查权限。");
        need(free.QuadPart>=want,16,L"游戏库空间不足，请至少留出 "+
             std::to_wstring((want+1048575)/1048576)+L" MiB 后重试。");
    }
    int clean(Six& ids) const {
        proof(staging(data).empty());
        int count=0;
        for (int n=0;n<6;++n) {
            W p=filename(data,n);
            ids[n]=stamp(p);
            S h=digest(p);
            need(fileBytes(p)==PINS[n].bytes && stamp(p)==ids[n] &&
                 (h==PINS[n].sha[0] || h==PINS[n].sha[1]),14,
                 L"游戏文件与支持的版本不符。请停止操作并核对安装。\n"+p);
            count+=h==PINS[n].sha[1];
        }
        unique({ids});
        checkIDs(data,ids);
        need(count==0 || count==6,15,L"发现没有本地操作记录的混合文件。请保留现场，不要覆盖。");
        return count==6;
    }
    void finishCheck(Journal& j) const {
        guard();
        j.stable();
        proof(staging(data).empty());
        checkIDs(data,j.live);
    }
    void access() const {
        for (int i=0;i<6;i++) exclusive(filename(data,i));
    }
    // Verify the entire actual prefix before writing a missing completion.
    // If a staged name is gone, only its recorded identity at the target
    // together with the pending intent may account for its disappearance.
    void observe(Journal& j,bool repairRecord) const {
        proof(!j.ended && binding()==j.binding);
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
        unique({actual,remaining});
        proof(expectedTemps==staging(data));
        checkIDs(data,actual);
        j.stable();
        guard();
        if (moved) {
            proof(repairRecord);
            j.append("DONE "+std::to_string(j.intent));
        }
    }
    void verifyOnly(int requested) const {
        guard();
        if(exists(file)) {
            Journal j(file,binding());
            j.load();
            proof(!j.ended && (j.complete() || !j.active()) && j.all(requested));
            observe(j,false);
        } else {
            Six ids{};
            proof(clean(ids)==requested && !exists(file));
            guard();
        }
    }
    void fresh(int requested) {
        ui.progress(L"正在用独立进程回读全部六件文件，请等待最终结果。");
        W cmd=L"\""+self+L"\" --readback "+(requested?L"T":L"A");
        STARTUPINFOW si{}; si.cb=sizeof(si);
        PROCESS_INFORMATION pi{};
        need(CreateProcessW(self.c_str(),&cmd[0],nullptr,nullptr,FALSE,CREATE_NO_WINDOW,nullptr,
                            paths.tools.c_str(),&si,&pi)!=0,17,L"无法启动独立回读。请勿启动游戏，保留现场。");
        Handle child(pi.hProcess),thread(pi.hThread);
        DWORD code=1;
        childPID=pi.dwProcessId;
        need(childPID!=GetCurrentProcessId() && WaitForSingleObject(child.h,INFINITE)==WAIT_OBJECT_0 &&
             GetExitCodeProcess(child.h,&code) && code==0,17,L"独立回读失败。请勿启动游戏，保留日志后复核。");
    }
    void settle(Journal& j,int k) {
        proof(j.all(k) && (j.complete()||!j.active()) && staging(data).empty());
        fresh(k);
        finishCheck(j);
        j.append(k?"END T":"END A");
        j.archive(paths.state);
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
    void transition(Journal& j,int k,Pack& source,Pack& originals) {
        auto stable=[&] {
            source.stable();
            if(k) originals.stable();
        };
        Six packs{};
        packs[0]=originals.token();
        if(k) packs[1]=source.token();
        unique({j.live,packs});
        guard();
        stable();
        checkIDs(data,j.live);
        proof(staging(data).empty());
        ui.progress(L"正在同卷暂存文件。所有待换件回读通过后才会替换。");
        j.append(k?"BEGIN T":"BEGIN A");
        for (int n:j.order) {
            guard();
            ui.progress(L"暂存 "+std::to_wstring(j.ready+1)+L"/"+std::to_wstring(j.order.size())+L"  "+PINS[n].name);
            stable();
            W t=tmp(data,n);
            source.stage(n,t);
            S tk=stamp(t);
            proof(tk.substr(0,8)==target.substr(0,8));
            j.append("READY "+std::to_string(n)+" "+tk);
        }
        observe(j,false);
        unique({j.live,j.staged,packs});
        while (!j.complete()) {
            int n=j.order[j.done];
            ui.progress(L"替换 "+std::to_wstring(j.done+1)+L"/"+std::to_wstring(j.order.size())+L"  "+PINS[n].name);
            W p=filename(data,n),t=tmp(data,n);
            proof(inspectFile(p,n,j.kind[n])==j.live[n] && inspectFile(t,n,k)==j.staged[n]);
            guard();
            j.append("INTENT "+std::to_string(n));
            checkIDs(data,j.live);
            stable();
            std::set<W> waiting;
            for (int i=0;i<6;++i) if(!j.staged[i].empty()) {
                proof(stamp(tmp(data,i))==j.staged[i]);
                waiting.insert(tmp(data,i));
            }
            proof(staging(data)==waiting && binding()==j.binding);
            guard();
            space(true);
            j.stable();
            swapOne(t,p,j.staged[n],j.live[n]);
#ifdef OAG_SMALL
            if (j.done==2 && exists(paths.library+L"fault.txt") &&
                readSmall(paths.library+L"fault.txt")=="swap") ExitProcess(90);
#endif
            proof(inspectFile(p,n,k)==j.staged[n]);
            j.append("DONE "+std::to_string(n));
        }
        stable();
        settle(j,k);
    }

    W run(int k) {
        ui.progress(L"正在检查 Steam 更新、游戏进程和六件目标文件。");
        guard();
        // Done-* and logs are immutable history, never a source of authority.
        for(const auto& name:entries(paths.state)) {
            if(name==L"Logs" || name==L"Active.bin") continue;
            proof(name.size()==73 && name.substr(0,5)==L"Done-" && name.substr(69)==L".bin"
                  && name.substr(5,64).find_first_not_of(L"0123456789abcdef")==W::npos);
            stamp(paths.state+L"\\"+name);
        }
        Journal j(file,binding());
        if(exists(file)) {
            j.load();
            if(j.ended) {
                Six cleanIds{};
                clean(cleanIds); // A copied END must never explain a mixed state.
                j.archive(paths.state);
            } else {
                ui.progress(L"检测到中断，正在核对本地替换顺序、摘要和文件身份。");
                observe(j,true);
                if(j.complete()) settle(j,j.goal);
            }
        }
        const bool resume=j.base && !j.ended;
        Six ids{};
        int origin=-1;
        if(!resume) {
            proof(!exists(file));
            origin=clean(ids);
            if(origin==k) {
                fresh(k);
                guard();
                proof(!exists(file) && staging(data).empty());
                checkIDs(data,ids);
                return k?L"已经是本版美化，未重复替换。":L"已经是原版，未重复替换。";
            }
        } else {
            if(k && ((!j.all(0) && !j.all(1)) || j.goal==0))
                fail(15,L"上次替换中断，请先双击 Uninstall.exe 恢复原版。");
            if(j.all(k)) {
                if(j.active()) cancel(j);
                settle(j,k);
                return L"已复核当前版本，无需重复替换。";
            }
        }
        ui.progress(L"正在核验 A.pack 中的完整原版。");
        Pack original(paths.tools+L"\\A.pack",0);
        std::unique_ptr<Pack> art;
        if(k) {
            ui.progress(L"正在核验 T.pack 中的完整美化版。");
            art.reset(new Pack(paths.tools+L"\\T.pack",1));
        }
        guard();
        access();
        if(resume && j.active()) cancel(j);
        space(false);
        if(!resume) {
            checkIDs(data,ids);
            proof(staging(data).empty() && !exists(file));
            j=Journal(file,binding());
            j.create(ids,origin);
        }
        transition(j,k,k?*art:original,original);
        return k?L"已安装美化，六件文件核验通过。":L"已恢复原版，六件文件核验通过。";
    }
};

int wmain(int argc,wchar_t** argv) {
    const bool reader=argc>1 && !wcscmp(argv[1],L"--readback");
    SetErrorMode(SEM_FAILCRITICALERRORS|SEM_NOGPFAULTERRORBOX|SEM_NOOPENFILEERRORBOX);
    int code=0;
    W text;
    Feedback ui;
    Handle mutex;
    try {
        if (!reader) {
#ifdef OAG_SMALL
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
        Layout profile(self,OAG_INSTALL!=0);
        io85::Chain pinFolder(profile.tools,true);
        stamp(self);
        need(exists(profile.apps) && exists(profile.acf) && exists(profile.apps+L"\\common") &&
             exists(profile.game) && exists(profile.data) && exists(profile.exe),12,placement);
        io85::Chain pinData(profile.data,true);
        pins();
        if(reader) {
            Engine core(profile,self,ui);
            proof(argc==3 && (W(argv[2])==L"A" || W(argv[2])==L"T"));
            core.verifyOnly(argv[2][0]==L'T');
            return 0;
        }
        // Serialize before creating even the first log or recovery parent.
        W lock=L"Global\\OAG-2026000-"+wide(hashBytes(utf8(profile.data)));
        SetLastError(0);
        mutex.h=CreateMutexW(nullptr,TRUE,lock.c_str());
        DWORD err=GetLastError();
        need(mutex.h && err!=ERROR_ALREADY_EXISTS,10,L"操作正在进行或无法取得独占锁，请等待原窗口完成后复核。");
        ui.open(profile.logs);
        io85::Chain pinState(profile.state,true);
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
