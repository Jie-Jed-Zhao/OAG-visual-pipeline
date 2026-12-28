#pragma once
// Append-only canonical records. Replay exact transitions, never infer ownership
// from a matching set of hashes alone. A broken chain is evidence, not scratch.
using Six = std::array<S,6>;
inline void proof(bool ok) {
    need(ok,15,L"日志、文件标识或归属不明。请保留现场，勿启动游戏或覆盖文件。");
}
struct Journal {
    W path;
    S binding, recorded, raw, last, fileStamp;
    Six live{}, staged{};
    std::array<int,6> kind{};
    std::vector<int> order;
    int goal=-1, ready=0, done=0, intent=-1;
    bool base=false, ended=false;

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
        proof(!ended);
        if (!base) {
            // BASE <scope+record-ID hash> <A|T> <six initial stamps>.
            proof(body.size()==71+6*57 && body.substr(0,5)=="BASE " && body[69]==' ' &&
                  (body[70]=='A' || body[70]=='T'));
            recorded=body.substr(5,64);
            proof(recorded.find_first_not_of("0123456789abcdef")==S::npos);
            kind.fill(body[70]=='T');
            for (int i=0;i<6;i++) {
                size_t pos=71+57*i;
                S t=body.substr(pos+1,56);
                proof(body[pos]==' ' && t.find_first_not_of("0123456789abcdef")==S::npos);
                live[i]=t;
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
            proof((!active() || complete()) && all(body.back()=='T'));
            reset();
            ended=true;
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
        // A closed, copied record can only be archived. It can never authorize recovery.
        proof(base && (ended || recorded==hashBytes(binding+fileStamp.substr(0,24))));
    }
    void create(const Six& current,int originalKind) {
        {
            io85::File f(path,GENERIC_WRITE|FILE_READ_ATTRIBUTES,0,CREATE_NEW);
            S body="BASE "+hashBytes(binding+io85::key(f.initial))+(originalKind?" T":" A");
            for (auto& v:current) body+=" "+v;
            S first=body+" "+hashBytes("|"+body)+"\n";
            f.put(first.data(),DWORD(first.size()));
            f.flush();
        }
        load();
        proof(!ended && live==current && all(originalKind));
    }
    void archive(const W& state) const {
        proof(ended);
        stable();
        S tag=hashBytes(last+fileStamp);
        W dst=state+L"\\Done-"+W(tag.begin(),tag.end())+L".bin";
        proof(!exists(dst));
        stable();
        if(!MoveFileExW(path.c_str(),dst.c_str(),MOVEFILE_WRITE_THROUGH))
            io85::error(dst,GetLastError());
        proof(!exists(path) && stamp(dst)==fileStamp && readSmall(dst)==raw);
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
