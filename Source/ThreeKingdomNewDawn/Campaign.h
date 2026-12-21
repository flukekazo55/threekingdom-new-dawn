#pragma once

#include <array>

namespace Dawn
{
// Stable event bits are part of the offline save format. Completing the second
// river objective stays possible after the bridge or even after the chapter.
enum Event : int
{
    Request = 1, Granary = 2, Drum = 4, Bridge = 8, DawnBreak = 16, Chest = 32
};
enum class Interaction { None, Rest, Elder, Rescue, CutRope, Altar, Chest, Shop, Fight };
enum class Camp : int { Start, Peach, Hill };
enum class Gear : int { Swords, Glaive, Spear, Armor, Charm, Count };
constexpr int GearCount = static_cast<int>(Gear::Count);
constexpr int ChapterVersion = 2;
constexpr int TicketSupply = 40;
constexpr int HeroPrize = 10;
using SaveWords = std::array<int, 32 + TicketSupply>;

struct Campaign
{
    int events = 0, defeated = 0, xp = 0, coins = 0, ore = 0, tickets = 0, books = 0, buns = 0;
    Camp camp = Camp::Start;
    // Gear IDs 0..2 are bound to weapon type. Each item has one owner, or -1 in the bag.
    std::array<int, GearCount> owner{{-1,-1,-1,-1,-1}};
    std::array<int, GearCount> rank{};
    std::array<int, 9> lessons{}; // E, Q, R by hero ID, not team position.
    // Loot IDs 0..4 common gear, 5..9 rare gear, 10..12 duplicate officers.
    std::array<int, TicketSupply> history{};
    int draws = 0, stamps = 0, pity = 0;
    bool recruit(int count, unsigned seed);
    bool exchange();
    int copies(int prize) const;
    float equipmentBonus(int item) const;
    bool has(Event flag) const { return (events & flag) != 0; }
    bool riverOpen() const { return has(Granary) || has(Drum); }
    int level() const { return xp >= 900 ? 10 : 1 + xp / 100; }
    bool reward(Event flag);
    bool drop(int enemy);
    bool equip(int item, int hero);
    bool upgrade(int item);
    bool train(int hero, int skill);
    float attack(int hero) const;
    float mitigation(int hero) const;
    float healing(int hero) const;
    float skillBonus(int hero, int skill) const;
    SaveWords save() const;
    bool load(const SaveWords& saved);
};
}
