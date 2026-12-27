# Lumberjacking
#
# Needs: an axe.
#
# It chops the targeted tree until the wood runs out, then asks for another.

import API

SKILL = "Lumberjacking"
STOP_AT = 100.0
DELAY = 6.0  # seconds for one round of chopping to finish


def ask(message):
    """Ask for a target, and stop the script if there isn't one."""
    API.SysMsg(message)
    serial = API.RequestTarget(60)
    if not serial:
        API.SysMsg("Nothing was targeted, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return serial


def ask_spot(message):
    """Ask for a spot on the ground or a tree, and stop the script if there isn't one."""
    API.SysMsg(message)
    spot = API.RequestAnyTarget(60)
    if not spot:
        API.SysMsg("Nothing was targeted, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return spot


def target_spot(spot):
    if spot.__class__ == "ApiLand":
        API.Target(spot.X, spot.Y, spot.Z)
    else:
        API.Target(spot.X, spot.Y, spot.Z, spot.Graphic)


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


axe = ask("Target the axe")
tree = ask_spot("Target the trunk of a tree")

while not API.StopRequested and not trained():
    if not API.FindItem(axe):
        API.SysMsg("The axe is gone!", 33)
        break
    API.ClearJournal()
    API.UseObject(axe)
    if API.WaitForTarget(timeout=3):
        target_spot(tree)
    API.Pause(DELAY)
    if API.InJournalAny(["not enough wood", "too far away", "can't use an axe on that"]):
        tree = ask_spot("No wood here. Walk to a new tree, then target its trunk")
