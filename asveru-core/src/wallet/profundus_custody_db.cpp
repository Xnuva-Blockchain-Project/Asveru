// SPDX-License-Identifier: MIT
// Offline database record checks shared by wallet loading and the wallet tool.
// No node, mempool or chainstate dependencies.
#include <wallet/profundus_records.h>
#include <streams.h>
#include <algorithm>

namespace profundus::wallet_native {
namespace {
using KeyType=std::pair<std::string,std::pair<tx::Digest,tx::Digest>>;
}
bool CheckCustodyRecords(::wallet::DatabaseBatch& batch,bool expected,
    const uint256* genesis,std::set<CScript>* scripts) noexcept {
    try {
        DataStream prefix;
        prefix << std::string(RECORD_TYPE);
        auto cursor=batch.GetNewPrefixCursor(prefix);
        if(!cursor) return false;
        bool found=false;
        for(;;) {
            DataStream key,value;
            const auto status=cursor->Next(key,value);
            if(status==::wallet::DatabaseCursor::Status::DONE) return found==expected;
            if(status!=::wallet::DatabaseCursor::Status::MORE || !expected) return false;
            KeyType identity;
            CustodyRecord record;
            key >> identity;
            value >> record;
            if(!key.empty() || identity.first!=RECORD_TYPE) return false;
            // The shared envelope binds these public identifiers in its authenticated header.
            if(!std::equal(identity.second.first.begin(),identity.second.first.end(),record.envelope.begin()+4) ||
               !std::equal(identity.second.second.begin(),identity.second.second.end(),record.envelope.begin()+36))
                return false;
            if(genesis && !std::equal(identity.second.first.begin(),identity.second.first.end(),genesis->begin()))
                return false;
            if(scripts) {
                CScript script;
                script << OP_2 << std::vector<unsigned char>(identity.second.second.begin(),identity.second.second.end());
                if(!scripts->insert(script).second) return false;
            }
            found=true;
        }
    } catch(...) { return false; }
}
} // namespace profundus::wallet_native
