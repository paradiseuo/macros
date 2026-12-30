# Animal Lore
#
# Studies a tamed creature over and over.
#
# Stand near any tamed creature.

import API

SKILL = "Animal Lore"
STOP_AT = 100.0
DELAY = 1.1  # the skill's timer in seconds, plus a little slack
REACH = 8  # tiles


def ask(message):
    """Ask for a target, and stop the script if there isn't one."""
    API.SysMsg(message)
    serial = API.RequestTarget(60)
    if not serial:
        API.SysMsg("Nothing was targeted, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return serial


def find_pet():
    """Return one's own nearest pet, or None."""
    for mobile in API.GetAllMobiles(distance=REACH, isGhost=False):
        if mobile.IsRenamable and not mobile.IsHuman and mobile.Serial != API.Player.Serial:
            return mobile.Serial
    return None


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


target = find_pet() or ask("Target a tamed creature")

while not API.StopRequested and not trained():
    mobile = API.FindMobile(target)
    if not mobile or mobile.Distance > REACH:
        target = find_pet() or ask("The target is gone. Target a tamed creature")
    API.UseSkill(SKILL)
    if API.WaitForTarget(timeout=2):
        API.Target(target)
    API.Pause(DELAY)
