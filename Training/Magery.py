# Magery
#
# Casts spells on yourself, always one that still fails some of the time, and meditates whenever
# mana runs low.
#
# Bring reagents. WARNING: late in the skill it casts Flame Strike, which hurts you, and it heals
# you before each one.

import API

SKILL = "Magery"
STOP_AT = 100.0
SPELLS = [  # (cast it below this Magery, spell)
    (30, "Cunning"),
    (45, "Bless"),
    (60, "Greater Heal"),
    (75, "Invisibility"),
    (1000, "Flame Strike"),
]
MIN_MANA = 40  # meditate below this
SAFE_HITS = 0.8  # heal up to 80% of hit points before a spell that hurts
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
    magery = skill.Value if skill else 0
    for below, spell in SPELLS:
        if magery < below:
            return spell


while not API.StopRequested and not trained():
    if API.Player.IsDead:
        break
    if API.Player.Mana < MIN_MANA:
        meditate()
        continue
    spell = pick_spell()
    if spell == "Flame Strike" and API.Player.Hits < API.Player.HitsMax * SAFE_HITS:
        spell = "Greater Heal"
    cast_on_self(spell)
