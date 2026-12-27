# Discordance
#
# Needs: an instrument, and spares, in the backpack, and a monster close to the bard's skill.
#
# It asks for another monster when the first is gone. Restart it to pick a tougher one as the
# skill rises.

import API

SKILL = "Discordance"
STOP_AT = 100.0
DELAY = 5.2  # the wait after a failure, plus a little slack


def ask(message):
    """Ask for a target, and stop the script if there isn't one."""
    API.SysMsg(message)
    serial = API.RequestTarget(60)
    if not serial:
        API.SysMsg("Nothing was targeted, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return serial


def ask_type(message):
    """Ask for an item and return its graphic, so spares of the same kind work too."""
    item = API.FindItem(ask(message))
    if not item:
        API.SysMsg("That isn't an item, so the script stopped.", 33)
        API.Stop()
        API.Pause(5)  # the stop lands here
    return item.Graphic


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


def use_bard_skill():
    """Use the skill, answering the server if it asks for an instrument first."""
    API.ClearJournal()
    API.UseSkill(SKILL)
    if not API.WaitForTarget(timeout=3):
        return False
    API.Pause(0.2)
    if API.InJournal("instrument shall you play"):
        instrument = API.FindType(instrument_type, API.Backpack)
        if not instrument:
            API.SysMsg("Out of instruments!", 33)
            API.Stop()
            API.Pause(5)  # the stop lands here
        API.Target(instrument.Serial)
        return API.WaitForTarget(timeout=3)
    return True


instrument_type = ask_type("Target the instrument")
monster = ask("Target a monster close to your skill")

while not API.StopRequested and not trained():
    if not API.FindMobile(monster):
        monster = ask("That monster is gone. Target another")
    if use_bard_skill():
        API.Target(monster)
    API.Pause(DELAY)
