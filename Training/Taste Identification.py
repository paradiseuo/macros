# Taste Identification
#
# Tastes the same food over and over.
#
# Bring a piece of food, which is never used up.

import API

SKILL = "Taste Id"  # part of the name is enough
STOP_AT = 100.0
DELAY = 1.1  # the skill's timer in seconds, plus a little slack
FOODS = [
    0x103B, 0x098C,  # bread
    0x097B, 0x097C, 0x097D, 0x097E,  # fish steak and cheese
    0x0979, 0x0976, 0x09C0, 0x09C9, 0x09F2, 0x09B7, 0x09BB, 0x1608, 0x160A,  # meat
    0x09B6, 0x1040, 0x1041, 0x09E9, 0x09EB, 0x160B,  # eggs, pizza, pies, and sweets
    0x09D0, 0x09D1, 0x09D2, 0x0994, 0x171F, 0x1721,  # fruit
    0x0C5C, 0x0C64, 0x0C66, 0x0C70, 0x0C74, 0x0C78, 0x0C81,  # vegetables and melons
]


def ask(message):
    """Ask for a target, and stop the script if there isn't one."""
    API.SysMsg(message)
    serial = API.RequestTarget(60)
    if not serial:
        API.SysMsg("Nothing was targeted, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return serial


def find_food():
    """Return a piece of food from the backpack, or None."""
    for graphic in FOODS:
        food = API.FindType(graphic, API.Backpack)
        if food:
            return food.Serial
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


target = find_food() or ask("Target a piece of food")

while not API.StopRequested and not trained():
    if not API.FindMobile(target) and not API.FindItem(target):
        target = find_food() or ask("The target is gone. Target a piece of food")
    API.UseSkill(SKILL)
    if API.WaitForTarget(timeout=2):
        API.Target(target)
    API.Pause(DELAY)
