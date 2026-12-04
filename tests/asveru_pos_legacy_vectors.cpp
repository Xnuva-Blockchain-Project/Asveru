// SPDX-License-Identifier: MIT
// Derived from the preserved Hopium pos.cpp and chainparams.cpp.
// Synthetic vectors, not historical mainnet replay evidence.
#include <xnuva/pos.hpp>
#include <cstdlib>
#include <iostream>
#include <string>
using namespace xnuva::pos;
template<class T> std::string hex(const T& bytes) {
  const char* digits = "0123456789abcdef";
  std::string s;
  for (auto b : bytes) { s += digits[b >> 4]; s += digits[b & 15]; }
  return s;
}
void require(bool b, const char* name) {
  if (!b) { std::cerr << "FAIL: " << name << '\n'; std::exit(1); }
  std::cout << "PASS: " << name << '\n';
}
int main() {
  Kernel k{};
  for (unsigned i=0; i<32; ++i) { k.modifier[i]=i; k.txid[i]=255-i; }
  k.origin_time=0x01020304; k.index=0x11223344; k.time=0x55667788;
  require(hex(serialize(k))=="000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f04030201fffefdfcfbfaf9f8f7f6f5f4f3f2f1f0efeeedecebeae9e8e7e6e5e4e3e2e1e04433221188776655","legacy kernel byte order");
  require(hex(digest(k))=="f7e7e06c884235440bb9f30d2042f7171eaba68653779c750398b9b9845ecca8","independent SHA256d vector");
  require(hex(modifier(k.txid,k.modifier))=="6ed022661b6c15c6dd5f9dbf097f2a9eb40f497167f996b6efecb1fe6b6c0466","stake modifier digest");
  require(modifier(k.txid,std::nullopt)==Hash{},"genesis modifier");
  require(!legacy_kernel(k,0x207fffff,1),"weighted target reject");
  require(legacy_kernel(k,0x207fffff,2),"weighted target accept");
  require(!legacy_kernel(k,0x207fffff,3),"historical 256-bit wrap");
  require(!legacy_kernel(k,0x207fffff,0),"zero weight rejected");
  k.time=k.origin_time-1;
  require(!legacy_kernel(k,0x207fffff,2),"origin timestamp violation");
  require(timestamp(17,17,false,15) && !timestamp(17,17,true,15),"protocol timestamp boundary");
  require(timestamp(32,32,true,15) && !timestamp(32,48,true,15),"aligned timestamp and equality");
  const auto p=mainnet(Coin::Asveru);
  require(p.spacing==120 && p.timespan==3600 && p.maturity==100 && p.endpoint==100000000 && p.mask==15,"mainnet parameter parity");
  require(p.v1fix==1739371451 && p.v2==1739371452 && p.v3==1739371453 && p.v31==4102437600LL,"historical protocol timestamps");
  constexpr std::int64_t cap=110000000LL*100000000;
  require(asveru_cap(cap-1,500000000)==1 && asveru_cap(cap,1)==0,"prospective issuance boundary");
  require(!asveru_cap(cap+1,0) && !asveru_cap(-1,1) && !asveru_cap(0,-1),"invalid issuance state");
}
