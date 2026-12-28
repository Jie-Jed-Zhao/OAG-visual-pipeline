#pragma once
#include <map>

namespace steam085 {
// ACF uses quoted key/value pairs and nested objects. Never take a path
// from this file, or accept a nested field as part of AppState itself.
struct Acf {
    const S& text;
    size_t pos = 0;
    std::map<S, S> fields;

    explicit Acf(const S& s) : text(s) {}
    void valid(bool ok) const {
        need(ok, 11, L"Steam 清单缺项、重复或格式异常。请等待更新完成后复核清单。");
    }
    void spaces() {
        while (pos < text.size() && S(" \t\r\n").find(text[pos]) != S::npos) ++pos;
    }
    S quoted() {
        spaces();
        valid(pos < text.size() && text[pos++] == '"');
        const size_t start = pos;
        while (pos < text.size() && text[pos] != '"') {
            if (text[pos] == '\\') ++pos; // Skip an escaped byte, retain raw spelling.
            valid(pos < text.size() && static_cast<unsigned char>(text[pos]) >= 32);
            ++pos;
        }
        valid(pos < text.size());
        S value = text.substr(start, pos - start);
        ++pos;
        return value;
    }
    void object(unsigned depth) {
        spaces();
        valid(depth < 16 && pos < text.size() && text[pos++] == '{');
        std::set<S> seen;
        for (;;) {
            spaces();
            valid(pos < text.size());
            if (text[pos] == '}') { ++pos; return; }
            const S key = quoted();
            S folded = key;
            for (char& c : folded)
                if (c >= 'A' && c <= 'Z') c = char(c - 'A' + 'a');
            valid(!key.empty() && key.find('\\') == S::npos && seen.insert(folded).second);
            spaces();
            valid(pos < text.size());
            if (text[pos] == '{') object(depth + 1);
            else {
                const S value = quoted();
                if (!depth) fields.emplace(key, value);
            }
        }
    }
    const S& field(const S& key) const {
        const auto it = fields.find(key);
        valid(it != fields.end());
        return it->second;
    }
    bool finished(const S& total, const S& done) const {
        const S& n = field(total);
        return !n.empty() && n.find_first_not_of("0123456789") == S::npos && n == field(done);
    }
    void check() {
        if (text.compare(0, 3, "\xEF\xBB\xBF") == 0) pos = 3;
        valid(quoted() == "AppState");
        object(0);
        spaces();
        valid(pos == text.size());
        need(field("appid") == APP_ID && field("installdir") == GAME_NAME &&
             field("buildid") == BUILD_ID && field("TargetBuildID") == BUILD_ID,
             11, L"游戏目录或版本不匹配。请确认 Steam 更新已结束并使用对应版本。");
        need(field("StateFlags") == "4" && field("UpdateResult") == "0" &&
             finished("BytesToStage", "BytesStaged") && finished("BytesToDownload", "BytesDownloaded"),
             11, L"Steam 安装或更新未完成。请等待完成后重试。");
    }
};

inline void checkProcess(const W& name) {
    const W error = L"无法确认游戏是否运行。请退出游戏并检查权限后重试。";
    Handle snap(CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0));
    PROCESSENTRY32W p = {};
    p.dwSize = sizeof(p);
    need(!name.empty() && snap.h != INVALID_HANDLE_VALUE && Process32FirstW(snap.h, &p), 11, error);
    do {
        need(_wcsicmp(p.szExeFile, name.c_str()) != 0, 11, L"游戏正在运行。请完全退出游戏后重试。");
    } while (Process32NextW(snap.h, &p));
    need(GetLastError() == ERROR_NO_MORE_FILES, 11, error);
}
} // namespace steam085

inline void steamGuard(const W& apps, const W& processName) {
    steam085::checkProcess(processName);
    dir(apps);
    const S id(APP_ID), game(GAME_NAME);
    const W app(id.begin(), id.end());
    const W acf = apps + L"\\appmanifest_" + app + L".acf";
    need(exists(acf), 11, L"找不到 Steam 清单。请核对游戏目录。");
    const S before = stamp(acf);
    const S content = readSmall(acf);
    steam085::Acf(content).check();
    for (const auto part : {L"\\downloading", L"\\temp"}) {
        const W base = apps + part;
        if (!exists(base)) continue;
        dir(base);
        const W pending = base + L"\\" + app;
        if (!exists(pending)) continue;
        dir(pending);
        need(entries(pending).empty(), 11, L"发现 Steam 暂存文件。请等待更新完成后重试。");
    }
    const W folder = apps + L"\\common\\" + W(game.begin(), game.end());
    dir(folder);
    const W exe = folder + L"\\Our Adventuring Guild.exe";
    need(exists(exe), 11, L"缺少游戏主程序。请检查安装是否完整。");
    stamp(exe);
    need(stamp(acf) == before, 11, L"Steam 清单在检查中变化。请等待更新完成后重试。");
}
