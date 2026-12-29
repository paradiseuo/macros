# Kindling
#
# Needs: a dagger or another knife, in hand or in the backpack.
#
# Stand within 2 tiles of a tree. It cuts the nearest one until the wood runs out, then any other
# in reach, and stops when there's nothing left to cut.

import API

REACH = 2  # tiles
KNIVES = [
    0x0F51, 0x0F52,  # dagger
    0x0EC4, 0x0EC5,  # skinning knife
    0x13F6, 0x13F7,  # butcher knife
    0x0EC2, 0x0EC3,  # cleaver
]

# What the game answers to a cut
GOT_SOME = "kindling into your backpack"
PACK_FULL = "can't place any kindling"
TREE_DONE = ["not enough wood", "can't use a bladed item", "too far away", "not be seen", "cannot be seen"]
TOO_SOON = "must wait to perform"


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


def key(piece):
    return (piece.X, piece.Y, piece.Z, piece.Graphic)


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


def wait_for(messages, cursor=False):
    """Wait up to 3 seconds for the game to answer, however slow the connection is.

    Returns the message that came, "cursor" for a target cursor when that's wanted, or None.
    """
    for _ in range(60):
        if cursor and API.HasTarget():
            return "cursor"
        for message in messages:
            if API.InJournal(message):
                return message
        if API.StopRequested:
            return None
        API.Pause(0.05)
    return None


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
    if wait_for([TOO_SOON], cursor=True) != "cursor":
        API.Pause(0.1)
        continue

    API.Target(tree.X, tree.Y, tree.Z, tree.Graphic)
    answer = wait_for([GOT_SOME, PACK_FULL] + TREE_DONE)
    if answer == GOT_SOME:
        cuts += 1
    elif answer == PACK_FULL:
        API.SysMsg("Your backpack is full. Cuts made: %d" % cuts, 33)
        break
    elif answer:
        skipped.add(key(tree))
    API.Pause(0.05)
