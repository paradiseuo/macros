# Forensic Evaluation
#
# Examines a corpse or a creature over and over.
#
# Stand by a fresh corpse until 36 skill. After that, any person or creature works, such as a pet.

import API

SKILL = "Forensic"  # part of the name is enough
STOP_AT = 100.0
CORPSES_UNTIL = 36.0
DELAY = 1.1  # the skill's timer in seconds, plus a little slack
REACH = 8  # tiles


def ask(message):
    """Ask for a target, and stop the script if there isn't one."""
    API.SysMsg(message)
    serial = API.RequestTarget(60)
    if not serial:
        API.SysMsg("Nothing was targeted, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return serial


def find_creature():
    """Return the nearest person or creature that can be studied, or None."""
    for mobile in API.GetAllMobiles(distance=REACH, isGhost=False):
        if mobile.Serial != API.Player.Serial and mobile.Notoriety != API.Notoriety.Invulnerable:
            return mobile.Serial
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


def needs_corpse():
    skill = API.GetSkill(SKILL)
    return bool(skill) and skill.Value < CORPSES_UNTIL


def find_target():
    """Return the nearest corpse or creature, whichever the skill needs, and ask when there's none."""
    if needs_corpse():
        corpse = API.NearestCorpse(REACH)
        return corpse.Serial if corpse else ask("Target a fresh corpse")
    return find_creature() or ask("Target a person or a creature, such as a pet")


on_corpses = needs_corpse()
target = find_target()

while not API.StopRequested and not trained():
    gone = not API.FindMobile(target) and not API.FindItem(target)
    if gone or on_corpses != needs_corpse():
        on_corpses = needs_corpse()
        target = find_target()
    API.UseSkill(SKILL)
    if API.WaitForTarget(timeout=2):
        API.Target(target)
    API.Pause(DELAY)
