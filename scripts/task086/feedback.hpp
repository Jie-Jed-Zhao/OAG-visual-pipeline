#pragma once
// Walk one existing parent at a time. io85::exists fails closed if a
// parent is missing, and every creation is exclusive, without traversal.
bool directoryTree(const W& path,bool create) {
    io85::checkPath(path);
    for (size_t i=3;i<path.size();) {
        const size_t slash=path.find(L'\\',i);
        const W d=path.substr(0,slash);
        if (!exists(d)) {
            if (!create) return false;
            mkdirNew(d);
        }
        dir(d);
        if (slash==W::npos) break;
        i=slash+1;
    }
    return true;
}

void normalUser() {
    HANDLE raw=nullptr;
    const W note=L"请用普通用户双击运行，不要使用管理员身份。";
    need(OpenProcessToken(GetCurrentProcess(),TOKEN_QUERY,&raw)!=0,13,note);
    Handle token(raw);
    TOKEN_ELEVATION elevation{};
    DWORD got=0;
    need(GetTokenInformation(token.h,TokenElevation,&elevation,sizeof elevation,&got)!=0 &&
         got==sizeof elevation && !elevation.TokenIsElevated,13,note);
}

bool output(const W& text) {
    W line=text+L"\r\n";
    HANDLE out=GetStdHandle(STD_OUTPUT_HANDLE);
    DWORD n=0;
    if (GetConsoleMode(out,&n))
        return WriteConsoleW(out,line.data(),DWORD(line.size()),&n,nullptr) && n==line.size();
    const S bytes=utf8(line);
    return WriteFile(out,bytes.data(),DWORD(bytes.size()),&n,nullptr) && n==bytes.size();
}

struct Feedback {
    W path;
    std::unique_ptr<io85::File> stream;
    void open(const W& logs) {
        directoryTree(logs,true);
        FILETIME t{};
        GetSystemTimeAsFileTime(&t);
        W name=std::to_wstring(t.dwHighDateTime)+L"-"+std::to_wstring(t.dwLowDateTime)+
            L"-"+std::to_wstring(GetCurrentProcessId())+L".log";
        path=logs+L"\\"+name;
        stream.reset(new io85::File(path,GENERIC_WRITE|FILE_READ_ATTRIBUTES,FILE_SHARE_READ,CREATE_NEW));
        log(OAG_INSTALL?L"Install 2026000 / 22403730":L"Uninstall 2026000 / 22403730");
    }
    void log(const W& text) {
        const S line=utf8(text+L"\r\n");
        stream->put(line.data(),DWORD(line.size()));
        stream->flush();
    }
    void progress(const W& text) {
        output(text);
        log(text);
    }
    W finish(int& code,const W& result) {
        W status=(code?L"操作未完成。请勿启动游戏。\r\n":L"操作已完成，可以启动游戏。\r\n")+result;
        if (stream) {
            try {
                log(L"退出码 "+std::to_wstring(code)+L"  "+status);
                return status+L"\r\n日志  "+path;
            } catch (...) {
                if(!code) code=13;
                return L"日志未能写完，请勿启动游戏。请保留现场并反馈此窗口。\r\n日志位置  "+path;
            }
        }
        return status+L"\r\n本次未创建日志，请保留此窗口的截图。";
    }
};

void dismiss(const W& finalText) {
    HANDLE in=GetStdHandle(STD_INPUT_HANDLE);
    DWORD mode=0,read=0;
    const bool console=GetConsoleMode(in,&mode)!=0;
    if (console) FlushConsoleInputBuffer(in);
    if (output(finalText) && output(L"按回车键关闭。")) {
        if (console) {
            wchar_t ch;
            while (ReadConsoleW(in,&ch,1,&read,nullptr) && read)
                if (ch==L'\r' || ch==L'\n') return;
        } else if (GetFileType(in)==FILE_TYPE_PIPE) {
            char ch;
            while (ReadFile(in,&ch,1,&read,nullptr) && read)
                if (ch=='\r' || ch=='\n') return;
            return;
        }
    }
    // A normal Explorer launch has its own console. If no console is usable,
    // still keep the result visible. The readback process never reaches here.
    MessageBoxW(nullptr,finalText.c_str(),L"OAG 私人美化",MB_OK|MB_SETFOREGROUND);
}
