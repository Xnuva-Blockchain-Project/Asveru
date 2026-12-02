// SPDX-License-Identifier: MIT
#include <consensus/merkle_path.h>
#include <consensus/merkle_reduction.h>
#include <cassert>
#include <cstdint>
#include <vector>
using Digest = std::uint64_t;
constexpr Digest Pair(Digest a, Digest b) { return a*101+b*17+1; }
int main()
{
    using namespace xnuva::merkle;
    const auto reduce=[](std::vector<Digest>& level) {
        for (std::size_t i=0;i<level.size()/2;++i)
            level[i]=Pair(level[2*i],level[2*i+1]);
    };
    std::vector<Digest> path;
    for (std::uint32_t n=1;n<=129;++n) {
        std::vector<Digest> leaves(n);
        for(std::uint32_t i=0;i<n;++i) leaves[i]=i+1;
        const auto root=ReduceRoot(leaves,nullptr,reduce);
        for(std::uint32_t i=0;i<n;++i) {
            ComputePath(leaves,i,path,Pair);
            assert(ReconstructRoot<Digest>(leaves[i],i,n,path,Pair)==root);
            // Independently obtain the branch from a level-by-level tree.
            auto level=leaves;
            auto position=i;
            std::vector<Digest> expected;
            while(level.size()>1) {
                if(level.size()&1) level.push_back(level.back());
                expected.push_back(level[position^1U]);
                reduce(level);
                level.resize(level.size()/2);
                position>>=1;
            }
            assert(path==expected);
            path.push_back(0);
            assert(!ReconstructRoot<Digest>(leaves[i],i,n,path,Pair));
        }
        ComputePath(leaves,n,path,Pair);
        assert(path.empty());
    }
    const std::vector<Digest> leaves{1,2,3};
    ComputePath(leaves,2,path,Pair);
    assert(path.size()==2 && path[0]==3);
    path[0]=4;
    assert(!ReconstructRoot<Digest>(3,2,3,path,Pair));
    path.clear();
    assert(!ReconstructRoot<Digest>(3,2,3,path,Pair));
    assert(!ReconstructRoot<Digest>(3,0,0,path,Pair));
    assert(!ReconstructRoot<Digest>(3,1,1,path,Pair));
    ComputePath(std::vector<Digest>{},0,path,Pair);
    assert(path.empty());
}
