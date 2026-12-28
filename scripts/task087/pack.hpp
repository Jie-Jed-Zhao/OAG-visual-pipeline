#pragma once

S utf8(const W&);

// OAGPACK1 has a canonical 1024-byte ASCII header followed by six raw ranges.
// Only the compiled pins determine offsets, lengths, hashes and output names.
class Pack {
    io85::File input;
    const int kind;
    ULONGLONG offsets[6]{};
    std::vector<char> block;

    void valid(bool ok) const {
        if (!ok) fail(14,L"整包校验失败。请保留现场，核对并补齐同版本的完整包。\n"+input.path);
    }

    void readExact(char* dst,DWORD count) {
        while (count) {
            DWORD got=0;
            if (!ReadFile(input.h.h,dst,count,&got,nullptr))
                io85::error(input.path,GetLastError());
            valid(got>0 && got<=count);
            dst+=got;
            count-=got;
        }
    }

    void streamMember(int n,io85::File* output) {
        LARGE_INTEGER pos{};
        pos.QuadPart=static_cast<LONGLONG>(offsets[n]);
        if (!SetFilePointerEx(input.h.h,pos,nullptr,FILE_BEGIN))
            io85::error(input.path,GetLastError());
        io85::Sha sha;
        ULONGLONG left=PINS[n].bytes;
        while (left) {
            DWORD count=static_cast<DWORD>(left<block.size()?left:block.size());
            readExact(block.data(),count);
            sha.append(block.data(),count);
            if (output) output->put(block.data(),count);
            left-=count;
        }
        valid(sha.finish()==PINS[n].sha[kind]);
        input.stable();
    }

public:
    // Keep the verified file and parent chain pinned for the whole operation.
    Pack(const W& path,int k)
        :input(path,GENERIC_READ,FILE_SHARE_READ), kind(k), block(4*1024*1024) {
        valid(kind==0 || kind==1);
        S header=kind ? "OAGPACK1 T "+PIN_T+"\n" : "OAGPACK1 A "+PIN_A+"\n";
        ULONGLONG end=1024;
        for (int i=0;i<6;++i) {
            const Pin& p=PINS[i];
            offsets[i]=end;
            end+=p.bytes;
            header+=utf8(p.name)+" "+std::to_string(p.bytes)+" "+p.sha[kind]+"\n";
        }
        valid(header.size()<=1024 && end==io85::bytes(input.initial));
        header.resize(1024,'\0');
        S received(1024,'\0');
        readExact(&received[0],1024);
        valid(received==header);
        for (int i=0;i<6;++i) streamMember(i,nullptr);
        stable();
    }

    S token() const { return io85::token(input.initial); }

    void stable() const {
        input.stable();
        io85::safe(stamp(input.path)==token(),input.path);
    }

    void stage(int n,const W& target) {
        valid(n>=0 && n<6);
        stable();
        S created;
        {
            io85::File out(target,GENERIC_WRITE|FILE_READ_ATTRIBUTES,0,CREATE_NEW);
            created=io85::key(out.initial);
            streamMember(n,&out);
            out.flush();
        }
        io85::File copy(target,GENERIC_READ,FILE_SHARE_READ);
        io85::safe(io85::key(copy.initial)==created,target);
        need(io85::bytes(copy.initial)==PINS[n].bytes &&
             io85::stream(copy,nullptr)==PINS[n].sha[kind],14,
             L"暂存文件回读失败，请停止操作并保留日志。\n"+target);
        stable();
    }
};
