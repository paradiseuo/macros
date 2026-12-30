# Lumberjacking
#
# Chops the nearest tree until the wood runs out, then waits for you to walk to another.
#
# Bring an axe and stand within 2 tiles of a tree. It waits up to 2 minutes for the next one.

import API

SKILL = "Lumberjacking"
STOP_AT = 100.0
DELAY = 6.0  # seconds for one round of chopping to finish
REACH = 2  # tiles
AXES = [
    0x0F43, 0x0F44,  # hatchet
    0x0F49, 0x0F4A,  # axe
    0x0F47, 0x0F48,  # battle axe
    0x0F4B, 0x0F4C,  # double axe
    0x0F45, 0x0F46,  # executioner's axe
    0x13FA, 0x13FB,  # large battle axe
    0x1442, 0x1443,  # two handed axe
    0x13AF, 0x13B0,  # war axe
]

# What the game answers
OUT_OF_WOOD = "not enough wood"
CANT_CHOP = ["too far away", "can't use an axe on that", "not be seen", "cannot be seen"]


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


def key(piece):
    return (piece.X, piece.Y, piece.Z, piece.Graphic)


def area(piece):
    """Name the patch of land that shares its wood with this piece."""
    return (piece.X // 4, piece.Y // 3)


def is_skipped(piece):
    return key(piece) in skipped or area(piece) in empty


def nearest_tree():
    """Return the closest piece of a tree in reach that isn't skipped, trunks before leaves."""
    x, y = API.Player.X, API.Player.Y
    best, best_rank = None, None
    for piece in API.GetStaticsInArea(x - REACH, y - REACH, x + REACH, y + REACH):
        if not piece.IsTree or is_skipped(piece):
            continue
        rank = (max(abs(piece.X - x), abs(piece.Y - y)), 0 if piece.IsImpassible else 1)
        if best is None or rank < best_rank:
            best, best_rank = piece, rank
    return best


def next_tree():
    """Return the nearest tree in reach, waiting up to 2 minutes for the player to walk to one."""
    for count in range(240):
        tree = nearest_tree()
        if tree or API.StopRequested:
            return tree
        if count == 0:
            API.SysMsg("No wood in reach. Walk to another tree")
        API.Pause(0.5)
    return None


def wait_for(messages, seconds):
    """Wait for one of these messages, and return it, or None when the time is up."""
    for _ in range(int(seconds * 20)):
        for message in messages:
            if API.InJournal(message):
                return message
        if API.StopRequested:
            return None
        API.Pause(0.05)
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


skipped = set()  # pieces of trees that can't be chopped
empty = set()  # areas with no wood left

while not API.StopRequested and not trained():
    axe = find_item(AXES)
    if not axe:
        API.SysMsg("No axe in your hands or backpack.", 33)
        break
    tree = next_tree()
    if not tree:
        API.SysMsg("No tree came within reach, so the script stopped.", 33)
        break
    API.ClearJournal()
    API.UseObject(axe.Serial)
    if not API.WaitForTarget(timeout=3):
        continue
    API.Target(tree.X, tree.Y, tree.Z, tree.Graphic)
    answer = wait_for([OUT_OF_WOOD] + CANT_CHOP, DELAY)
    if answer == OUT_OF_WOOD:
        empty.add(area(tree))
    elif answer:
        skipped.add(key(tree))
