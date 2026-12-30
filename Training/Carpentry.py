# Carpentry
#
# Builds the same item over and over.
#
# Make one by hand first, so Make Last knows what to make. Bring spare tools and boards.

import API

SKILL = "Carpentry"
STOP_AT = 100.0
DELAY = 3.0  # seconds for one craft to finish
MAKE_LAST = 21  # the crafting menu's Make Last button
TOOLS = [
    0x1034, 0x1035,  # saw
    0x1028, 0x1029,  # dovetail saw
    0x102A,  # hammer
    0x102C, 0x102D,  # moulding planes
    0x1030, 0x1031,  # jointing plane
    0x1032, 0x1033,  # smoothing plane
    0x10E4,  # draw knife
    0x10E5,  # froe
    0x10E6,  # inshave
    0x10E7,  # scorp
]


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


API.SysMsg("Make one item by hand first, if you haven't")
API.CloseGump()
find_or_ask(TOOLS, "Target the saw or other carpentry tool")

while not API.StopRequested and not trained():
    if not open_menu():
        break
    API.ReplyGump(MAKE_LAST, menu[0])
    API.Pause(DELAY)
