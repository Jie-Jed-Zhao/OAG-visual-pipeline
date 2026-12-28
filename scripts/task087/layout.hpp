#pragma once
// Pure lexical resolution. Even a drive root keeps its trailing slash.
// No registry, environment, current directory or manifest path is used.
const W placement=L"放置位置不正确。请把整个 OAG-Portable 放到游戏所在的 Steam 库根目录。"
                  L"\n请按下面的示例并列放置两个文件夹\n  OAG-Portable\\Install.exe\n  steamapps\\common\\Our Adventurer Guild";
struct Layout {
    W tools,library,apps,acf,game,data,exe,state,logs,active;
    explicit Layout(const W& entry,bool install) {
        io85::checkPath(entry);
        const W suffix=install?L"OAG-Portable\\Install.exe":L"OAG-Portable\\Uninstall.exe";
        need(entry.size()>=suffix.size()+3 && entry.compare(entry.size()-suffix.size(),suffix.size(),suffix)==0,
             12,placement);
        library=entry.substr(0,entry.size()-suffix.size());
        need(library.back()==L'\\',12,placement);
        tools=library+L"OAG-Portable";
        apps=library+L"steamapps";
        acf=apps+L"\\appmanifest_2026000.acf";
        game=apps+L"\\common\\Our Adventurer Guild";
        data=game+L"\\Our Adventuring Guild_Data";
        exe=game+L"\\Our Adventuring Guild.exe";
        state=tools+L"\\State";
        logs=state+L"\\Logs";
        active=state+L"\\Active.bin";
        for (auto p:{&apps,&data,&exe,&acf,&logs,&active}) io85::checkPath(*p);
        need(data.size()+1+sizeof("sharedassets2.assets.resS.oag.tmp")<MAX_PATH &&
             state.size()+74<MAX_PATH,12,L"目录太长。请使用较短的标准本地 Steam 库路径。");
    }
};
