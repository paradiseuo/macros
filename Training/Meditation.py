# Meditation
#
# Spends a little mana, then meditates back to full, over and over.
#
# Bring reagents for Night Sight, or change SPELL in the script to another one.

import API

SKILL = "Meditation"
STOP_AT = 100.0
SPELL = "Night Sight"  # any spell cast on oneself
SPEND = 20  # mana to spend before meditating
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


while not API.StopRequested and not trained():
    if API.Player.Mana <= API.Player.ManaMax - SPEND:
        meditate()
    else:
        cast_on_self(SPELL)
