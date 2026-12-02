// SPDX-License-Identifier: MIT
#include <consensus/amount_decimal.h>
#include <cassert>
#include <limits>
using namespace xnuva::amount;
int main()
{
    assert(FormatDecimal(0,8,2) == "0.00");
    assert(FormatDecimal(-1,8,2) == "-0.00000001");
    assert(FormatDecimal(1234567890000,8,2) == "12345.6789");
    assert(FormatDecimal(std::numeric_limits<AtomicAmount>::min(),8,2) == "-92233720368.54775808");
    assert(FormatDecimal(std::numeric_limits<AtomicAmount>::max(),8,2) == "92233720368.54775807");
    assert(FormatDecimal(1200,3,1) == "1.2");
    assert(FormatDecimal(-12,0,0) == "-12");
    constexpr AtomicAmount limit = 420000000000000;
    assert(ParseDecimal(".",8,limit,10,true) == 0);
    assert(!ParseDecimal(".",8,limit,10,false));
    assert(ParseDecimal("4200000.00",8,limit,10,true) == limit);
    assert(!ParseDecimal("4200000.00000001",8,limit,10,true));
    assert(ParseDecimal(".6789",8,limit,10,true) == 67890000);
    assert(!ParseDecimal("0.000000001",8,limit,10,true));
    assert(!ParseDecimal("00000000000",8,limit,10,true));
    assert(!ParseDecimal("-1",8,limit,10,true));
    assert(!ParseDecimal("1 2",8,limit,10,true));
    assert(!ParseDecimal(std::string_view("1\0",2),8,limit,10,true));
    assert(ParseDecimal("1.234",3,2000,4,false) == 1234);
    assert(!ParseDecimal("2.001",3,2000,4,false));
    assert(ParseDecimal("9223372036854775807",0,std::numeric_limits<AtomicAmount>::max(),19,false)
        == std::numeric_limits<AtomicAmount>::max());
    assert(!ParseDecimal("9223372036854775808",0,std::numeric_limits<AtomicAmount>::max(),19,false));
}
