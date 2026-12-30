# Detecting Hidden
#
# Searches the spot you stand on over and over.
#
# Run it anywhere. It needs nothing.

import API

SKILL = "Detecting Hidden"
STOP_AT = 100.0
DELAY = 10.2  # the skill's timer in seconds, plus a little slack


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
    API.UseSkill(SKILL)
    if API.WaitForTarget(timeout=2):
        API.TargetSelf()
    API.Pause(DELAY)
