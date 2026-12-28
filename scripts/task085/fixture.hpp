#pragma once
// This is the ONLY profile in Task085. There is deliberately no default root,
// external target argument, environment override or live configuration.
#include "binding.hpp"
#if !defined(OAG_TEST_TREE) || OAG_TEST_TREE != 1 || !defined(OAG_FAULT_TEST)
#error Generate an isolated binding first
#endif
struct Profile {
    W tools,apps,data,recovery,logs,process=L"OAG085MockGame.exe";
    S binding;
    explicit Profile(const W& exe) {
        const W base=LR"(__WORK_VOLUME__\OAG-Workspace\artifacts\task085\r)";
        const W leaf=OAG_FAULT_TEST?L"\\小样 测试":L"\\全量 测试";
        size_t split=TEST_ROOT.rfind(L'\\');
        need(TEST_ROOT.find(base)==0 && split!=W::npos && split>=base.size()+2 &&
             split<=base.size()+3 && TEST_ROOT.substr(split)==leaf &&
             TEST_ROOT.find_first_not_of(L"0123456789",base.size())==split &&
             TEST_ID.size()==24 && TEST_NONCE.size()==48,12,L"测试绑定无效，禁止操作。");
        tools=exe.substr(0,exe.rfind(L'\\'));
        need(tools==TEST_ROOT+L"\\工具 包" &&
             exe==tools+(OAG_INSTALL?L"\\Install.exe":L"\\Uninstall.exe"),
             12,L"仅限固定测试目录。请使用原位置、原名称的测试程序。");
        stamp(exe);
        verify();
        apps=TEST_ROOT+L"\\steamapps";
        data=apps+L"\\common\\Our Adventurer Guild\\Our Adventuring Guild_Data";
        recovery=TEST_ROOT+L"\\recovery";
        logs=TEST_ROOT+L"\\logs";
        binding=TEST_ID+TEST_NONCE;
    }
    void verify() const {
        need(dirId(TEST_ROOT)==TEST_ID && readSmall(TEST_ROOT+L"\\binding.txt")==TEST_NONCE,
             12,L"隔离测试目录身份不符，已停止。请保留现场。");
    }
#if OAG_FAULT_TEST
    // Fault markers are compiled into the small fixture only.
    S fault() const {
        W f=TEST_ROOT+L"\\fault.txt";
        return exists(f)?readSmall(f):S();
    }
    void serializeTest() const { if(fault()=="hold") Sleep(4000); }
    void conditions() const {
        need(fault()!="game",11,L"游戏正在运行。请退出后重试。");
    }
    ULONGLONG available(ULONGLONG actual) const {return fault()=="space"?0:actual;}
    void cut(bool staging,int count,int total) const {
        const S mode=fault();
        if ((staging && count==2 && mode=="stage") ||
            (!staging && ((count==3 && mode=="swap") || (count==total && mode=="last"))))
            ExitProcess(90); // No stack unwinding or synthetic error return.
    }
#else
    void serializeTest() const {}
    void conditions() const {}
    ULONGLONG available(ULONGLONG actual) const {return actual;}
    void cut(bool,int,int) const {}
#endif
};
