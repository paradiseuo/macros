# Cut Kindling
#
# Needs: a dagger or another knife, in hand or in the backpack.
#
# Stand within 2 tiles of a tree. It cuts the nearest one until the wood runs out, then any other
# in reach, and stops when there's nothing left to cut.

import API

REACH = 2  # tiles
DELAY = 0.1  # seconds between cuts
KNIVES = [
    0x0F51, 0x0F52,  # dagger
    0x0EC4, 0x0EC5,  # skinning knife
    0x13F6, 0x13F7,  # butcher knife
    0x0EC2, 0x0EC3,  # cleaver
]

NO_WOOD = "not enough wood"
REFUSED = ["can't use a bladed item", "too far away", "cannot be seen", "can not be seen"]


def find_knife():
    """Return a knife from the hand or the backpack, or None."""
    held = API.FindLayer("OneHanded")
    if held and held.Graphic in KNIVES:
        return held
    for graphic in KNIVES:
        knife = API.FindType(graphic, API.Backpack)
        if knife:
            return knife
    return None


def nearest_tree(skipped):
    """Return the closest piece of a tree in reach that isn't skipped, trunks before leaves."""
    x, y = API.Player.X, API.Player.Y
    best, best_rank = None, None
    for piece in API.GetStaticsInArea(x - REACH, y - REACH, x + REACH, y + REACH):
        if not piece.IsTree or key(piece) in skipped:
            continue
        rank = (max(abs(piece.X - x), abs(piece.Y - y)), 0 if piece.IsImpassible else 1)
        if best is None or rank < best_rank:
            best, best_rank = piece, rank
    return best


def key(piece):
    return (piece.X, piece.Y, piece.Z, piece.Graphic)


skipped = set()
cuts = 0

while not API.StopRequested:
    knife = find_knife()
    if not knife:
        API.SysMsg("No knife in your hand or backpack.", 33)
        break

    tree = nearest_tree(skipped)
    if not tree:
        API.SysMsg("No tree with wood left in reach. Cuts made: %d" % cuts, 33)
        break

    API.ClearJournal()
    API.UseObject(knife.Serial)
    if API.WaitForTarget(timeout=3):
        API.Target(tree.X, tree.Y, tree.Z, tree.Graphic)
        API.Pause(DELAY)
        if API.InJournal(NO_WOOD) or API.InJournalAny(REFUSED):
            skipped.add(key(tree))
        else:
            cuts += 1
    else:
        API.Pause(DELAY)
