# Poisoning
#
# Poisons a stack of arrows or bolts over and over.
#
# Bring a stack of them, and a stack of poison potions that succeed about half the time.

import API

SKILL = "Poisoning"
STOP_AT = 100.0
DELAY = 10.2  # the skill's timer in seconds, plus a little slack
POISON = 0x0F0A
AMMUNITION = [0x0F3F, 0x1BFB]  # arrows and bolts


def ask(message):
    """Ask for a target, and stop the script if there isn't one."""
    API.SysMsg(message)
    serial = API.RequestTarget(60)
    if not serial:
        API.SysMsg("Nothing was targeted, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return serial


def find_only(graphics, message):
    """Return the item when only one kind of it is in the backpack, and ask which otherwise."""
    kinds = {}
    for graphic in graphics:
        for item in API.FindTypeAll(graphic, API.Backpack):
            kinds.setdefault((item.Graphic, item.Hue), item)
    if len(kinds) == 1:
        return list(kinds.values())[0]
    item = API.FindItem(ask(message))
    if not item:
        API.SysMsg("That isn't an item, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return item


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


potion = find_only([POISON], "Target the strength of poison to use")
ammunition = find_only(AMMUNITION, "Target the arrows or bolts").Serial
potion_type, potion_hue = potion.Graphic, potion.Hue  # strengths differ by hue

while not API.StopRequested and not trained():
    potion = API.FindType(potion_type, API.Backpack, hue=potion_hue)
    if not potion:
        API.SysMsg("Out of potions!", 33)
        break
    API.UseSkill(SKILL)
    if API.WaitForTarget(timeout=2):
        API.Target(potion.Serial)
        API.Pause(0.2)
        if API.WaitForTarget(timeout=2):
            API.Target(ammunition)
    API.Pause(DELAY)
