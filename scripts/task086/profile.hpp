#pragma once
// A build must explicitly select exactly one profile. Input paths are never
// taken from argv, environment, manifest fields or a journal.
#if defined(OAG_PRIVATE) == defined(OAG_ISOLATED)
#error Select one profile
#endif
#ifdef OAG_ISOLATED
#include "isolated.hpp"
#endif

struct Profile {
    W tools,apps,acf,data,process,recovery,logs;
    S binding;
    explicit Profile(const W& exe) {
        tools=exe.substr(0,exe.rfind(L'\\'));
        need(exe==tools+(OAG_INSTALL?L"\\Install.exe":L"\\Uninstall.exe"),
             12,L"请保留程序原名，从完整交付目录启动。");
#ifdef OAG_PRIVATE
        apps=LR"(__GAME_VOLUME__\Steam\steamapps)";
        acf=LR"(__GAME_VOLUME__\Steam\steamapps\appmanifest_2026000.acf)";
        data=LR"(__GAME_VOLUME__\Steam\steamapps\common\Our Adventurer Guild\Our Adventuring Guild_Data)";
        process=L"Our Adventuring Guild.exe";
        recovery=LR"(__WORK_VOLUME__\OAG-Recovery\2026000\22403730)";
        logs=LR"(__WORK_VOLUME__\OAG-Recovery\logs\2026000\22403730)";
        binding="OAG-Win64-v1";
#else
        const W base=LR"(__WORK_VOLUME__\OAG-Workspace\artifacts\task086\r)";
        const W leaf=TEST_SMALL?L"\\小样 测试":L"\\全量 测试";
        size_t split=TEST_ROOT.rfind(L'\\');
        need(TEST_ROOT.find(base)==0 && split!=W::npos && split>=base.size()+2 &&
             split<=base.size()+3 && TEST_ROOT.substr(split)==leaf &&
             TEST_ROOT.find_first_not_of(L"0123456789",base.size())==split &&
             TEST_ID.size()==24 && TEST_NONCE.size()==48 &&
             tools==TEST_ROOT+L"\\工具 包",12,L"隔离测试绑定不符，禁止操作。");
        apps=TEST_ROOT+L"\\steamapps";
        acf=apps+L"\\appmanifest_2026000.acf";
        data=apps+L"\\common\\Our Adventurer Guild\\Our Adventuring Guild_Data";
        process=L"OAG086MockGame.exe";
        recovery=TEST_ROOT+L"\\OAG-Recovery\\2026000\\22403730";
        logs=TEST_ROOT+L"\\OAG-Recovery\\logs\\2026000\\22403730";
        binding=TEST_ID+TEST_NONCE;
#endif
        stamp(exe);
        verify();
    }
    void verify() const {
#ifdef OAG_ISOLATED
        need(dirId(TEST_ROOT)==TEST_ID && readSmall(TEST_ROOT+L"\\binding.txt")==TEST_NONCE,
             12,L"测试目录身份不符，请保留现场。");
#endif
    }
#if defined(OAG_ISOLATED) && TEST_SMALL
    S fault() const {
        W path=TEST_ROOT+L"\\fault.txt";
        return exists(path)?readSmall(path):S();
    }
#endif
};
