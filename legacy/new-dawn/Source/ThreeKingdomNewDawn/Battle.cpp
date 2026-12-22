#include "Battle.h"

#include <algorithm>
#include <cmath>

namespace Dawn
{
namespace
{
void tick(double& timer, float dt) { timer = timer <= dt + 0.00001f ? 0 : timer - dt; }
void charge(Member& member, float amount) { member.energy = std::min(100.f, member.energy + amount); }
}

float Vec::length() const { return std::sqrt(dot(*this)); }
Vec Vec::unit() const
{
    const float norm = length();
    return norm > .0001f ? *this * (1 / norm) : Vec{};
}

Battle::Battle(Balance data, Roster team) : stats(data) { setTeam(team); }

void Battle::setTeam(Roster team)
{
    cancel();
    oath = {};
    swapTime = griefTime = healTime = rallyTime = 0;
    rallyShield = 0;
    active = 0;
    for (int i = 0; i < 3; ++i) party[i] = {team[i], info(team[i]).maxHp};
}

unsigned Battle::missing(Bond bond) const
{
    unsigned required = BondMembers[static_cast<unsigned>(bond)];
    for (const auto& m : party) required &= ~bit(m.id);
    return required;
}

int Battle::nearest(float range) const
{
    int result = -1;
    for (int i = 0; i < EnemyCount; ++i)
    {
        const float distance = (enemies[i].pos - player).length();
        if (enemies[i].alive() && distance < range) { result = i; range = distance; }
    }
    return result;
}

void Battle::toggleLock()
{
    locked = locked >= 0 ? -1 : nearest(12);
    if (locked < 0) return;
    const Vec delta = enemies[locked].pos - player;
    if (delta.length() > .01f) facing = delta.unit();
}

bool Battle::rest()
{
    const bool hill = story.has(Bridge) && (player - HillRest).length() <= 1.6f;
    if ((!hill && (player - RestPoint).length() > 1.6f) || !canWalk()) return false;
    for (const Enemy& e : enemies)
        if (e.alive() && e.kind != EnemyKind::Dummy && (e.warning || (e.pos - player).length() < 5)) return false;
    rested = true;
    story.camp = hill ? Camp::Hill : Camp::Peach;
    checkpoint = hill ? HillRest : RestPoint;
    restFlash = 1.5;
    for (auto& m : party) m.hp = maxHp(m.id);
    oath.clear();
    return true;
}

void Battle::confine()
{
    const float end = !story.has(Request) ? 11.f : !story.riverOpen() ? 40.f : !story.has(Bridge) ? 56.f : 83.f;
    player.x = std::clamp(player.x, -GardenLimit, end);
    const float edge = player.x >= 42 && player.x <= 55 ? 2.65f : player.x < 12 ? GardenLimit : 14.f;
    player.y = std::clamp(player.y, -edge, edge);
}

Interaction Battle::interaction() const
{
    auto near = [this](Vec p) { return (player - p).length() <= 2.25f; };
    if ((player - RestPoint).length() <= 1.6f || (story.has(Bridge) && (player - HillRest).length() <= 1.6f))
        return Interaction::Rest;
    if (!story.has(Request) && near(Elder)) return Interaction::Elder;
    if (story.has(Granary) && near(Store)) return Interaction::Shop;
    if (!story.has(Chest) && near(Treasure)) return Interaction::Chest;
    if (!story.has(Granary) && near(Barn)) return enemies[4].alive() ? Interaction::Fight : Interaction::Rescue;
    if (!story.has(Drum) && near(CampDrum)) return Interaction::CutRope;
    if (!story.has(DawnBreak) && near(Altar)) return enemies[10].alive() ? Interaction::Fight : Interaction::Altar;
    return Interaction::None;
}

bool Battle::interact()
{
    if (!canWalk()) return false;
    switch (interaction())
    {
    case Interaction::Rest: return rest();
    case Interaction::Elder:
        story.reward(Request);
        spawnEncounter();
        return true;
    case Interaction::Rescue: return story.reward(Granary);
    case Interaction::CutRope:
        enemies[9].hp = 0;
        return story.reward(Drum);
    case Interaction::Chest: return story.reward(Chest);
    case Interaction::Altar: return story.reward(DawnBreak);
    case Interaction::Shop:
        if (story.coins < 10) return false;
        story.coins -= 10;
        ++story.buns;
        return true;
    default: return false;
    }
}

bool Battle::useBun()
{
    if (!story.buns || current().hp >= maxHp(current().id)) return false;
    --story.buns;
    heal(current(), 45);
    return true;
}

void Battle::spawnEncounter()
{
    if (!story.has(Request)) return;
    for (int i = 4; i < EnemyCount; ++i)
    {
        const bool cleared = (i == 4 && story.has(Granary)) || (i == 5 && story.has(Drum)) ||
            (i >= 6 && i <= 9 && story.has(Bridge)) || (i == 9 && story.has(Drum)) ||
            (i == 10 && story.has(DawnBreak));
        enemies[i].hp = cleared ? 0 : enemies[i].maxHp;
    }
}

void Battle::updateStory()
{
    if (!story.has(Request)) return;
    for (int i = 4; i < EnemyCount; ++i)
    {
        if (enemies[i].alive() || (i == 9 && story.has(Drum)) || (i == 5 && story.has(Drum))) continue;
        story.drop(i);
    }
    if (story.riverOpen() && !story.has(Bridge) && !enemies[6].alive() && !enemies[7].alive() &&
        !enemies[8].alive() && !enemies[9].alive()) story.reward(Bridge);
}

void Battle::resetEncounter()
{
    Battle fresh(stats, {party[0].id, party[1].id, party[2].id});
    fresh.story = story;
    fresh.spawnEncounter();
    fresh.rested = story.camp != Camp::Start;
    fresh.player = fresh.checkpoint = story.camp == Camp::Hill ? HillRest : fresh.rested ? RestPoint : Vec{};
    for (Member& m : fresh.party) m.hp = fresh.maxHp(m.id);
    fresh.resets = resets;
    *this = fresh;
}

void Battle::restart()
{
    resetEncounter();
    player = {};
}

bool Battle::restore(const SaveWords& saved)
{
    if (!story.load(saved)) return false;
    resetEncounter();
    return true;
}

void Battle::cancel()
{
    action = Action::Idle;
    actionTime = duration = impact = chainTime = 0;
    chain = pulse = 0;
    power = 0;
}

bool Battle::select(int slot)
{
    if (slot < 0 || slot >= 3 || slot == active || party[slot].hp <= 0 || swapTime > 0) return false;
    cancel();
    active = slot;
    swapTime = 1;
    return true;
}

bool Battle::start(Action next)
{
    Member& m = current();
    if (next == Action::Idle || next == Action::Charging || next == Action::Counter || m.hp <= 0) return false;
    if (action == Action::Dodge || (action != Action::Idle && next != Action::Dodge)) return false;
    if ((next == Action::Dodge && dodgeTime > 0) || (next == Action::Skill && m.cooldown > 0) ||
        (next == Action::Secondary && m.secondary > 0) || (next == Action::Ultimate && m.energy < 100)) return false;

    attackDir = facing;
    action = next;
    actionTime = impact = 0;
    power = 0;
    pulse = 0;
    spread = false;
    if (next != Action::Normal) { chain = 0; chainTime = 0; }
    switch (next)
    {
    case Action::Normal:
        chain = chainTime > 0 ? chain % 3 + 1 : 1;
        chainTime = 1;
        duration = chain == 3 ? .54 : .39;
        impact = chain == 3 ? .23 : .16;
        break;
    case Action::Dodge:
        dash = move.length() > .01f ? move.unit() : facing;
        duration = .32;
        dodgeTime = .75;
        dodged = false;
        break;
    case Action::Skill:
        m.cooldown = info(m.id).cooldown;
        duration = .62;
        impact = .24;
        break;
    case Action::Special:
        if (m.id == Hero::GuanYu)
        {
            action = Action::Charging;
            duration = 1;
            if (m.charged) release();
        }
        else if (m.id == Hero::ZhangFei) duration = .6;
        else { duration = .55; impact = .19; }
        break;
    case Action::Secondary:
        m.secondary = info(m.id).secondaryCooldown / story.skillBonus(static_cast<int>(m.id), 1);
        duration = m.id == Hero::GuanYu ? .65 : .45;
        if (m.id != Hero::GuanYu) impact = .15;
        break;
    case Action::Ultimate:
        m.energy -= 100;
        duration = m.id == Hero::ZhangFei ? 1.18 : .89;
        impact = .25;
        break;
    default: return false;
    }
    return true;
}

void Battle::release()
{
    if (action != Action::Charging) return;
    power = current().charged ? 1.f : std::min(1.f, static_cast<float>(actionTime));
    current().charged = false;
    action = Action::Special;
    actionTime = 0;
    duration = .54;
    impact = .19;
}

void Battle::heal(Member& member, float amount)
{
    if (member.hp <= 0) return;
    amount *= story.healing(static_cast<int>(member.id));
    if (&member == &current() && cursed) amount *= .5f;
    member.hp = std::min(maxHp(member.id), member.hp + amount);
}

void Battle::strike(Enemy& target, float damage, float stagger)
{
    if (!target.alive()) return;
    target.hitFlash = .14;
    target.hp = std::max(0.f, target.hp - damage * (target.broken > 0 ? 1.25f : 1.f));
    if (target.broken > 0) return;
    target.guard = std::max(0.f, target.guard - stagger);
    if (target.guard == 0)
    {
        target.broken = 3;
        target.warning = 0;
    }
}

void Battle::hit(Enemy& target, float damage, float stagger, Element element)
{
    Member& attacker = current();
    if (target.mark > 0 && attacker.id != Hero::LiuBei)
    {
        heal(attacker, maxHp(attacker.id) * .1f);
        target.mark = 0;
        if (attacker.id == Hero::GuanYu && target.markCast && bonded(Bond::Virtue))
        {
            for (Member& ally : party)
                if (ally.id == Hero::LiuBei) { charge(ally, 10); break; }
            // Several targets may still carry the heal from the same cast.
            const unsigned redeemed = target.markCast;
            for (Enemy& e : enemies) if (e.markCast == redeemed) e.markCast = 0;
        }
    }
    if (element == Element::Fire) target.burn = 5;
    if (target.burn > 0 && attacker.id == Hero::GuanYu && bonded(Bond::Tigers)) stagger *= 1.25f;
    if (element == Element::Wind && target.burn > 0 && !spread)
    {
        spread = true;
        for (Enemy& e : enemies)
            if (e.alive() && (e.pos - target.pos).length() <= 3) e.burn = std::max(e.burn, target.burn);
    }
    const int hero = static_cast<int>(attacker.id);
    if (action == Action::Skill || action == Action::Ultimate)
        damage *= story.skillBonus(hero, action == Action::Skill ? 0 : 2);
    strike(target, damage * story.attack(hero), stagger);
}

void Battle::resolve()
{
    Member& member = current();
    const Hero id = member.id;
    const Stats& skill = info(id);
    const bool primary = action == Action::Skill;
    const bool ult = action == Action::Ultimate;
    const bool special = action == Action::Special;
    const bool liu = id == Hero::LiuBei, guan = id == Hero::GuanYu;
    const bool lunge = primary && guan;
    ++pulse;
    if (primary && liu) ++cast;
    if (action == Action::Secondary)
    {
        if (liu) { sanctuary = player; healTime = 6; }
        if (id == Hero::ZhangFei)
        {
            for (Enemy& e : enemies) if ((e.pos - player).length() <= 4) strike(e, 0, 30);
            rallyTime = 5;
            rallyShield = 30;
        }
        return;
    }

    float damage = chain == 3 ? 20.f : 12.f;
    float stagger = chain == 3 ? 12.f : 6.f;
    float reach = 2.65f;
    float arc = .45f;
    float width = 0;
    Element element = Element::Neutral;
    if (primary)
    {
        reach = skill.range;
        damage = skill.damage;
        stagger = skill.stagger;
        if (lunge) width = 1.15f;
        element = liu ? Element::Light : guan ? Element::Wind : Element::Fire;
    }
    else if (special)
    {
        damage = skill.specialDamage;
        if (liu) { reach = 6; width = 1; stagger = 13; element = Element::Light; }
        else
        {
            reach = 2.7f + 2 * power;
            arc = .2f - .9f * power;
            stagger = 15 + 25 * power;
            damage *= 1 + power;
            element = Element::Wind;
        }
    }
    else if (ult)
    {
        damage = skill.ultimateDamage;
        if (liu)
        {
            if (pulse == 1) for (auto& ally : party) heal(ally, maxHp(ally.id) * .3f);
            reach = 7; width = 2; stagger = 14; element = Element::Light;
        }
        else if (guan) { reach = 6; arc = .12f; stagger = 25; element = Element::Wind; }
        else
        {
            reach = pulse < 3 ? 3.5f : 5.f;
            arc = -1;
            stagger = pulse < 3 ? 18 : 55;
            if (pulse == 3) { element = Element::Fire; damage *= 1.5f; }
        }
        if (pulse < (id == Hero::ZhangFei ? 3 : 2)) impact = .25 + pulse * .31;
    }
    else if (guan) arc = chain == 3 ? .72f : .1f;
    else if (id == Hero::ZhangFei) { arc = chain == 3 ? -1.f : .82f; reach = 3; }

    bool connected = false;
    Vec center;
    for (Enemy& target : enemies)
    {
        const Vec delta = target.pos - player;
        const float distance = delta.length(), forward = delta.dot(attackDir);
        const float lateral = std::abs(delta.y * attackDir.x - delta.x * attackDir.y);
        if (!target.alive() || distance > reach) continue;
        if (width > 0 ? (forward < 0 || lateral > width) : (arc > -1 && forward < distance * arc)) continue;
        if (primary && liu) { target.mark = 8; target.markCast = cast; }
        if (primary && id == Hero::ZhangFei && target.movable())
            target.pos = player + attackDir * 1.5f;
        if (!connected || (&target == (locked < 0 ? nullptr : &enemies[locked]))) center = target.pos;
        connected = true;
        const float multiplier = ult && guan && target.broken > 0 ? 2.f : 1.f;
        hit(target, damage * multiplier, stagger, element);
        if (lunge && target.broken > 0) strike(target, damage * .5f, 0);
    }
    if (lunge) player = player + attackDir * (connected ? (center - player).length() + .9f : reach);
    if (special && liu) player = player - attackDir * 1.1f;
    confine();
    if (!connected || ult) return;
    charge(member, primary ? 15 : special ? 10 : 5);
    if (primary) addPetal(center);
}

void Battle::addPetal(Vec center)
{
    const Hero id = current().id;
    if (!bonded(Bond::Oath) || oath.cooldown > 0 || oath.has(id)) return;
    if (!oath.petals) oath.window = 8;
    oath.petals |= bit(id);
    if (oath.petals != BondMembers[static_cast<unsigned>(Bond::Oath)]) return;
    oath.clear();
    oath.cooldown = 30;
    oath.finisher = id;
    oath.flash = 1.5f;
    ++oath.count;
    if (id == Hero::LiuBei)
    {
        oath.shieldTime = 8;
        for (Member& ally : party)
            if (ally.hp > 0) ally.shield = maxHp(ally.id) * .2f;
    }
    else if (id == Hero::ZhangFei)
    {
        oath.fireTime = 4;
        oath.fireCenter = center;
    }
    else
    {
        // Use the line of the initiating attack, even after moving through the target.
        for (Enemy& target : enemies)
        {
            const Vec offset = target.pos - center;
            if (std::abs(offset.x * attackDir.y - offset.y * attackDir.x) > 1.5f ||
                std::abs(offset.dot(attackDir)) > 4) continue;
            if (target.broken > 0) strike(target, info(id).damage, 0);
            else strike(target, 0, target.maxGuard * .5f);
        }
    }
}

void Battle::takeHit(Enemy& source)
{
    Member& victim = current();
    if (action == Action::Dodge)
    {
        if (!dodged && actionTime <= .20001) { charge(victim, 10); perfect = .55; dodged = true; }
        return;
    }
    const Vec delta = source.pos - player;
    if (victim.id == Hero::GuanYu && action == Action::Secondary && delta.dot(attackDir) > 0)
    {
        victim.charged = true;
        parry = .75;
        cancel();
        return;
    }
    if (victim.id == Hero::ZhangFei && action == Action::Special)
    {
        parry = .75;
        action = Action::Counter;
        duration = .32;
        actionTime = 0;
        if (delta.length() <= 3)
        {
            hit(source, info(victim.id).specialDamage, 28, Element::Neutral);
            charge(victim, 10);
        }
        if (bonded(Bond::SharedGrief) && !griefTime)
        {
            Member* lowest = &victim;
            for (Member& m : party)
                if (m.hp > 0 && m.hp / maxHp(m.id) < lowest->hp / maxHp(lowest->id)) lowest = &m;
            heal(*lowest, .05f * maxHp(lowest->id));
            griefTime = 10;
        }
        return;
    }
    float damage = source.kind == EnemyKind::Archer ? 14.f : source.kind == EnemyKind::Spear ? 20.f : 28.f;
    damage *= 1 - story.mitigation(static_cast<int>(victim.id));
    const float shared = std::min(damage, rallyShield);
    rallyShield -= shared;
    damage -= shared;
    const float personal = std::min(damage, victim.shield);
    victim.shield -= personal;
    victim.hp = std::max(0.f, victim.hp - (damage - personal));
    hurt = .22;
    if (victim.hp > 0) return;
    cancel();
    swapTime = 0;
    for (int i = 1; i < 3; ++i)
        if (select((active + i) % 3)) return;
    resetEncounter();
    ++resets;
}

void Battle::enemyTurn(Enemy& e, float dt)
{
    if (e.kind == EnemyKind::Dummy) return;
    if (!e.alive() || e.broken > 0) { e.warning = 0; return; }
    tick(e.recovery, dt);
    const Vec delta = player - e.pos;
    const float distance = delta.length();
    const bool arrow = e.kind == EnemyKind::Archer;
    const bool spear = e.kind == EnemyKind::Spear;
    const bool boss = e.kind == EnemyKind::Boss;
    if (boss && !e.golden && e.hp <= e.maxHp * .5f)
    {
        e.golden = true;
        e.rightHand = false;
        e.warning = 0;
        e.recovery = .6;
    }
    if (e.warning > 0)
    {
        tick(e.warning, dt);
        if (!e.warning)
        {
            e.recovery = arrow ? 1.8 : 1.25;
            const float forward = delta.dot(e.aim);
            const float lateral = std::abs(delta.x * e.aim.y - delta.y * e.aim.x);
            const bool aimed = arrow ? forward >= 0 && lateral <= .48f : forward >= distance * (spear ? .65f : .15f);
            if (boss && e.golden)
            {
                if (e.rightHand) { darkZone = player; curseTime = 6; }
                e.rightHand = !e.rightHand;
                e.recovery = e.rightHand ? .18 : 1.45;
            }
            if (distance <= e.reach() && aimed) takeHit(e);
        }
    }
    else if (distance <= e.reach() - .6f && !e.recovery)
    {
        e.warning = spear ? .8 : arrow ? 1 : boss && e.rightHand ? .58 : 1.15;
        e.aim = distance > .01f ? delta.unit() : Vec{-1, 0};
    }
    else if (!boss && !arrow && distance > 1.6f && distance <= 5.4f)
        e.pos = e.pos + delta.unit() * (dt * (spear ? 1.9f : 1.35f));
}

void Battle::updateFields(float dt)
{
    const bool inside = healTime > 0 && (player - sanctuary).length() <= FieldRadius;
    tick(curseTime, dt);
    cursed = !inside && ((player - CurseCenter).length() <= FieldRadius ||
        (curseTime > 0 && (player - darkZone).length() <= FieldRadius));
    if (inside) heal(current(), static_cast<float>(std::min<double>(dt, healTime)) * 8);
    tick(healTime, dt);
    for (Enemy& target : enemies)
    {
        tick(target.hitFlash, dt);
        tick(target.mark, dt);
        float damage = 3 * static_cast<float>(std::min<double>(dt, target.burn));
        tick(target.burn, dt);
        if (oath.fireTime > 0 && target.alive())
        {
            const Vec pull = oath.fireCenter - target.pos;
            if (pull.length() <= FieldRadius)
            {
                if (target.movable() && pull.length() > .2f) target.pos = target.pos + pull.unit() * (dt * 3);
                if (target.kind == EnemyKind::Boss)
                    damage += 12 * static_cast<float>(std::min<double>(dt, oath.fireTime));
            }
        }
        target.hp = std::max(0.f, target.hp - damage);
        if (target.broken > 0)
        {
            tick(target.broken, dt);
            if (!target.broken) target.guard = target.maxGuard;
        }
    }
    tick(oath.fireTime, dt);
}

void Battle::advance(double seconds, bool integrateWalk)
{
    // Bound movement per step so slow frames still cross each impact only once.
    while (seconds > 0)
    {
        const double dt = std::min(seconds, 1.0 / 120);
        step(static_cast<float>(dt), integrateWalk);
        seconds -= dt;
    }
}

void Battle::step(float dt, bool integrateWalk)
{
    for (Member& ally : party)
    {
        tick(ally.cooldown, dt);
        tick(ally.secondary, dt);
        if (oath.shieldTime <= dt + .00001f) ally.shield = 0;
    }
    tick(oath.shieldTime, dt);
    tick(oath.window, dt);
    if (!oath.window) oath.clear();
    tick(oath.cooldown, dt);
    tick(oath.flash, dt);
    tick(chainTime, dt);
    tick(swapTime, dt);
    tick(dodgeTime, dt);
    tick(perfect, dt);
    tick(hurt, dt);
    tick(restFlash, dt);
    tick(parry, dt);
    tick(griefTime, dt);
    tick(rallyTime, dt);
    if (!rallyTime) rallyShield = 0;
    updateFields(dt);
    if (action == Action::Idle && integrateWalk && move.length() > .01f)
        player = player + move.unit() * (WalkSpeed * dt);
    if (action == Action::Dodge)
        player = player + dash * (8 * std::min(dt, static_cast<float>(duration - actionTime)));
    confine();
    bool engaged = false;
    for (const Enemy& target : enemies)
        if (target.alive() && (target.pos - player).length() <= 8) engaged = true;
    if (!engaged) oath.clear();
    if (locked >= 0)
    {
        const Vec delta = enemies[locked].pos - player;
        if (!enemies[locked].alive() || delta.length() > 12) locked = -1;
        else if (delta.length() > .01f) facing = delta.unit();
    }
    if (locked < 0 && move.length() > .01f && canWalk()) facing = move.unit();
    if (action != Action::Idle)
    {
        actionTime += dt;
        if (impact > 0 && actionTime + .00001f >= impact)
        {
            impact = 0;
            resolve();
        }
        if (actionTime + .00001f >= duration)
        {
            if (action == Action::Charging) release();
            else action = Action::Idle;
        }
    }
    updateStory();
    const unsigned before = resets;
    for (Enemy& e : enemies)
    {
        enemyTurn(e, dt);
        if (before != resets) break;
    }
}
}
