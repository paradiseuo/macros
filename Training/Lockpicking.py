# Lockpicking
#
# Locks a box with its key and picks it open again, over and over.
#
# Bring lockpicks and a locked box with its key: one made with 50 Tinkering, then 75, then 100.
# Restart it for each harder box.

import API

SKILL = "Lockpicking"
STOP_AT = 100.0
LOCKPICK = 0x14FC  # lockpick graphic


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


box = ask("Target the locked box")
key = ask("Target the box's key")

while not API.StopRequested and not trained():
    pick = API.FindType(LOCKPICK, API.Backpack)
    if not pick:
        API.SysMsg("Out of lockpicks!", 33)
        break
    API.ClearJournal()
    use_on(pick.Serial, box)
    API.Pause(4)
    if API.InJournalAny(["quickly", "appear"]):  # it opened, so lock it again
        use_on(key, box)
        API.Pause(1)
    API.Pause(1)
