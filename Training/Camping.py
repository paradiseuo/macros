# Camping
#
# Needs: a stack of kindling in the backpack.

import API

SKILL = "Camping"
STOP_AT = 100.0
DELAY = 1.1  # seconds between attempts


def ask(message):
    """Ask for a target, and stop the script if there isn't one."""
    API.SysMsg(message)
    serial = API.RequestTarget(60)
    if not serial:
        API.SysMsg("Nothing was targeted, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return serial


def ask_type(message):
    """Ask for an item and return its graphic, so spares of the same kind work too."""
    item = API.FindItem(ask(message))
    if not item:
        API.SysMsg("That isn't an item, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return item.Graphic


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


kindling_type = ask_type("Target the kindling")

while not API.StopRequested and not trained():
    kindling = API.FindType(kindling_type, API.Backpack)
    if not kindling:
        API.SysMsg("Out of kindling!", 33)
        break
    API.UseObject(kindling.Serial)
    API.Pause(DELAY)
