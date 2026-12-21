#include "Battle.h"

namespace
{
Dawn::Battle garden;
Dawn::Balance data = Dawn::Defaults;
Dawn::SaveWords saved;
float view[96 + Dawn::EnemyCount * 17 + Dawn::SaveWords{}.size()];
}

extern "C"
{
__attribute__((export_name("hero")))
void hero(int id, float hp, float cooldown, float power, float stagger, float reach,
          float secondary, float special, float ultimate)
{
    if (id >= 0 && id < 3) data[id] = {hp, cooldown, power, stagger, reach, secondary, special, ultimate};
}

__attribute__((export_name("restart")))
void restart() { garden.stats = data; garden.restart(); }

__attribute__((export_name("save")))
int* save() { saved = garden.story.save(); return saved.data(); }

__attribute__((export_name("restore")))
int restore() { return garden.restore(saved); }

__attribute__((export_name("propose")))
int* propose(int count, unsigned seed, int practice)
{
    Dawn::Campaign next = practice ? Dawn::Campaign{} : garden.story;
    if (practice) next.tickets = 10;
    if (!(count == 0 ? next.exchange() : next.recruit(count, seed))) return nullptr;
    saved = next.save();
    return saved.data();
}

__attribute__((export_name("commit")))
int commit() { return garden.story.load(saved); }

__attribute__((export_name("manage")))
int manage(int command, int id)
{
    const int hero = static_cast<int>(garden.current().id);
    if (command == 0) return garden.story.equip(id, hero);
    if (command == 1) return garden.story.upgrade(id);
    if (command == 2) return garden.story.train(hero, id);
    return 0;
}

__attribute__((export_name("button")))
int button(int key)
{
    if (key == 0) { garden.toggleLock(); return 1; }
    if (key >= 1 && key <= 3) return garden.select(key - 1);
    if (key >= 4 && key <= 9) return garden.start(static_cast<Dawn::Action>(key - 3));
    if (key == 10) { garden.release(); return 1; }
    if (key == 11) return garden.interact();
    if (key == 12) return garden.useBun();
    return 0;
}

// Flat numeric snapshots only. Timers, target acquisition and all damage stay in Battle.cpp.
__attribute__((export_name("step")))
float* step(float dt, float x, float y)
{
    auto& b = garden;
    b.move = {x, y};
    b.advance(dt);
    const auto& o = b.oath;
    float* cursor = view + 1;
    auto push = [&cursor](auto... fields) { ((*cursor++ = static_cast<float>(fields)), ...); };
    push(b.player.x, b.player.y, b.facing.x, b.facing.y, b.active, b.locked, b.action,
         b.actionTime, b.duration, b.chain, b.swapTime, b.dodgeTime, b.perfect, b.hurt, b.resets);
    push(o.petals, o.window, o.cooldown, o.shieldTime, o.fireTime, o.fireCenter.x, o.fireCenter.y,
         o.flash, o.finisher, o.count);
    push(b.pulse, b.parry, b.griefTime, b.cursed, b.rallyTime, b.rallyShield, b.power, b.nearest(30));
    push(b.healTime, b.sanctuary.x, b.sanctuary.y, Dawn::CurseCenter.x, Dawn::CurseCenter.y, Dawn::FieldRadius);
    push(Dawn::RestPoint.x, Dawn::RestPoint.y, b.rested, b.restFlash);
    for (int i = 0; i < 4; ++i) push(b.missing(static_cast<Dawn::Bond>(i)));
    for (const auto& m : b.party)
        push(m.id, m.hp, b.maxHp(m.id), m.energy, m.cooldown, m.shield, m.secondary, m.charged);
    push(b.enemies.size());
    for (const auto& e : b.enemies)
        push(e.pos.x, e.pos.y, e.hp, e.maxHp, e.guard, e.maxGuard, e.mark, e.burn, e.broken, e.hitFlash,
             e.kind, e.warning, e.aim.x, e.aim.y, e.reach(), e.golden, e.rightHand);
    push(b.interaction(), b.story.level(), b.curseTime, b.darkZone.x, b.darkZone.y);
    for (int word : b.story.save()) push(word);
    view[0] = static_cast<float>(cursor - view);
    return view;
}
}
