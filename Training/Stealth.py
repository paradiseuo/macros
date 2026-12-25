# Stealth
#
# Needs: 100 Hiding, somewhere quiet. It hides whenever the character is seen.

import API

SKILL = "Stealth"
STOP_AT = 100.0
DELAY = 10.2  # the skills' timer in seconds, plus a little slack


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


while not API.StopRequested and not trained():
    if API.Player.IsHidden:
        API.UseSkill(SKILL)
    else:
        API.UseSkill("Hiding")
    API.Pause(DELAY)
