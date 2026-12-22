#include "Campaign.h"

#include <algorithm>
#include <random>

namespace Dawn
{
bool Campaign::reward(Event flag)
{
    if (has(flag)) return false;
    if ((flag == Granary || flag == Drum || flag == Chest) && !has(Request)) return false;
    if (flag == Bridge && !riverOpen()) return false;
    if (flag == DawnBreak && !has(Bridge)) return false;
    events |= flag;
    if (flag == Request) { buns += 2; return true; }
    const bool chapter = flag == DawnBreak;
    xp += chapter ? 200 : 100;
    coins += chapter ? 250 : 80;
    ore += chapter ? 6 : 2;
    tickets += chapter ? 20 : flag == Chest ? 8 : 4;
    books += chapter ? 3 : 1;
    return true;
}

bool Campaign::drop(int enemy)
{
    if (enemy < 4 || enemy > 10 || (defeated & (1 << enemy))) return false;
    defeated |= 1 << enemy;
    xp += 50;
    coins += 30;
    ++ore;
    return true;
}

bool Campaign::equip(int item, int hero)
{
    if (item < 0 || item >= GearCount || hero < 0 || hero >= 3 || !has(Request)) return false;
    if (item < 3 && hero != item) return false;
    owner[item] = owner[item] == hero ? -1 : hero;
    return true;
}

bool Campaign::upgrade(int item)
{
    if (item < 0 || item >= GearCount || rank[item] >= 3 || !has(Request)) return false;
    const int cost = rank[item] + 1;
    if (ore < cost || coins < 25 * cost) return false;
    ore -= cost;
    coins -= cost * 25;
    ++rank[item];
    return true;
}

bool Campaign::train(int hero, int skill)
{
    if (hero < 0 || hero >= 3 || skill < 0 || skill >= 3 || books < 1) return false;
    int& learned = lessons[hero * 3 + skill];
    if (learned == 2) return false;
    ++learned;
    --books;
    return true;
}

int Campaign::copies(int prize) const
{
    return static_cast<int>(std::count(history.begin(), history.begin() + draws, prize));
}

bool Campaign::recruit(int count, unsigned seed)
{
    if ((count != 1 && count != 10) || tickets < count || draws + count > TicketSupply) return false;
    std::minstd_rand random(seed);
    std::uniform_int_distribution<int> percent(0,99), gear(0,4), officer(0,2);
    tickets -= count;
    for (int n = 0; n < count; ++n)
    {
        const int roll = percent(random);
        if (pity == 29 || roll >= 97)
        {
            history[draws++] = HeroPrize + officer(random);
            stamps += 10;
            pity = 0;
        }
        else
        {
            history[draws++] = gear(random) + (roll < 80 ? 0 : GearCount);
            ++pity;
        }
    }
    return true;
}

bool Campaign::exchange()
{
    if (stamps < 10) return false;
    stamps -= 10;
    ++books;
    return true;
}

float Campaign::equipmentBonus(int item) const
{
    // The bag retains every copy. Use the best rarity available for this equipment type.
    return .05f * rank[item] + (copies(item + GearCount) ? .10f : copies(item) ? .03f : 0);
}

float Campaign::attack(int hero) const
{
    return 1 + .06f * (level() - 1) + (owner[hero] == hero ? .10f + equipmentBonus(hero) : 0);
}
float Campaign::mitigation(int hero) const { return owner[3] == hero ? .10f + equipmentBonus(3) : 0; }
float Campaign::healing(int hero) const { return owner[4] == hero ? 1.15f + equipmentBonus(4) : 1; }
float Campaign::skillBonus(int hero, int skill) const { return 1 + .15f * lessons[hero * 3 + skill]; }

SaveWords Campaign::save() const
{
    SaveWords out{ChapterVersion, events, defeated, xp, coins, ore, tickets, books, buns, static_cast<int>(camp)};
    std::copy(owner.begin(), owner.end(), out.begin() + 10);
    std::copy(rank.begin(), rank.end(), out.begin() + 15);
    std::copy(lessons.begin(), lessons.end(), out.begin() + 20);
    out[29] = draws;
    out[30] = stamps;
    out[31] = pity;
    std::copy(history.begin(), history.end(), out.begin()+32);
    return out;
}

bool Campaign::load(const SaveWords& saved)
{
    if ((saved[0] != ChapterVersion && saved[0] != 1) || saved[1] < 0 || saved[1] > 63 || (saved[2] & ~0x7f0) ||
        saved[9] < 0 || saved[9] > 2) return false;
    Campaign next;
    next.events = saved[1];
    next.defeated = saved[2];
    if ((!next.has(Request) && (next.events || next.defeated)) || (next.has(Bridge) && !next.riverOpen()) ||
        ((next.has(DawnBreak) || saved[9] == 2) && !next.has(Bridge))) return false;
    for (int i = 3; i <= 8; ++i) if (saved[i] < 0 || saved[i] > 1000000) return false;
    next.xp = saved[3]; next.coins = saved[4]; next.ore = saved[5];
    next.tickets = saved[6]; next.books = saved[7]; next.buns = saved[8];
    next.camp = static_cast<Camp>(saved[9]);
    for (int i = 0; i < GearCount; ++i)
    {
        int id = saved[10+i], grade = saved[15+i];
        if (id < -1 || id > 2 || (i < 3 && id >= 0 && id != i) || grade < 0 || grade > 3) return false;
        next.owner[i] = id;
        next.rank[i] = grade;
    }
    for (int i = 0; i < 9; ++i)
    {
        if (saved[20+i] < 0 || saved[20+i] > 2) return false;
        next.lessons[i] = saved[20+i];
    }
    if (saved[0] == ChapterVersion)
    {
        if (saved[29] < 0 || saved[29] > TicketSupply || saved[29] + next.tickets > TicketSupply) return false;
        next.draws = saved[29];
        int earned = 0;
        for (int i = 0; i < next.draws; ++i)
        {
            int prize = saved[32 + i];
            if (prize < 0 || prize > HeroPrize + 2) return false;
            next.history[i] = prize;
            if (prize >= HeroPrize) { next.pity = 0; earned += 10; }
            else if (++next.pity > 29) return false;
        }
        if (saved[30] < 0 || saved[30] > earned || saved[30] % 10 || saved[31] != next.pity) return false;
        next.stamps = saved[30];
    }
    *this = next;
    return true;
}
}
