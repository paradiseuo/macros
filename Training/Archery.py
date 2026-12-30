# Archery
#
# Shoots your own pet, and bandages it whenever it gets low.
#
# Hold a bow or a crossbow in hand, and bring a pet of your own and a lot of bandages. Bring
# plenty of arrows or bolts too.

import API

SKILL = "Archery"
STOP_AT = 100.0
BANDAGE = 0x0E21  # bandage graphic
HEAL_BELOW = 0.7  # bandage it below 70% of its hit points


def ask(message):
    """Ask for a target, and stop the script if there isn't one."""
    API.SysMsg(message)
    serial = API.RequestTarget(60)
    if not serial:
        API.SysMsg("Nothing was targeted, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return serial


def find_follower(is_person, message):
    """Return one's own pet nearby, and ask when there's none or more than one."""
    followers = [
        mobile
        for mobile in API.GetAllMobiles(distance=10, isGhost=False)
        if mobile.IsRenamable and mobile.IsHuman == is_person and mobile.Serial != API.Player.Serial
    ]
    if len(followers) != 1:
        return ask(message)
    API.SysMsg("Training on %s" % followers[0].Name)
    return followers[0].Serial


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


def bandage_time():
    """Seconds a bandage on someone else takes, which depends on Dexterity."""
    dexterity = API.Player.Dexterity
    if dexterity >= 100:
        return 3.5
    if dexterity >= 40:
        return 4.5
    return 5.5


partner = find_follower(False, "Target the pet to train on")
API.SetWarMode(True)
API.Attack(partner)

while not API.StopRequested and not trained():
    mobile = API.FindMobile(partner)
    if not mobile:
        API.SysMsg("The pet is gone!", 33)
        break
    if mobile.Hits < mobile.HitsMax * HEAL_BELOW:
        bandage = API.FindType(BANDAGE, API.Backpack)
        if not bandage:
            API.SysMsg("Out of bandages!", 33)
            break
        API.UseObject(bandage.Serial)
        if API.WaitForTarget(timeout=2):
            API.Target(partner)
            API.Pause(bandage_time())
        API.Attack(partner)  # keep swinging
    API.Pause(0.5)

API.SetWarMode(False)
