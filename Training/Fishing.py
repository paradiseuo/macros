# Fishing
#
# Needs: a fishing pole, on a boat in open water.
#
# It casts at the targeted water, and sails a few tiles forward whenever the fish stop biting.

import API

SKILL = "Fishing"
STOP_AT = 100.0
DELAY = 7.0  # seconds for one cast to finish
MOVE_TILES = 8  # tiles to sail when the fish stop biting


def ask(message):
    """Ask for a target, and stop the script if there isn't one."""
    API.SysMsg(message)
    serial = API.RequestTarget(60)
    if not serial:
        API.SysMsg("Nothing was targeted, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return serial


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


pole = ask("Target the fishing pole")
API.SysMsg("Target open water a few tiles from the boat")
water = API.RequestAnyTarget(60)
if not water:
    API.SysMsg("Nothing was targeted, so the script stopped.", 33)
    API.Stop()
    API.Pause(5)  # the stop lands here

# Kept as a distance from the character, since the boat moves
water_x = int(water.X) - int(API.Player.X)
water_y = int(water.Y) - int(API.Player.Y)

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
