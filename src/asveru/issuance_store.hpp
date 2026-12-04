// SPDX-License-Identifier: MIT
#pragma once
#include "issuance.hpp"
#include <sqlite3.h>
#include <stdexcept>
#include <string>
#include <string_view>
#include <utility>

namespace asveru::experimental {
// Isolated persistence candidate. NOT the native chainstate database.
// All block IDs, historical issuance, reward inputs and chain selection must
// be supplied by an independently validated host. No mainnet activation.
struct IssuanceTip { std::string id; Amount height; Amount issued; };
class IssuanceStore {
    sqlite3* db_=nullptr;
    struct Statement {
        sqlite3_stmt* s=nullptr;
        Statement(sqlite3* db,const char* sql) {
            if(sqlite3_prepare_v2(db,sql,-1,&s,nullptr)!=SQLITE_OK)
                throw std::runtime_error(sqlite3_errmsg(db));
        }
        ~Statement(){sqlite3_finalize(s);}
        Statement(const Statement&)=delete;
        void bind(int i,Amount n){if(sqlite3_bind_int64(s,i,n)!=SQLITE_OK) throw std::runtime_error("bind integer");}
        void bind(int i,const std::string& v){if(sqlite3_bind_text(s,i,v.c_str(),-1,SQLITE_TRANSIENT)!=SQLITE_OK) throw std::runtime_error("bind text");}
        int step(){const auto rc=sqlite3_step(s); if(rc!=SQLITE_ROW && rc!=SQLITE_DONE) throw std::runtime_error(sqlite3_errmsg(sqlite3_db_handle(s))); return rc;}
    };
    void exec(const char* sql){
        if(sqlite3_exec(db_,sql,nullptr,nullptr,nullptr)!=SQLITE_OK) throw std::runtime_error(sqlite3_errmsg(db_));
    }
    struct Transaction {
        IssuanceStore& store; bool done=false;
        explicit Transaction(IssuanceStore& s):store(s){store.exec("BEGIN IMMEDIATE");}
        ~Transaction(){if(!done) sqlite3_exec(store.db_,"ROLLBACK",nullptr,nullptr,nullptr);}
        void commit(){store.exec("COMMIT");done=true;}
    };
    static bool valid_id(std::string_view id){
        return id.size()==64 && id.find_first_not_of("0123456789abcdef")==std::string_view::npos;
    }
    std::optional<IssuanceTip> read_tip(){
        Statement q(db_,"SELECT id,height,issued FROM ledger ORDER BY height DESC LIMIT 1");
        if(q.step()==SQLITE_DONE) return {};
        return IssuanceTip{reinterpret_cast<const char*>(sqlite3_column_text(q.s,0)),sqlite3_column_int64(q.s,1),sqlite3_column_int64(q.s,2)};
    }
    void insert(const IssuanceTip& t,const std::string& parent){
        Statement q(db_,"INSERT INTO ledger(height,id,parent,issued) VALUES(?,?,?,?)");
        q.bind(1,t.height);q.bind(2,t.id);q.bind(3,parent);q.bind(4,t.issued);q.step();
    }
public:
    explicit IssuanceStore(const std::string& path){
        if(sqlite3_open_v2(path.c_str(),&db_,SQLITE_OPEN_READWRITE|SQLITE_OPEN_CREATE,nullptr)!=SQLITE_OK){
            sqlite3_close(db_);throw std::runtime_error("open issuance database");
        }
        try {
            sqlite3_busy_timeout(db_,5000);
            exec("PRAGMA synchronous=FULL");
            exec("CREATE TABLE IF NOT EXISTS ledger(height INTEGER PRIMARY KEY CHECK(height>=0),id TEXT NOT NULL UNIQUE,parent TEXT NOT NULL,issued INTEGER NOT NULL CHECK(issued>=0 AND issued<=11000000000000000))");
        } catch(...) {sqlite3_close(db_);throw;}
    }
    ~IssuanceStore(){sqlite3_close(db_);}
    IssuanceStore(const IssuanceStore&)=delete;
    IssuanceStore& operator=(const IssuanceStore&)=delete;
    std::optional<IssuanceTip> tip(){return read_tip();}
    // The caller must establish the anchor through historical replay.
    bool initialise(const IssuanceTip& anchor){
        if(!valid_id(anchor.id)||anchor.height<0||!xnuva::amount::InRange(anchor.issued,issuance_cap)) return false;
        Transaction tx(*this);
        if(read_tip()) return false;
        insert(anchor,"");tx.commit();return true;
    }
    bool connect(const std::string& id,const std::string& parent,Amount height,RewardContext reward){
        if(!valid_id(id)||!valid_id(parent)||id==parent) return false;
        Transaction tx(*this);
        const auto prev=read_tip();
        if(!prev||prev->id!=parent||prev->height==amount_limit||height!=prev->height+1) return false;
        // Never trust a caller-supplied issuance total.
        reward.issued=prev->issued;
        const auto result=check_reward(reward);
        if(!result) return false;
        Statement dup(db_,"SELECT 1 FROM ledger WHERE id=?");dup.bind(1,id);
        if(dup.step()==SQLITE_ROW) return false;
        insert({id,height,result->next_issued},parent);tx.commit();return true;
    }
    bool disconnect(const std::string& expected){
        Transaction tx(*this);
        const auto prev=read_tip();
        if(!prev||prev->id!=expected) return false;
        Statement q(db_,"SELECT parent FROM ledger WHERE id=?");q.bind(1,expected);
        if(q.step()!=SQLITE_ROW) return false;
        std::string parent=reinterpret_cast<const char*>(sqlite3_column_text(q.s,0));
        if(parent.empty()) return false; // never cross the verified anchor
        Statement p(db_,"SELECT 1 FROM ledger WHERE height=? AND id=?");
        p.bind(1,prev->height-1);p.bind(2,parent);
        if(p.step()!=SQLITE_ROW) return false;
        Statement del(db_,"DELETE FROM ledger WHERE id=?");del.bind(1,expected);del.step();
        tx.commit();return true;
    }
};
}
