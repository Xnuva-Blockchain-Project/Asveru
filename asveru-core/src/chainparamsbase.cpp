// Asveru Profundus: preserve historical Hopium chain identity and RPC defaults.

#include <chainparamsbase.h>
#include <common/args.h>
#include <util/chaintype.h>

#include <cassert>
#include <memory>
#include <stdexcept>

void SetupChainParamsBaseOptions(ArgsManager& argsman)
{
    argsman.AddArg("-chain=<chain>",
                   "Select Asveru chain: main, test or regtest.",
                   ArgsManager::ALLOW_ANY, OptionsCategory::CHAINPARAMS);
}

static std::unique_ptr<CBaseChainParams> globalChainBaseParams;

const CBaseChainParams& BaseParams()
{
    assert(globalChainBaseParams);
    return *globalChainBaseParams;
}

std::unique_ptr<CBaseChainParams> CreateBaseChainParams(const ChainType chain)
{
    if (chain == ChainType::MAIN) {
        return std::make_unique<CBaseChainParams>("", 22535);
    }
    if (chain == ChainType::TESTNET) {
        return std::make_unique<CBaseChainParams>("testnet", 32535);
    }
    if (chain == ChainType::REGTEST) {
        return std::make_unique<CBaseChainParams>("regtest", 35715);
    }
    throw std::runtime_error("Unsupported Asveru network");
}

void SelectBaseParams(const ChainType chain)
{
    globalChainBaseParams = CreateBaseChainParams(chain);
    gArgs.SelectConfigNetwork(ChainTypeToString(chain));
}
