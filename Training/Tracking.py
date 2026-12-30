# Tracking
#
# Looks for tracks over and over.
#
# Stand near something to find, such as a busy spawn. Only successful searches train it.

import API

SKILL = "Tracking"
STOP_AT = 100.0
KIND = 2  # 1 animals, 2 monsters, 3 human NPCs, 4 players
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


def wait_for_menu():
    for _ in range(30):
        API.Pause(0.1)
        if API.HasGump():
            return True
    return False


while not API.StopRequested and not trained():
    API.CloseGump()
    API.UseSkill(SKILL)
    if wait_for_menu():
        API.ReplyGump(KIND)
        API.Pause(1)
        API.CloseGump()  # the list of what was found
    API.Pause(DELAY)
