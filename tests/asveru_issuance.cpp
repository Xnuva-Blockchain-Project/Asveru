#include "asveru/issuance.hpp"
#include <cstdlib>
#include <iostream>
using namespace asveru::experimental;
void require(bool ok,const char* label) {
    if(!ok){std::cerr<<"FAIL: "<<label<<"\n";std::exit(1);}
    std::cout<<"PASS: "<<label<<"\n";
}
int main(){
    constexpr Amount coin=100000000, subsidy=5*coin;
    auto r=check_reward({RewardKind::work,issuance_cap-2,subsidy,7,9,0,0});
    require(r && r->newly_issued==2 && r->next_issued==issuance_cap,"PoW consumes final two atomic units");
    require(!check_reward({RewardKind::work,issuance_cap-2,subsidy,7,10,0,0}),"PoW over-cap rejected");
    auto s=check_reward({RewardKind::stake,issuance_cap-2,subsidy,7,0,100,109});
    require(s && s->newly_issued==2 && s->next_issued==issuance_cap,"PoS consumes same budget");
    require(!check_reward({RewardKind::stake,issuance_cap-2,subsidy,7,0,100,110}),"PoS over-cap rejected");
    require(!check_reward({RewardKind::stake,r->next_issued,subsidy,7,0,100,108}),"PoS cannot mint after PoW exhausts cap");
    require(!check_reward({RewardKind::work,s->next_issued,subsidy,7,8,0,0}),"PoW cannot mint after PoS exhausts cap");
    r=check_reward({RewardKind::work,issuance_cap,subsidy,7,7,0,0});
    require(r && r->newly_issued==0 && r->next_issued==issuance_cap,"PoW fee-only reward at cap");
    s=check_reward({RewardKind::stake,issuance_cap,subsidy,7,0,100,107});
    require(s && s->newly_issued==0 && s->next_issued==issuance_cap,"PoS principal and fees at cap");
    r=check_reward({RewardKind::work,issuance_cap,subsidy,7,0,0,0});
    require(r && r->next_issued==issuance_cap,"unclaimed fees do not reopen cap");
    s=check_reward({RewardKind::stake,issuance_cap,subsidy,0,0,100,90});
    require(s && s->next_issued==issuance_cap,"principal burn does not reopen cap");
    require(!check_reward({RewardKind::stake,0,subsidy,0,1,100,105}),"nonzero PoS coinbase rejected");
    require(!check_reward({RewardKind::work,0,subsidy,0,1,100,105}),"mixed reward structure rejected");
    require(!check_reward({RewardKind::work,0,subsidy,0,subsidy+1,0,0}),"schedule ceiling respected");
    require(!check_reward({RewardKind::work,-1,subsidy,0,0,0,0}) &&
            !check_reward({RewardKind::work,issuance_cap+1,subsidy,0,0,0,0}),"invalid historical issuance rejected");
    require(!check_reward({RewardKind::work,0,-1,0,0,0,0}) &&
            !check_reward({RewardKind::work,0,subsidy,-1,0,0,0}),"negative amounts rejected");
    require(!check_reward({RewardKind::work,0,subsidy,0,amount_limit,0,0}),"extreme reward rejected without overflow");
    r=check_reward({RewardKind::work,issuance_cap,subsidy,amount_limit,amount_limit,0,0});
    require(r && r->next_issued==issuance_cap,"extreme fee arithmetic does not overflow");
    auto a=check_reward({RewardKind::work,issuance_cap-10,subsidy,0,10,0,0});
    auto b=check_reward({RewardKind::stake,issuance_cap-10,subsidy,0,0,100,106});
    require(a && b && a->next_issued==issuance_cap && b->next_issued==issuance_cap-4,"independent candidate branches use their own parent budgets");
}
