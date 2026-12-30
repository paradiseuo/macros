# Evaluating Intelligence
#
# Studies a creature or a person over and over.
#
# Stand near anybody. Another player gives the best gains.

import API

SKILL = "Evaluat"  # part of the name is enough
STOP_AT = 100.0
DELAY = 1.1  # the skill's timer in seconds, plus a little slack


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


target = ask("Target someone, best of all another player")

while not API.StopRequested and not trained():
    if not API.FindMobile(target) and not API.FindItem(target):
        target = ask("The target is gone. Target someone, best of all another player")
    API.UseSkill(SKILL)
    if API.WaitForTarget(timeout=2):
        API.Target(target)
    API.Pause(DELAY)
