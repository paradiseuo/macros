# Provocation
#
# Sets two monsters on each other over and over.
#
# Bring an instrument and spares, and find two monsters. WARNING: watch it while it runs, since
# the winner may come looking for you.

import API

SKILL = "Provocation"
STOP_AT = 100.0
DELAY = 5.2  # the wait after any attempt, plus a little slack
RETRY = 1  # each recent success makes the next song wait longer, so keep asking
INSTRUMENTS = [0x0EB1, 0x0EB2, 0x0EB3, 0x0E9C, 0x0E9D, 0x0E9E]  # harps, lute, drum, and tambourines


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


def ask_for_song():
    """Use the skill, and return True once the target cursor comes, or False if it's refused.

    Either answer can take a moment on a slow connection, so this waits up to 3 seconds for one.
    """
    API.ClearJournal()
    API.UseSkill(SKILL)
    for _ in range(60):
        if API.HasTarget():
            return True
        if API.InJournal("to play that song again") or API.StopRequested:
            return False
        API.Pause(0.05)
    return False


def use_bard_skill():
    """Use the skill, answering the server if it asks for an instrument first."""
    while not ask_for_song():
        if API.StopRequested or not API.InJournal("to play that song again"):
            return False
        API.Pause(RETRY)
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


API.SysMsg("Keep an eye on this one: the winner may come for you", 33)
instrument_type = find_only(INSTRUMENTS, "Target the kind of instrument to play").Graphic
first = ask("Target the first monster")
second = ask("Target the second monster")

while not API.StopRequested and not trained():
    if not API.FindMobile(first):
        first = ask("The first monster is gone. Target another")
    if not API.FindMobile(second):
        second = ask("The second monster is gone. Target another")
    if use_bard_skill():
        API.Target(first)
        API.Pause(0.2)
        if API.WaitForTarget(timeout=3):
            API.Target(second)
    API.Pause(DELAY)
