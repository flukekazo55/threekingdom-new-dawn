#include "Campaign.h"

#include <cassert>
#include <cstdio>

using namespace Dawn;

int main()
{
    Campaign bag;
    bag.tickets = 9;
    const auto before = bag.save();
    assert(!bag.recruit(10, 1) && !bag.recruit(-1, 1) && !bag.recruit(2, 1));
    assert(!bag.exchange() && bag.save() == before);
    bag.tickets = TicketSupply;
    // Build a valid run of 25 non-officers, then choose a reproducible batch without
    // a natural officer before or after the guaranteed fifth pull.
    for (unsigned seed = 1; bag.draws < 25; ++seed)
    {
        auto attempt = bag;
        assert(attempt.recruit(1,seed));
        if (attempt.pity) bag = attempt;
    }
    const Campaign original = bag;
    unsigned selected = 0;
    for (unsigned seed = 1; seed < 500; ++seed)
    {
        auto attempt = bag;
        assert(attempt.recruit(10,seed));
        if (attempt.stamps == 10 && attempt.pity == 5)
        {
            selected = seed;
            bag = attempt;
            break;
        }
    }
    assert(selected && bag.history[29] >= HeroPrize && bag.tickets == 5 && bag.draws == 35);
    Campaign repeat = original;
    assert(repeat.recruit(10,selected) && repeat.save() == bag.save());
    assert(original.draws == 25 && original.tickets == 15);
    assert(bag.exchange() && !bag.exchange() && bag.books == 1 && bag.stamps == 0);
    Campaign loaded;
    assert(loaded.load(bag.save()) && loaded.load(bag.save()));
    assert(loaded.save() == bag.save());
    auto bad = bag.save();
    bad[29] = 44;
    assert(!loaded.load(bad));
    bad = bag.save();
    bad[31] = 1;
    assert(!loaded.load(bad));
    bad = bag.save();
    bad[61] = 2;
    assert(!loaded.load(bad) && loaded.save() == bag.save());
    std::puts("PASS tickets, guaranteed 30th mid-batch, duplicate exchange, seed isolation, save replay and tamper checks");
}
