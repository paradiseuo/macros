# Camping
#
# Lights one campfire after another.
#
# Bring a stack of kindling in your backpack.

import API

SKILL = "Camping"
STOP_AT = 100.0
DELAY = 1.1  # seconds between attempts
KINDLING = 0x0DE1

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
    kindling = API.FindType(KINDLING, API.Backpack)
    if not kindling:
        API.SysMsg("Out of kindling!", 33)
        break
    API.UseObject(kindling.Serial)
    API.Pause(DELAY)
