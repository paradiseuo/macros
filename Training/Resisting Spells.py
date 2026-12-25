# Resisting Spells
#
# Needs: reagents, and enough Magery to cast the spells below.
#
# WARNING: the spells hurt the caster. Run it outside a guard zone, with nothing hostile nearby.
# It heals before each spell, and changes spells as the skill rises, since each circle stops
# training at its own limit.

import API

SKILL = "Resist"  # part of the name is enough
STOP_AT = 100.0
SPELLS = [  # (cast it below this Resisting Spells, spell)
    (45, "Harm"),
    (55, "Fireball"),
    (65, "Lightning"),
    (85, "Energy Bolt"),
    (1000, "Flame Strike"),
]
HEAL = "Greater Heal"
MIN_MANA = 40  # meditate below this
SAFE_HITS = 0.8  # heal up to 80% of hit points before the next spell
CAST_DELAY = 2.0  # seconds to wait after each cast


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


def pick_spell():
    skill = API.GetSkill(SKILL)
    resist = skill.Value if skill else 0
    for below, spell in SPELLS:
        if resist < below:
            return spell


API.SysMsg("This hurts! Stay outside guard zones and away from monsters", 33)

while not API.StopRequested and not trained():
    if API.Player.IsDead:
        break
    if API.Player.Mana < MIN_MANA:
        meditate()
    elif API.Player.Hits < API.Player.HitsMax * SAFE_HITS:
        cast_on_self(HEAL)
    else:
        cast_on_self(pick_spell())
