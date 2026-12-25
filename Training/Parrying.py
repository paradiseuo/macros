# Parrying
#
# Needs: a shield equipped, a swarm of weak monsters, and bandages.
#
# It keeps the character bandaged while the monsters do the rest.

import API

SKILL = "Parry"  # part of the name is enough
STOP_AT = 100.0
BANDAGE = 0x0E21  # bandage graphic
HEAL_BELOW = 0.8  # bandage below 80% of hit points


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
    """Seconds a bandage on oneself takes, which depends on Dexterity."""
    return 16.6 - 0.06 * min(API.Player.Dexterity, 100) + 0.5


def bandage_self():
    """Start a bandage. Returns False once they run out."""
    bandage = API.FindType(BANDAGE, API.Backpack)
    if not bandage:
        API.SysMsg("Out of bandages!", 33)
        return False
    API.UseObject(bandage.Serial)
    if API.WaitForTarget(timeout=2):
        API.TargetSelf()
        API.CreateCooldownBar(bandage_time(), "Bandage", 33)
        API.Pause(bandage_time())
    return True


API.SysMsg("Stand in a swarm of weak monsters with a shield equipped")

while not API.StopRequested and not trained():
    player = API.Player
    if player.IsDead:
        break
    if player.Hits < player.HitsMax * HEAL_BELOW and not bandage_self():
        break
    API.Pause(0.5)
