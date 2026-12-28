#pragma once
// Append-only canonical records. Replay exact transitions, never infer ownership
// from a matching set of hashes alone. A broken chain is evidence, not scratch.
using Six = std::array<S,6>;
inline void proof(bool ok) {
    need(ok,15,L"日志、文件标识或归属不明。请保留现场，勿启动游戏或覆盖文件。");
}
struct Journal {
    W path;
    S binding, raw, last, fileStamp;
    Six live{}, backup{}, staged{};
    std::array<int,6> kind{};
    std::vector<int> order;
    int goal=-1, ready=0, done=0, intent=-1;
    bool base=false;

    Journal(W p,S b):path(p),binding(b) {}
    bool all(int k) const {
        return std::all_of(kind.begin(),kind.end(),[k](int i){return i==k;});
    }
    bool active() const { return goal>=0; }
    bool complete() const {return active() && done==int(order.size());}
    void reset() {
        order.clear();
        staged=Six{};
        goal=intent=-1;
        ready=done=0;
    }
    void apply(const S& body) {
        if (!base) {
            const S prefix="BASE "+binding;
            proof(body.compare(0,prefix.size(),prefix)==0 && body.size()==prefix.size()+12*57);
            for (int i=0;i<12;i++) {
                size_t pos=prefix.size()+57*i;
                S t=body.substr(pos+1,56);
                proof(body[pos]==' ' && t.find_first_not_of("0123456789abcdef")==S::npos);
                (i<6?live:backup)[i%6]=t;
            }
            base=true;
        } else if (body=="BEGIN A" || body=="BEGIN T") {
            proof(!active());
            goal=(body.back()=='T');
            proof(!all(goal) && (goal==0 || all(0)));
            for (int j=0;j<6;j++) {
                int n=goal?j:5-j;
                if (kind[n]!=goal) order.push_back(n);
            }
        } else if (body=="CANCEL") {
            proof(active() && !complete());
            reset();
        } else if (body=="END A" || body=="END T") {
            proof(complete() && all(goal) && goal==(body.back()=='T'));
            reset();
        } else if (body.compare(0,6,"READY ")==0) {
            proof(active() && ready<int(order.size()) && body.size()==64);
            int n=order[ready++];
            proof(body.substr(0,8)=="READY "+std::to_string(n)+" " &&
                  body.find_first_not_of("0123456789abcdef",8)==S::npos);
            staged[n]=body.substr(8);
        } else {
            proof(active() && ready==int(order.size()) && !complete());
            int n=order[done];
            if (body=="INTENT "+std::to_string(n)) {
                proof(intent==-1);
                intent=n;
            } else {
                proof(intent==n && body=="DONE "+std::to_string(n));
                kind[n]=goal;
                live[n]=staged[n];
                staged[n].clear();
                intent=-1;
                ++done;
            }
        }
    }
    S line(const S& body) {
        last=hashBytes(last+"|"+body);
        return body+" "+last+"\n";
    }
    void load() {
        fileStamp=stamp(path);
        raw=readSmall(path);
        proof(!raw.empty() && raw.back()=='\n' && fileStamp==stamp(path));
        for (size_t p=0;p<raw.size();) {
            const size_t end=raw.find('\n',p);
            proof(end!=S::npos && end>=p+66);
            S body=raw.substr(p,end-p-65);
            proof(line(body)==raw.substr(p,end-p+1));
            apply(body);
            p=end+1;
        }
        proof(base);
    }
    void create(const Six& current,const Six& saved) {
        S body="BASE "+binding;
        for (auto& v:current) body+=" "+v;
        for (auto& v:saved) body+=" "+v;
        writeNew(path,body+" "+hashBytes("|"+body)+"\n");
        load();
    }
    void stable() const {
        proof(stamp(path)==fileStamp && readSmall(path)==raw);
    }
    void append(const S& body) {
        stable();
        apply(body);
        S row=line(body);
        proof(raw.size()+row.size()<=1024*1024);
        {
            io85::File f(path,GENERIC_READ|GENERIC_WRITE,0);
            proof(io85::token(f.initial)==fileStamp);
            LARGE_INTEGER pos{};
            pos.QuadPart=raw.size();
            proof(SetFilePointerEx(f.h.h,pos,nullptr,FILE_BEGIN)!=0);
            f.put(row.data(),DWORD(row.size()));
            f.flush();
        }
        raw+=row;
        const S next=stamp(path);
        proof(next.substr(0,24)==fileStamp.substr(0,24));
        fileStamp=next;
        stable();
    }
};
