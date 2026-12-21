#include "Battle.h"

#include <cassert>
#include <cmath>
#include <cstdio>

using namespace Dawn;

static bool near(float a, float b) { return std::abs(a - b) < .002f; }
static void skill(Battle& b, int slot)
{
    if (b.active != slot) assert(b.select(slot));
    assert(b.start(Action::Skill));
    b.advance(.25f);
}

static Battle finish(int first, int second, int last)
{
    Battle b;
    b.toggleLock();
    skill(b, first);
    b.advance(1);
    skill(b, second);
    b.advance(1);
    skill(b, last);
    assert(b.oath.count == 1 && b.oath.cooldown > 29 && b.oath.window == 0 && !b.oath.petals);
    assert(b.oath.finisher == b.party[last].id);
    for (const Member& ally : b.party)
        assert(ally.energy == (first == 0 && second == 1 && ally.id == Hero::LiuBei ? 25 : 15));
    return b;
}

int main()
{
    for (int fps : {30, 60, 90, 120, 144, 240})
    {
        Battle timing;
        timing.oath.cooldown = 30;
        timing.start(Action::Skill);
        for (int i = 0; i < fps * 6; ++i) timing.advance(1.f / fps);
        assert(timing.current().cooldown == 0);
        for (int i = 0; i < fps * 24; ++i) timing.advance(1.f / fps);
        assert(timing.oath.cooldown == 0);
    }
    std::puts("PASS frame-rate independent 6 and 30 second cooldowns");
    Battle dragon = finish(0, 2, 1);
    assert(near(dragon.enemies[0].guard, 51.5f)); // 200 - 10 - 16 - 18 * 1.25 - 100
    dragon.advance(6);
    assert(near(dragon.enemies[0].guard, 51.5f) && dragon.oath.count == 1);
    skill(dragon, 0);
    assert(!dragon.oath.petals && dragon.oath.count == 1);
    dragon.advance(24);
    skill(dragon, 2);
    assert(dragon.oath.has(Hero::ZhangFei));
    Battle shield = finish(2, 1, 0);
    for (const Member& ally : shield.party) assert(ally.shield == .2f * shield.info(ally.id).maxHp);
    shield.advance(8);
    for (const Member& ally : shield.party) assert(ally.shield == 0);
    Battle flame = finish(0, 1, 2);
    assert(near(flame.oath.fireTime, 3.99f));
    flame.enemies[1].pos = flame.oath.fireCenter + Vec{0, 2};
    flame.advance(.3f);
    assert((flame.oath.fireCenter - flame.enemies[1].pos).length() < 1.3f);
    flame.advance(4);
    assert(flame.oath.fireTime == 0);
    std::puts("PASS finishers, single 100 guard cut, shared cooldown, shield and pull expiry");

    Battle miss;
    miss.facing = {-1, 0};
    skill(miss, 0);
    assert(!miss.oath.petals && miss.current().energy == 0 && miss.current().cooldown > 5);
    Battle repeat;
    skill(repeat, 0);
    repeat.advance(6);
    skill(repeat, 0);
    assert(repeat.oath.petals == 1 && repeat.oath.window < 1.8f);
    skill(repeat, 2);
    repeat.advance(1.6f);
    skill(repeat, 1);
    assert(repeat.oath.count == 0 && repeat.oath.petals == 2);
    Battle leaving;
    skill(leaving, 0);
    leaving.player = {-10, -10};
    leaving.advance(.1f);
    assert(!leaving.oath.petals);
    Battle mixed(Defaults, {Hero::ZhangFei, Hero::LiuBei, Hero::GuanYu});
    skill(mixed, 0);
    assert(mixed.oath.has(Hero::ZhangFei));
    mixed.setTeam({Hero::GuanYu, Hero::LiuBei, Hero::GuanYu});
    assert(!mixed.oath.petals);
    skill(mixed, 1);
    assert(!mixed.oath.petals);
    std::puts("PASS whiff, duplicate, timeout, disengage, reordered and incomplete roster");

    Battle b;
    b.advance(40);
    assert(b.enemies[0].hp == 1000 && b.current().energy == 0 && b.current().hp == 100);
    assert(!b.select(-1) && !b.select(0) && !b.select(3) && b.swapTime == 0);
    b.current().hp = 53;
    b.toggleLock();
    skill(b, 0);
    assert(b.select(1) && b.locked == 0 && b.player.length() == 0);
    assert(!b.select(0) && b.current().hp == 120);
    b.advance(1.25f);
    assert(b.select(0) && b.current().hp == 53 && near(b.current().cooldown, 4.5f));
    assert(!b.start(Action::Skill) && b.current().energy == 15);
    Battle cancel;
    assert(cancel.start(Action::Skill));
    cancel.advance(.15f);
    assert(cancel.select(1));
    cancel.advance(1);
    assert(cancel.start(Action::Normal));
    cancel.advance(.05f);
    assert(cancel.start(Action::Dodge));
    cancel.advance(1);
    assert(cancel.enemies[0].hp == 1000 && cancel.party[0].energy == 0 && !cancel.oath.petals);
    std::puts("PASS idle, shared swap timer, retained lock, HP and cooldown, cancelled attacks");

    Battle normal;
    for (int i = 1; i <= 3; ++i)
    {
        assert(normal.start(Action::Normal) && normal.chain == i);
        normal.advance(.6f);
    }
    assert(normal.current().energy == 15 && normal.enemies[0].hp == 956);
    normal.advance(1);
    assert(normal.start(Action::Normal) && normal.chain == 1);
    Battle multi;
    multi.enemies[1].pos = {2, .4f};
    multi.enemies[0].guard = 10;
    skill(multi, 0);
    assert(multi.current().energy == 15 && multi.enemies[1].hp == 158);
    assert(multi.enemies[0].broken > 0);
    multi.advance(.45f);
    assert(multi.start(Action::Normal));
    multi.advance(.2f);
    assert(multi.enemies[0].hp == 963);
    multi.advance(3);
    assert(multi.enemies[0].guard == 200 && multi.enemies[0].broken == 0);
    std::puts("PASS manual chain, single energy credit for two targets and 25% vulnerability");

    Battle dodge;
    dodge.enemies[1].pos = {1.8f, 0};
    dodge.advance(.68f);
    assert(dodge.enemies[1].warning > 0 && dodge.start(Action::Dodge));
    dodge.advance(.16f);
    assert(dodge.perfect > 0 && dodge.current().energy == 10 && dodge.current().hp == 100);
    Battle down;
    down.enemies[1].pos = {1.8f, 0};
    down.party[0].hp = down.party[2].hp = 10;
    down.party[1].hp = 0;
    down.advance(1);
    assert(down.active == 2 && !down.select(1));
    down.advance(2.5f);
    assert(down.resets == 1 && down.current().hp == 100 && down.player.length() == 0);
    std::puts("PASS spear telegraph, perfect dodge, KO skip, party reset");
}
