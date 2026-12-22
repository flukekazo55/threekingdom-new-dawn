#pragma once

#include <array>
#include "Campaign.h"

// Shared by Unreal, headless tests and the offline preview. Metres, seconds, +X forward, +Y right.
namespace Dawn
{
struct Vec
{
    float x = 0, y = 0;
    Vec operator+(Vec v) const { return {x + v.x, y + v.y}; }
    Vec operator-(Vec v) const { return {x - v.x, y - v.y}; }
    Vec operator*(float k) const { return {x * k, y * k}; }
    float dot(Vec v) const { return x * v.x + y * v.y; }
    float length() const;
    Vec unit() const;
};

enum class Hero { LiuBei, GuanYu, ZhangFei };
enum class Action { Idle, Normal, Skill, Dodge, Special, Secondary, Ultimate, Charging, Counter };
enum class EnemyKind { Dummy, Spear, Archer, Captain, Boss };
enum class Element { Neutral, Light, Wind, Fire, Dark, Earth, Water };
enum class Bond { Virtue, SharedGrief, Tigers, Oath };
constexpr unsigned bit(Hero id) { return 1u << static_cast<unsigned>(id); }
constexpr unsigned BondMembers[] = {
    bit(Hero::LiuBei) | bit(Hero::GuanYu),
    bit(Hero::LiuBei) | bit(Hero::ZhangFei),
    bit(Hero::GuanYu) | bit(Hero::ZhangFei),
    bit(Hero::LiuBei) | bit(Hero::GuanYu) | bit(Hero::ZhangFei)
};
struct Stats
{
    float maxHp, cooldown, damage, stagger, range;
    float secondaryCooldown, specialDamage, ultimateDamage;
};
using Roster = std::array<Hero, 3>;
using Balance = std::array<Stats, 3>;
constexpr Roster Brothers{Hero::LiuBei, Hero::GuanYu, Hero::ZhangFei};
constexpr Balance Defaults{{
    {100, 6, 22, 10, 3.6f, 14, 24, 36},
    {120, 7, 34, 18, 4.8f, 10, 26, 50},
    {140, 8, 26, 16, 4, 12, 35, 34}
}};
constexpr float GardenLimit = 11;
constexpr float WalkSpeed = 4.6f;
constexpr Vec RestPoint{-4, -2};
constexpr Vec CurseCenter{6, -5};
constexpr float FieldRadius = 3;
constexpr int EnemyCount = 11;
constexpr Vec Elder{10, 0}, Store{15, -3}, Barn{31, -9}, CampDrum{31, 9};
constexpr Vec Treasure{23, 4}, HillRest{59, 0}, Altar{79, 0};

struct Member
{
    Hero id{};
    float hp = 0, energy = 0, shield = 0;
    double cooldown = 0, secondary = 0;
    bool charged = false;
};
struct Enemy
{
    Vec pos;
    float hp, maxHp, guard, maxGuard;
    EnemyKind kind;
    double broken = 0, mark = 0, burn = 0, hitFlash = 0;
    unsigned markCast = 0;
    bool golden = false, rightHand = false;
    double warning = 0, recovery = 0;
    Vec aim{};
    bool alive() const { return hp > 0; }
    bool movable() const { return kind == EnemyKind::Archer || kind == EnemyKind::Spear; }
    float reach() const { return kind == EnemyKind::Boss ? 9.f : kind == EnemyKind::Archer ? 8.f : kind == EnemyKind::Spear ? 2.55f : 3.f; }
};
struct Oath
{
    unsigned petals = 0;
    double window = 0, cooldown = 0, shieldTime = 0, fireTime = 0, flash = 0;
    Vec fireCenter;
    Hero finisher{};
    unsigned count = 0;
    bool has(Hero id) const { return (petals & bit(id)) != 0; }
    void clear() { petals = 0; window = 0; }
};

class Battle
{
public:
    explicit Battle(Balance data = Defaults, Roster team = Brothers);
    Balance stats;
    std::array<Member, 3> party{};
    std::array<Enemy, EnemyCount> enemies{{
        {{2.3f, 0}, 1000, 1000, 200, 200, EnemyKind::Dummy},
        {{6.8f, 5.4f}, 180, 180, 60, 60, EnemyKind::Spear},
        {{9, 6.6f}, 130, 130, 45, 45, EnemyKind::Archer},
        {{7, -6}, 360, 360, 135, 135, EnemyKind::Captain},
        {{30, -8}, 0, 170, 55, 55, EnemyKind::Spear},
        {{31, 8}, 0, 150, 55, 55, EnemyKind::Archer},
        {{45, 0}, 0, 190, 65, 65, EnemyKind::Spear},
        {{51, 1}, 0, 140, 45, 45, EnemyKind::Archer},
        {{52, 0}, 0, 390, 145, 145, EnemyKind::Captain},
        {{49, -1}, 0, 170, 55, 55, EnemyKind::Spear},
        {{75, 0}, 0, 800, 200, 200, EnemyKind::Boss}
    }};
    Vec player, facing{1, 0}, move, sanctuary, checkpoint;
    int active = 0, locked = -1;
    Action action = Action::Idle;
    int chain = 0, pulse = 0;
    double actionTime = 0, duration = 0, swapTime = 0, dodgeTime = 0, perfect = 0;
    double hurt = 0, parry = 0, healTime = 0, rallyTime = 0, griefTime = 0, restFlash = 0;
    float rallyShield = 0, power = 0;
    bool cursed = false, rested = false;
    unsigned resets = 0;
    Oath oath;
    Campaign story;
    double curseTime = 0;
    Vec darkZone;
    Interaction interaction() const;
    bool interact();
    bool useBun();
    void restart();
    bool restore(const SaveWords& saved);
    float maxHp(Hero id) const { return info(id).maxHp + 8.f * (story.level() - 1); }
    Member& current() { return party[active]; }
    const Stats& info(Hero id) const { return stats[static_cast<int>(id)]; }
    unsigned missing(Bond bond) const;
    bool bonded(Bond bond) const { return missing(bond) == 0; }
    int nearest(float range) const;
    void toggleLock();
    bool select(int slot);
    bool start(Action next);
    void release();
    bool rest();
    void advance(double seconds, bool integrateWalk = true);
    bool canWalk() const { return action == Action::Idle; }
    void setTeam(Roster team);

private:
    Vec attackDir, dash;
    double chainTime = 0, impact = 0;
    unsigned cast = 0;
    bool spread = false, dodged = false;
    void step(float dt, bool integrateWalk);
    void resolve();
    void addPetal(Vec center);
    void strike(Enemy& target, float damage, float stagger);
    void hit(Enemy& target, float damage, float stagger, Element element);
    void enemyTurn(Enemy& enemy, float dt);
    void takeHit(Enemy& source);
    void heal(Member& member, float amount);
    void updateFields(float dt);
    void cancel();
    void confine();
    void spawnEncounter();
    void updateStory();
    void resetEncounter();
};
}
