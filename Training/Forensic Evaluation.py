# Forensic Evaluation
#
# Needs: a fresh corpse below 36 skill. From 36 on, any person or creature works, such as a pet.

import API

SKILL = "Forensic"  # part of the name is enough
STOP_AT = 100.0
CORPSES_UNTIL = 36.0
DELAY = 1.1  # the skill's timer in seconds, plus a little slack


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


def needs_corpse():
    skill = API.GetSkill(SKILL)
    return bool(skill) and skill.Value < CORPSES_UNTIL


def ask_for_target():
    if needs_corpse():
        return ask("Target a fresh corpse")
    return ask("Target a person or a creature, such as a pet")


on_corpses = needs_corpse()
target = ask_for_target()

while not API.StopRequested and not trained():
    gone = not API.FindMobile(target) and not API.FindItem(target)
    if gone or on_corpses != needs_corpse():
        on_corpses = needs_corpse()
        target = ask_for_target()
    API.UseSkill(SKILL)
    if API.WaitForTarget(timeout=2):
        API.Target(target)
    API.Pause(DELAY)
