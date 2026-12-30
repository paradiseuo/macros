# Snooping
#
# Peeks into a townsperson's pack over and over.
#
# Join the Thieves' Guild first, and stand beside a townsperson. Every peek costs 4 Karma.

import API

SKILL = "Snooping"
STOP_AT = 100.0
DELAY = 1.1  # seconds between peeks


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


person = ask("Target the townsperson")

while not API.StopRequested and not trained():
    if not API.FindMobile(person):
        person = ask("They're gone. Target another townsperson")
    pack = API.FindLayer("Backpack", person)
    if pack:
        API.UseObject(pack.Serial)
    API.Pause(DELAY)
