# Resisting Spells
#
# Burns you in your own Fire Field until 65 skill, then casts harder spells on you, and heals you in
# between.
#
# Bring reagents, stand in the open, and have 43 Magery for the fire and more for Flame Strike by the
# end. WARNING: it hurts you. Run it outside a guard zone, with nothing hostile nearby.

import API

SKILL = "Resist"  # part of the name is enough
STOP_AT = 100.0
FIRE_UNTIL = 65  # Fire Field stops training here
FIRE_MAGERY = 43  # cast the spells below by hand until there's enough Magery for Fire Field
SPELLS = [  # (cast it below this Resisting Spells, spell)
    (45, "Harm"),
    (55, "Fireball"),
    (65, "Lightning"),
    (85, "Energy Bolt"),
    (1000, "Flame Strike"),
]
HEAL = "Greater Heal"
MIN_MANA = 40  # meditate below this
SAFE_HITS = 0.8  # heal up to 80% of hit points before getting hurt again
LEAVE_HITS = 0.5  # step out of the fire at 50% of hit points, since burns interrupt healing
CAST_DELAY = 2.0  # seconds to wait after each cast
FIRE_ART = range(0x398C, 0x39A0)  # every picture of a burning tile
CORNERS = ["northeast", "southeast", "southwest", "northwest"]  # a field is a straight line


last_shown = [None]


def trained():
    """Show the skill whenever it changes, and return True once it's done."""
    skill = API.GetSkill(SKILL)
    if not skill:
        return False
    value = float(skill.Base)
    if value != last_shown[0]:
        last_shown[0] = value
        API.SysMsg("%s: %.1f" % (skill.Name, value))
    if value >= STOP_AT:
        API.SysMsg("%s is done!" % skill.Name, 63)
        return True
    return False


def meditate():
    """Meditate until mana is full."""
    while API.Player.Mana < API.Player.ManaMax and not API.StopRequested:
        API.UseSkill("Meditation")
        for _ in range(21):  # the skill's timer is 10 seconds
            API.Pause(0.5)
            if API.Player.Mana >= API.Player.ManaMax:
                return


def cast_on_self(spell):
    API.CastSpell(spell)
    if API.WaitForTarget(timeout=4):
        API.TargetSelf()
    API.Pause(CAST_DELAY)


def value_of(name):
    skill = API.GetSkill(name)
    return skill.Value if skill else 0


def pick_spell():
    resist = value_of(SKILL)
    for below, spell in SPELLS:
        if resist < below:
            return spell


def uses_fire():
    return value_of(SKILL) < FIRE_UNTIL and value_of("Magery") >= FIRE_MAGERY


def is_burning(x, y):
    """Whether there's fire on a tile."""
    for item in API.GetItemsOnGround(3) or []:
        if item.X == x and item.Y == y and int(item.Graphic) in FIRE_ART:
            return True
    return False


def in_fire():
    return is_burning(API.Player.X, API.Player.Y)


def leave_fire():
    """Step off the line of fire, by whichever corner is open."""
    for corner in CORNERS:
        for _ in range(3):  # the first may only turn
            API.Walk(corner)
            API.Pause(0.5)
            if not in_fire():
                return
    API.SysMsg("There's no way out of the fire. Stand somewhere open", 33)


def burn(spot):
    """Stand in the fire, lighting a new one when the last is out, and return where it burns."""
    if spot and is_burning(spot[0], spot[1]):
        API.Pathfind(spot[0], spot[1], spot[2], distance=0, wait=True, timeout=5)
    else:
        spot = (API.Player.X, API.Player.Y, API.Player.Z)
        cast_on_self("Fire Field")

    while in_fire() and not API.StopRequested and not trained():
        if API.Player.IsDead or API.Player.Hits < API.Player.HitsMax * LEAVE_HITS:
            break
        API.Pause(0.5)

    return spot


API.SysMsg("This hurts! Stay outside guard zones and away from monsters", 33)
fire_spot = None

while not API.StopRequested and not trained():
    if API.Player.IsDead:
        break
    if in_fire() and API.Player.Hits < API.Player.HitsMax * SAFE_HITS:
        leave_fire()
    elif API.Player.Mana < MIN_MANA:
        meditate()
    elif API.Player.Hits < API.Player.HitsMax * SAFE_HITS:
        cast_on_self(HEAL)
    elif uses_fire():
        fire_spot = burn(fire_spot)
    else:
        cast_on_self(pick_spell())
    API.Pause(0.1)

if in_fire() and not API.Player.IsDead:
    leave_fire()
