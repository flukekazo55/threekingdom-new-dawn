#include "Battle.h"

#include <cassert>
#include <cstdio>

using namespace Dawn;

static void interact(Battle& b, Vec where)
{
    b.player = where;
    b.advance(.01);
    assert(b.interact());
}

static void fight(Battle& b, int index)
{
    // Use real melee attacks for each encounter, keeping the harness at striking distance.
    for (int n=0; n<140 && b.enemies[index].alive(); ++n)
    {
        b.player = b.enemies[index].pos - Vec{1.3f,0};
        b.facing = {1,0};
        b.locked = index;
        b.advance(.01);
        if (b.current().energy >= 100) b.start(Action::Ultimate);
        else if (!b.current().cooldown) b.start(Action::Skill);
        else b.start(Action::Normal);
        b.advance(.65);
    }
    b.advance(.65);
    assert(!b.enemies[index].alive());
}

static Battle load(const Battle& b)
{
    Battle fresh;
    assert(fresh.restore(b.story.save()));
    assert(fresh.story.save() == b.story.save());
    return fresh;
}

static void route(bool rescue)
{
    Battle b;
    b.move = {1,0};
    b.advance(4);
    assert(b.player.x == 11 && !b.story.has(Request));
    b.move = {};
    interact(b, Elder);
    assert(!b.interact());
    interact(b, Treasure);
    assert(!b.interact());
    if (rescue)
    {
        b.player = Barn;
        assert(b.interaction() == Interaction::Fight && !b.interact());
        fight(b, 4);
        interact(b, Barn);
    }
    else interact(b, CampDrum);
    b = load(b);
    assert(b.enemies[9].alive() == rescue);
    b.player = Store;
    assert(b.interact() == rescue);
    assert(b.story.riverOpen());
    for (int i : {6,7,8,9}) if (b.enemies[i].alive()) fight(b,i);
    assert(b.story.has(Bridge));
    interact(b, HillRest);
    b = load(b);
    assert((b.player - HillRest).length() == 0);
    assert(!b.enemies[6].alive() && !b.enemies[9].alive());
    fight(b,10);
    interact(b, Altar);
    const auto complete = b.story.save();
    assert(!b.interact() && b.story.save() == complete);
    b = load(b);
    assert(!b.enemies[10].alive() && b.story.has(DawnBreak));
    if (rescue) interact(b, CampDrum);
    else { fight(b,4); interact(b, Barn); }
    b = load(b);
    assert(b.story.has(Drum) && b.story.has(Granary) && b.story.has(DawnBreak));
    assert(b.story.level() == (rescue ? 10 : 9) && b.story.tickets == 40);
    std::puts(rescue ? "PASS rescue first, shop and reinforcements, complete act once, return to camp" :
                      "PASS drum first, no reinforcements, complete act once, return to barn");
}

int main()
{
    route(true);
    route(false);
    Battle boss;
    interact(boss,Elder);
    boss.story.reward(Drum);
    boss.story.reward(Bridge);
    auto& e=boss.enemies[10];
    boss.player={74,0};
    e.hp=400;
    boss.advance(.7);
    assert(e.golden && !e.rightHand && e.warning>0);
    boss.advance(1.3);
    assert(e.rightHand && e.warning>0);
    boss.advance(.6);
    assert(!e.rightHand && boss.cursed);
    assert(boss.start(Action::Secondary));
    boss.advance(.2);
    assert(!boss.cursed);
    std::puts("PASS golden phase, alternating attacks, curse area and cleanse");
    Battle b;
    interact(b,Elder);
    interact(b,Treasure);
    Campaign& c=b.story;
    assert(!c.equip(0,2) && !c.equip(-1,0));
    assert(c.equip(0,0) && c.attack(0)>1.1f);
    assert(c.equip(3,0) && c.equip(3,1) && c.mitigation(0)==0 && c.mitigation(1)>0);
    assert(c.equip(3,1) && c.mitigation(1)==0);
    assert(c.upgrade(0) && !c.upgrade(0));
    c.ore = 10; c.coins = 300; c.books = 2;
    assert(c.upgrade(0) && c.upgrade(0) && !c.upgrade(0));
    assert(c.train(1,0) && c.train(1,0) && !c.train(1,0) && c.skillBonus(1,0)>1.2f);
    auto good = c.save();
    for (int i : {0,1,2,7,9,11,16,25})
    {
        auto bad = good;
        bad[i] = -5;
        assert(!b.restore(bad) && c.save()==good);
    }
    assert(load(b).story.save()==good);
    std::puts("PASS inventory, equipment ownership, resource caps, versioned save validation");
}
