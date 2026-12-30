# Arms Lore
#
# Examines a weapon or a piece of armor over and over.
#
# Have a weapon in hand or in your backpack, or pick a piece of armor when it asks.

import API

SKILL = "Arms Lore"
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


def find_weapon():
    """Return a weapon that's held or in the backpack, or None."""
    held = [API.FindLayer("OneHanded"), API.FindLayer("TwoHanded")]
    for item in held + list(API.ItemsInContainer(API.Backpack)):
        data = item.GetItemData() if item else None
        if data and data.IsWeapon:
            return item.Serial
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


target = find_weapon() or ask("Target a weapon or a piece of armor")

API.ClearJournal()
while not API.StopRequested and not trained():
    if API.InJournal("neither weapon nor armor"):  # some tools only look like weapons
        API.ClearJournal()
        target = ask("That can't be judged. Target a weapon or a piece of armor")
    if not API.FindMobile(target) and not API.FindItem(target):
        target = find_weapon() or ask("The target is gone. Target a weapon or a piece of armor")
    API.UseSkill(SKILL)
    if API.WaitForTarget(timeout=2):
        API.Target(target)
    API.Pause(DELAY)
