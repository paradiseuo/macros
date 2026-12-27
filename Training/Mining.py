# Mining
#
# Needs: a pickaxe or a shovel, and spares, in the backpack.
#
# It digs the targeted rock until the ore runs out, then asks for another spot.

import API

SKILL = "Mining"
STOP_AT = 100.0
DELAY = 2.0  # seconds for one dig to finish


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


tool_type = ask_type("Target the pickaxe or shovel")
spot = ask_spot("Target the rock or cave floor to dig")

while not API.StopRequested and not trained():
    tool = API.FindType(tool_type)
    if not tool:
        API.SysMsg("Out of tools!", 33)
        break
    API.ClearJournal()
    API.UseObject(tool.Serial)
    if API.WaitForTarget(timeout=3):
        target_spot(spot)
    API.Pause(DELAY)
    if API.InJournalAny(["no metal here", "too far away"]):
        spot = ask_spot("No ore here. Walk to a new spot, then target it")
