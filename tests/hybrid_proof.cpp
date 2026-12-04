#include "asveru/hybrid_proof.hpp"
#include <cstdlib>
#include <iostream>
using namespace asveru::experimental;
void require(bool b) { if (!b) std::exit(1); }
struct PowFixture final: PowHost {
    mutable int legacy_calls=0, ancestor_calls=0, digest_calls=0;
    bool available=false;
    std::optional<Hash> ancestor(const Hash&,int h) const override {
        ++ancestor_calls; require(h==9); if (!available) return {}; return Hash{};
    }
    bool legacy_scrypt(const Header&,const Hash&,int) const override { ++legacy_calls; return true; }
    bool verify_pow_digest(const Header&,const Hash&,int,const Hash&) const override { ++digest_calls; return true; }
};
struct StakeFixture final: xnuva::pos::Host {
    bool signed_ok=true;
    std::optional<xnuva::pos::StakeOutput> lookup(const Hash&,const Hash&,std::uint32_t) const override {
        return xnuva::pos::StakeOutput{1,2,0x01020304,0};
    }
    bool verify_signature(const xnuva::pos::StakeContext&) const override { return signed_ok; }
    bool verify_target(const xnuva::pos::StakeContext&) const override { return true; }
};
int main() {
    ProofAdapter a; PowFixture p; Header h{}; Hash parent{};
    require(a.pow(p,h,parent,9,{})==ProofResult::legacy_pow);
    require(a.pow(p,h,parent,9,{10,4})==ProofResult::legacy_pow);
    require(a.pow(p,h,parent,10,{10,4})==ProofResult::rejected);
    require(a.pow(p,h,parent,10,{0,4})==ProofResult::rejected);
    require(p.legacy_calls==2 && p.ancestor_calls==1 && p.digest_calls==0);
    // Seed and proof digest plumbing only: not a valid block fixture.
    p.available=true;
    require(a.pow(p,h,parent,10,{10,4})==ProofResult::randomx_pow);
    require(p.digest_calls==1);
    StakeFixture s; xnuva::pos::StakeContext c{};
    c.height=101; c.maturity=100; c.time=c.block_time=0x55667788;
    c.bits=0x207fffff; c.output=0x11223344; c.protocol_v2=false; c.mask=15;
    for(unsigned i=0;i<32;++i) { c.modifier[i]=i; c.txid[i]=255-i; }
    require(a.stake(s,c)==ProofResult::stake);
    s.signed_ok=false; require(a.stake(s,c)==ProofResult::rejected);
    s.signed_ok=true; c.height=100; require(a.stake(s,c)==ProofResult::rejected);
    std::cout << "Hybrid proof routing and rejection checks passed\n";
}
