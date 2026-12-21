#include "Battle.h"

#include <cassert>
#include <cmath>
#include <cstdio>

using namespace Dawn;
static bool near(float v, float expected) { return std::abs(v - expected) < .02f; }

static Battle arena(int slot, Roster roster = Brothers)
{
    Battle b(Defaults, roster);
    b.active = slot;
    for (int i = 1; i < EnemyCount; ++i) b.enemies[i].hp = 0;
    return b;
}

// Prime one incoming hit without changing any of the combat or defensive rules.
static void incoming(Battle& b, Vec position = {1.7f, 0})
{
    Enemy& e = b.enemies[1];
    e.pos = b.player + position;
    e.hp = e.maxHp;
    e.guard = e.maxGuard;
    e.broken = 0;
    e.warning = .1;
    e.aim = (b.player - e.pos).unit();
    b.advance(.12);
    e.hp = 0;
}

static void specialAttacks()
{
    Battle liu = arena(0);
    liu.enemies[2].hp = 100;
    liu.enemies[2].pos = {5, .8f};
    assert(liu.start(Action::Special));
    liu.advance(.24);
    assert(liu.enemies[0].hp == 976 && liu.enemies[2].hp == 76);
    assert(liu.player.x < -1 && liu.current().energy == 10);
    Battle guan = arena(1);
    guan.enemies[0].pos = {4, 0};
    assert(guan.start(Action::Special));
    guan.release();
    guan.advance(.6);
    assert(guan.current().energy == 0 && guan.enemies[0].guard == 200);
    assert(guan.start(Action::Special));
    guan.advance(1.3);
    guan.release();
    assert(guan.current().energy == 10 && near(guan.enemies[0].guard, 160));
    Battle cancel = arena(1);
    assert(cancel.start(Action::Special));
    cancel.advance(.7);
    assert(cancel.select(0));
    cancel.release();
    cancel.advance(1);
    assert(cancel.enemies[0].hp == 1000);
    Battle parry = arena(1);
    assert(parry.start(Action::Secondary));
    incoming(parry, {-1.6f, 0});
    assert(!parry.current().charged && parry.current().hp == 100);
    parry.advance(10);
    assert(parry.start(Action::Secondary));
    incoming(parry);
    assert(parry.current().charged && parry.current().hp == 100);
    assert(parry.start(Action::Special));
    parry.advance(.25);
    assert(!parry.current().charged && parry.enemies[0].guard == 160);
    std::puts("PASS piercing retreat, tap/hold/interrupt, frontal parry and immediate crescent");
}

static void bonds()
{
    for (int absent = 0; absent < 3; ++absent)
    {
        Roster roster = Brothers;
        roster[absent] = roster[(absent + 1) % 3];
        Battle b(Defaults, roster);
        for (int i = 0; i < 4; ++i)
            assert(b.missing(static_cast<Bond>(i)) == (BondMembers[i] & bit(Brothers[absent])));
        assert(!b.bonded(Bond::Oath));
    }
    Battle b = arena(2, {Hero::GuanYu, Hero::ZhangFei, Hero::LiuBei});
    b.enemies[1].hp = 180;
    b.enemies[1].pos = {2.2f, .3f};
    assert(b.start(Action::Skill));
    b.advance(.26);
    assert(b.select(0));
    b.current().hp = 70;
    assert(b.start(Action::Normal));
    b.advance(.2);
    assert(b.current().hp == 94 && b.party[2].energy == 25 && b.current().energy == 5);
    assert(!b.enemies[0].mark && !b.enemies[1].mark);
    Battle counter = arena(2);
    counter.party[0].hp = 0;
    counter.party[1].hp = 36;
    counter.current().hp = 40;
    assert(counter.start(Action::Special));
    incoming(counter);
    assert(counter.current().hp == 47 && counter.current().energy == 10 && counter.griefTime > 9);
    assert(counter.enemies[1].guard == 32);
    counter.advance(.4);
    assert(counter.start(Action::Special));
    incoming(counter);
    assert(counter.current().hp == 47 && counter.party[1].hp == 36);
    Battle solo = arena(2, {Hero::GuanYu, Hero::GuanYu, Hero::ZhangFei});
    solo.current().hp = 55;
    assert(solo.start(Action::Special));
    incoming(solo);
    assert(solo.current().hp == 55 && !solo.griefTime);
    Battle noFireBond = arena(1, {Hero::LiuBei, Hero::GuanYu, Hero::LiuBei});
    noFireBond.enemies[0].burn = 4;
    assert(noFireBond.start(Action::Normal));
    noFireBond.advance(.2);
    assert(noFireBond.enemies[0].guard == 194);
    std::puts("PASS missing members, slot independence, one refund per mark cast, lowest ratio and 10s cooldown");
}

