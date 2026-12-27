# Herding
#
# Needs: a shepherd's crook, and a creature close to the shepherd's skill.
#
# It sends the creature to the spot it already stands on. Restart it to pick a harder one as the
# skill rises.

import API

SKILL = "Herding"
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


def use_on(serial, *targets):
    """Use an item, then answer each target it asks for."""
    API.UseObject(serial)
    for target in targets:
        if not API.WaitForTarget(timeout=3):
            return False
        API.Target(target)
        API.Pause(0.2)
    return True


crook = ask("Target the shepherd's crook")
creature = ask("Target the creature to herd")

while not API.StopRequested and not trained():
    if not API.FindMobile(creature):
        creature = ask("That creature is gone. Target another")
    use_on(crook, creature, creature)  # what to herd, then where: the ground under it
    API.Pause(DELAY)
