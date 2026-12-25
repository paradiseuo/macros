# Auto Bandage
#
# Needs: bandages in the backpack.
#
# It bandages the character whenever it's hurt, and cures poison once Healing and Anatomy are
# both 60.
# It waits while the character is hidden, dead, or choosing a target, so it never gives away a
# hiding spot or steals a cursor.

import API

BANDAGE = 0x0E21  # bandage graphic
HEAL_BELOW = 0.9  # bandage below 90% of hit points
CURE_SKILL = 60  # Healing and Anatomy needed to cure poison
LOW_STACK = 20  # warn once when this few are left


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


def skill_value(name):
    skill = API.GetSkill(name)
    return skill.Value if skill else 0


def needs_bandage(player):
    if player.IsPoisoned:  # a poisoned character can only be cured, not healed
        return skill_value("Healing") >= CURE_SKILL and skill_value("Anatomy") >= CURE_SKILL
    return player.Hits < player.HitsMax * HEAL_BELOW


API.SysMsg("Auto Bandage is on")
warned = False

while not API.StopRequested:
    player = API.Player
    busy = player.IsDead or player.IsHidden or API.HasTarget()
    if not busy and needs_bandage(player):
        if not bandage_self():
            break
        bandages = API.FindType(BANDAGE, API.Backpack)
        if bandages and bandages.Amount <= LOW_STACK and not warned:
            warned = True
            API.SysMsg("Only %d bandages left!" % bandages.Amount, 33)
    API.Pause(0.25)