static void fields()
{
    Battle wind = arena(1);
    wind.enemies[0].burn = 5;
    for (int i : {1, 2})
    {
        wind.enemies[i].hp = 100;
        wind.enemies[i].pos = {2.3f, 2.6f * i};
    }
    assert(wind.start(Action::Ultimate) == false);
    wind.current().energy = 100;
    assert(wind.start(Action::Ultimate));
    wind.advance(.95);
    assert(wind.enemies[0].guard == 137.5f && wind.enemies[1].burn > 3.9 && !wind.enemies[2].burn);
    Battle light = arena(0);
    light.player = CurseCenter;
    light.advance(.05);
    assert(light.cursed && light.start(Action::Secondary));
    light.advance(.2);
    assert(!light.cursed && light.healTime > 5);
    assert(light.select(1));
    light.current().hp = 40;
    light.advance(1);
    assert(near(light.current().hp, 48) && !light.cursed);
    light.advance(5.2);
    assert(light.cursed && !light.healTime && light.select(0));
    assert(!light.start(Action::Secondary));
    light.advance(8);
    assert(light.start(Action::Secondary));
    Battle shout = arena(2);
    assert(shout.start(Action::Secondary));
    shout.advance(.25);
    assert(shout.enemies[0].guard == 170 && shout.select(0));
    incoming(shout);
    assert(shout.current().hp == 100 && shout.rallyShield == 10);
    shout.advance(5);
    assert(!shout.rallyShield);
    Battle boss = arena(2);
    Enemy& e = boss.enemies[0];
    e.kind = EnemyKind::Boss;
    e.broken = 3; // Suppress normal pursuit, leaving the two forced-movement effects under test.
    e.pos = {3.5f, 0};
    assert(boss.start(Action::Skill));
    boss.advance(.3);
    assert(e.pos.x == 3.5f && e.burn > 0);
    boss.oath.fireCenter = {2.5f, 0};
    boss.oath.fireTime = 4;
    const float before = e.hp;
    boss.advance(.5);
    assert(e.pos.x == 3.5f && near(before - e.hp, 7.5f));
    std::puts("PASS wind spreads once, light cleanses after swap, rally shield, boss immunity and fire damage");
}

static void ultimates()
{
    Battle liu = arena(0);
    liu.current().energy = 99;
    assert(!liu.start(Action::Ultimate) && liu.current().energy == 99);
    liu.current().energy = 100;
    liu.party[1].hp = 10;
    liu.party[2].hp = 0;
    assert(liu.start(Action::Ultimate));
    liu.advance(1);
    assert(liu.party[1].hp == 46 && !liu.party[2].hp && liu.enemies[0].hp == 928 && !liu.current().energy);
    Battle guan = arena(1);
    guan.current().energy = 100;
    guan.enemies[0].broken = 3;
    assert(guan.start(Action::Ultimate));
    guan.advance(1);
    assert(guan.enemies[0].hp == 750);
    Battle zhang = arena(2);
    zhang.current().energy = 100;
    assert(zhang.start(Action::Ultimate));
    zhang.advance(.7);
    assert(zhang.enemies[0].guard == 164 && !zhang.enemies[0].burn);
    zhang.advance(.3);
    assert(zhang.enemies[0].guard == 109 && zhang.enemies[0].burn > 4.8);
    Battle interrupted = arena(2);
    interrupted.current().energy = 100;
    assert(interrupted.start(Action::Ultimate));
    interrupted.advance(.32);
    assert(interrupted.select(1));
    interrupted.advance(2);
    assert(interrupted.enemies[0].hp == 966);
    std::puts("PASS all ultimates, cost, no resurrection, separate impacts and interrupt");
}

static void encounter()
{
    Battle b;
    assert(!b.rest());
    b.player = RestPoint;
    assert(b.rest());
    b.player = {0, 0};
    for (auto& member : b.party) member.hp = 0;
    b.current().hp = 1;
    b.enemies[0].guard = 1;
    b.enemies[1].pos = {1.75f, 0};
    b.advance(1);
    assert(b.resets == 1 && b.rested && (b.player - RestPoint).length() == 0);
    assert(b.enemies[0].guard == 200 && b.current().hp == 100);
    Battle arrow;
    arrow.player = {5, 4};
    arrow.enemies[1].hp = 0;
    arrow.advance(.5);
    assert(arrow.enemies[2].warning > 0);
    arrow.player.y -= 2;
    arrow.advance(.6);
    assert(arrow.current().hp == 100);
    arrow.advance(3);
    assert(arrow.current().hp == 86);
    std::puts("PASS checkpoint, encounter restart, archer warning and sidestep");
}

int main()
{
    specialAttacks();
    bonds();
    fields();
    ultimates();
    encounter();
}
