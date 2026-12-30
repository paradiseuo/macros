# Inscription
#
# Writes the same scroll over and over, and meditates whenever mana runs low.
#
# Write one by hand first that succeeds about half the time, so Make Last knows which. Bring
# scribe's pens, blank scrolls, and reagents.

import API

SKILL = "Inscription"
STOP_AT = 100.0
MIN_MANA = 20  # meditate below this
DELAY = 3.0  # seconds for one scroll to finish
MAKE_LAST = 21  # the crafting menu's Make Last button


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


menu = [0]  # the crafting menu's ID, learned the first time it opens


def open_menu():
    """Open the crafting menu if it isn't open. Returns False once the tools run out."""
    while not API.StopRequested:
        if menu[0] and API.HasGump(menu[0]):
            return True
        tool = API.FindType(tool_type, API.Backpack)
        if not tool:
            API.SysMsg("Out of tools!", 33)
            return False
        API.UseObject(tool.Serial)
        for _ in range(30):
            API.Pause(0.1)
            found = API.HasGump()
            if found and menu[0] in (0, found):
                menu[0] = found
                return True
    return False


def meditate():
    """Meditate until mana is full."""
    while API.Player.Mana < API.Player.ManaMax and not API.StopRequested:
        API.UseSkill("Meditation")
        for _ in range(21):  # the skill's timer is 10 seconds
            API.Pause(0.5)
            if API.Player.Mana >= API.Player.ManaMax:
                return


API.SysMsg("Write one scroll by hand first, if you haven't")
API.CloseGump()
tool_type = ask_type("Target the scribe's pen")

while not API.StopRequested and not trained():
    if API.Player.Mana < MIN_MANA:
        meditate()
    if not open_menu():
        break
    API.ReplyGump(MAKE_LAST, menu[0])
    API.Pause(DELAY)
