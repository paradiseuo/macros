# Mining
#
# Digs the nearest rock until the ore runs out, then waits for you to walk to another spot.
#
# Bring a pickaxe or a shovel, and spares, and stand within 2 tiles of rock or a cave floor. It
# waits up to 2 minutes for the next spot.

import API

SKILL = "Mining"
STOP_AT = 100.0
DELAY = 2.0  # seconds for one dig to finish
REACH = 2  # tiles
TOOLS = [0x0E85, 0x0E86, 0x0F39, 0x0F3A]  # pickaxe and shovel

# The first and last of each run of rock and cave floor on the map
ROCK = [
    (220, 231), (236, 247), (252, 263), (268, 279), (286, 297), (321, 324),
    (467, 474), (476, 487), (492, 495), (543, 579), (581, 601), (610, 613),
    (1010, 1010), (1741, 1757), (1771, 1790), (1801, 1809), (1811, 1824), (1831, 1854),
    (1861, 1884), (1981, 2004), (2028, 2033), (2100, 2105),
]

# What the game answers
OUT_OF_ORE = "no metal here"
CANT_DIG = ["too far away", "can't mine", "not be seen", "cannot be seen"]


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
    """Name the patch of land that shares its ore with this piece."""
    return (piece.X // 8, piece.Y // 8)


def is_skipped(piece):
    return key(piece) in skipped or area(piece) in empty


def nearest_rock():
    """Return the closest cave floor or rock in reach that isn't skipped."""
    x, y = API.Player.X, API.Player.Y
    pieces = [p for p in API.GetStaticsInArea(x - REACH, y - REACH, x + REACH, y + REACH) if p.IsCave]
    for tile_x in range(x - REACH, x + REACH + 1):
        for tile_y in range(y - REACH, y + REACH + 1):
            tile = API.GetTile(tile_x, tile_y)
            if tile and any(first <= tile.Graphic <= last for first, last in ROCK):
                pieces.append(tile)
    best, best_distance = None, None
    for piece in pieces:
        distance = max(abs(piece.X - x), abs(piece.Y - y))
        if not is_skipped(piece) and (best is None or distance < best_distance):
            best, best_distance = piece, distance
    return best


def next_rock():
    """Return the nearest rock in reach, waiting up to 2 minutes for the player to walk to some."""
    for count in range(240):
        rock = nearest_rock()
        if rock or API.StopRequested:
            return rock
        if count == 0:
            API.SysMsg("No ore in reach. Walk to another spot")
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


skipped = set()  # rock that can't be dug
empty = set()  # areas with no ore left

while not API.StopRequested and not trained():
    tool = find_item(TOOLS)
    if not tool:
        API.SysMsg("Out of tools!", 33)
        break
    rock = next_rock()
    if not rock:
        API.SysMsg("No rock came within reach, so the script stopped.", 33)
        break
    API.ClearJournal()
    API.UseObject(tool.Serial)
    if not API.WaitForTarget(timeout=3):
        continue
    if rock.__class__ == "ApiStatic":
        API.Target(rock.X, rock.Y, rock.Z, rock.Graphic)
    else:
        API.Target(rock.X, rock.Y, rock.Z)
    answer = wait_for([OUT_OF_ORE] + CANT_DIG, DELAY)
    if answer == OUT_OF_ORE:
        empty.add(area(rock))
    elif answer:
        skipped.add(key(rock))
