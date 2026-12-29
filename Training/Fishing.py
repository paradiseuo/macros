# Fishing
#
# Needs: a fishing pole, on a boat in open water.
#
# It casts at the open water around the boat, and sails a few tiles forward whenever the fish stop
# biting.

import API

SKILL = "Fishing"
STOP_AT = 100.0
DELAY = 7.0  # seconds for one cast to finish
MOVE_TILES = 8  # tiles to sail when the fish stop biting
POLES = [0x0DBF, 0x0DC0]
WATER = [0x00A8, 0x00A9, 0x00AA, 0x00AB, 0x0136, 0x0137]  # open water on the map
CAST = 4  # tiles, as far as a line reaches


def ask(message):
    """Ask for a target, and stop the script if there isn't one."""
    API.SysMsg(message)
    serial = API.RequestTarget(60)
    if not serial:
        API.SysMsg("Nothing was targeted, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return serial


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


def find_water():
    """Return how far away open water is, clear of the boat, or None."""
    x, y = API.Player.X, API.Player.Y
    for far in (CAST, CAST - 1):
        straight = [(far, 0), (-far, 0), (0, far), (0, -far)]
        slanted = [(far, far), (-far, -far), (far, -far), (-far, far)]
        for off_x, off_y in straight + slanted:
            tile = API.GetTile(x + off_x, y + off_y)
            if not tile or tile.Graphic not in WATER:
                continue
            if not API.GetMultisAt(x + off_x, y + off_y) and not API.GetStaticsAt(x + off_x, y + off_y):
                return off_x, off_y
    return None


def ask_water():
    """Ask for a spot on the water, and return how far away it is."""
    API.SysMsg("Target open water a few tiles from the boat")
    water = API.RequestAnyTarget(60)
    if not water:
        API.SysMsg("Nothing was targeted, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return int(water.X) - int(API.Player.X), int(water.Y) - int(API.Player.Y)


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


pole_item = find_item(POLES)
pole = pole_item.Serial if pole_item else ask("Target the fishing pole")

# Kept as a distance from the character, since the boat moves
water_x, water_y = find_water() or ask_water()

while not API.StopRequested and not trained():
    if not API.FindItem(pole):
        API.SysMsg("The fishing pole is gone!", 33)
        break
    API.ClearJournal()
    API.UseObject(pole)
    if API.WaitForTarget(timeout=3):
        API.TargetRel(water_x, water_y)
    API.Pause(DELAY)
    if API.InJournal("biting"):
        for _ in range(MOVE_TILES):
            API.Msg("forward one")  # the tillerman moves the boat
            API.Pause(1.2)
