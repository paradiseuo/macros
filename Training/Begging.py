# Begging
#
# Begs from the nearest townsperson each time you press F1.
#
# Stand near townsfolk and press F1. It doesn't beg on its own.

import API

SKILL = "Begging"
STOP_AT = 100.0
KEY = "F1"
RANGE = 5  # tiles to look for someone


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


def beg():
    person = API.NearestMobile([API.Notoriety.Innocent], RANGE)
    if not person:
        API.SysMsg("Nobody is close enough")
        return
    API.UseSkill(SKILL)
    if API.WaitForTarget(timeout=3):
        API.Target(person.Serial)


API.OnHotKey(KEY, beg)
API.SysMsg("Press %s to beg from the nearest townsperson" % KEY)

while not API.StopRequested and not trained():
    API.ProcessCallbacks()  # runs beg() when the key is pressed
    API.Pause(0.1)
