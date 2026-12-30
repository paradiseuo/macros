# Musicianship
#
# Plays an instrument over and over.
#
# Bring an instrument. Playing doesn't wear it out.

import API

SKILL = "Musicianship"
STOP_AT = 100.0
DELAY = 1.1  # seconds between songs
INSTRUMENTS = [0x0EB1, 0x0EB2, 0x0EB3, 0x0E9C, 0x0E9D, 0x0E9E]  # harps, lute, drum, and tambourines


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


instrument = find_item(INSTRUMENTS) or ask("Target the instrument")

while not API.StopRequested and not trained():
    API.UseObject(instrument)
    API.Pause(DELAY)
