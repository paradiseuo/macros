# Remove Trap
#
# Traps a box, locks it, unlocks it, and disarms the trap, over and over.
#
# Set one trap on the box by hand first, so Make Last knows which. Bring tinker's tools, a
# lockable box with its key, and an ingot plus a bolt or a potion for each trap.

import API

SKILL = "Remove Trap"
STOP_AT = 95.0  # the box stops training here
MAKE_LAST = 21  # the crafting menu's Make Last button
DELAY = 10.2  # the skill's timer in seconds, plus a little slack
TOOLS = [0x1EB8, 0x1EB9, 0x1EBC]  # tinker's tools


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


def find_item(graphics):
    """Return an item of one of these kinds, from the hands or the backpack, or None."""
    for layer in ("OneHanded", "TwoHanded"):
        held = API.FindLayer(layer)
        if held and held.Graphic in graphics:
            return held
    for graphic in graphics:
        item = API.FindType(graphic, API.Backpack)
        if item:
            return item
    return None


def find_or_ask(graphics, message):
    """Ask for an item only when none of these kinds is at hand, and remember its kind."""
    if not find_item(graphics):
        graphics.append(ask_type(message))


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
        tool = find_item(TOOLS)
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


def use_on(serial, *targets):
    """Use an item, then answer each target it asks for."""
    API.UseObject(serial)
    for target in targets:
        if not API.WaitForTarget(timeout=3):
            return False
        API.Target(target)
        API.Pause(0.2)
    return True


API.SysMsg("Set one trap on the box by hand first, if you haven't")
API.CloseGump()
find_or_ask(TOOLS, "Target the tinker's tools")
box = ask("Target the box")
key = ask("Target the box's key")

while not API.StopRequested and not trained():
    if not open_menu():
        break
    API.ReplyGump(MAKE_LAST, menu[0])  # set a new trap
    if API.WaitForTarget(timeout=5):
        API.Target(box)
    API.Pause(3)
    for _ in range(2):  # lock it, then unlock it
        use_on(key, box)
        API.Pause(1)
    API.UseSkill(SKILL)
    if API.WaitForTarget(timeout=3):
        API.Target(box)
    API.Pause(DELAY)
