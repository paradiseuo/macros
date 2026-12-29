# Blacksmithing
#
# First: make one item by hand, so Make Last knows what to make.
# Needs: a smith's hammer, spare hammers, ingots, and an anvil and a forge nearby.
#
# It smelts what it makes, which returns two thirds of the iron.
# WARNING: it smelts every item of the same kind in the backpack, so keep valuable gear
# elsewhere.

import API

SKILL = "Blacksmith"  # part of the name is enough
STOP_AT = 100.0
SMELT_EVERY = 10  # crafts between smelting runs
DELAY = 3.0  # seconds for one craft to finish
MAKE_LAST = 21  # the crafting menu's Make Last button
SMELT = 14  # the crafting menu's Smelt Item button
TOOLS = [0x13E3, 0x13E4, 0x0FBB, 0x0FBC]  # smith's hammer and tongs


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


API.SysMsg("Everything of the same kind in the backpack will be smelted!", 33)
API.CloseGump()
find_or_ask(TOOLS, "Target the smith's hammer")
item_type = ask_type("Target one of the items being made")


def smelt_all():
    for item in API.FindTypeAll(item_type, API.Backpack):
        if not open_menu():
            return
        API.ReplyGump(SMELT, menu[0])
        if API.WaitForTarget(timeout=3):
            API.Target(item.Serial)
        API.Pause(1.5)


made = 0
while not API.StopRequested and not trained():
    if not open_menu():
        break
    API.ReplyGump(MAKE_LAST, menu[0])
    API.Pause(DELAY)
    made += 1
    if made >= SMELT_EVERY:
        smelt_all()
        made = 0
