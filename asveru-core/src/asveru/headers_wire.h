// SPDX-License-Identifier: MIT
#ifndef ASVERU_HEADERS_WIRE_H
#define ASVERU_HEADERS_WIRE_H

#include <primitives/block.h>
#include <serialize.h>

// Preserve the historical Hopium HEADERS envelope.
template <typename Stream>
void ReadAsveruHeaderEntry(Stream& stream, CBlockHeader& header)
{
    stream >> header;
    ReadCompactSize(stream); // Transaction count.
    ReadCompactSize(stream); // Block signature size.
}

#endif
