// TAO Revival subsidy adapter for Bitcoin Core 31.1.
// UNTESTED / DO NOT RELEASE.

#include <tao/subsidy.h>
#include <aurzola/monetary_policy.h>
#include <consensus/params.h>

namespace tao {

CAmount GetBlockSubsidy(const int height, const Consensus::Params& params)
{
    return aurzola::monetary::BlockSubsidy(
        height,
        params.nSubsidyHalvingInterval,
        params.nRecoveryActivationHeight);
}

} // namespace tao
