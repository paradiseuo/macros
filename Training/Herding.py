# Herding
#
# Herds a creature to the spot it already stands on, over and over.
#
# Bring a shepherd's crook, and find a creature close to your skill. Restart it to pick a harder
# one as you improve.

import API

SKILL = "Herding"
STOP_AT = 100.0
DELAY = 1.1  # seconds between attempts
CROOKS = [0x0E81, 0x0E82]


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


def use_on(serial, *targets):
    """Use an item, then answer each target it asks for."""
    API.UseObject(serial)
    for target in targets:
        if not API.WaitForTarget(timeout=3):
            return False
        API.Target(target)
        API.Pause(0.2)
    return True


crook = find_item(CROOKS) or ask("Target the shepherd's crook")
creature = ask("Target the creature to herd")

while not API.StopRequested and not trained():
    if not API.FindMobile(creature):
        creature = ask("That creature is gone. Target another")
    use_on(crook, creature, creature)  # what to herd, then where: the ground under it
    API.Pause(DELAY)
