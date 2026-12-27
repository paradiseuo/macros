# Poisoning
#
# Needs: a stack of poison potions that succeed about half the time, and a stack of arrows or
# bolts.

import API

SKILL = "Poisoning"
STOP_AT = 100.0
DELAY = 10.2  # the skill's timer in seconds, plus a little slack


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


potion = API.FindItem(ask("Target a poison potion"))
ammunition = ask("Target the arrows or bolts")
if not potion:
    API.SysMsg("That isn't a potion, so the script stopped.", 33)
    API.Stop()
    API.Pause(5)  # the stop lands here
potion_type, potion_hue = potion.Graphic, potion.Hue  # strengths differ by hue

while not API.StopRequested and not trained():
    potion = API.FindType(potion_type, API.Backpack, hue=potion_hue)
    if not potion:
        API.SysMsg("Out of potions!", 33)
        break
    API.UseSkill(SKILL)
    if API.WaitForTarget(timeout=2):
        API.Target(potion.Serial)
        API.Pause(0.2)
        if API.WaitForTarget(timeout=2):
            API.Target(ammunition)
    API.Pause(DELAY)
