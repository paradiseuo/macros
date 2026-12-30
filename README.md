# ParadiseUO Scripts
Scripts for *Paradise*, run straight from the game: open `Scripts` on the menu bar, find a script under `Skill Training` or `Utility`, and press `Play`.

- `Training`: one script for each skill, named after it
- `Utility`: scripts for everyday play

The client reads whatever is on `main`, so a change reaches players within about 10 minutes of being merged.

## Writing a Script
- Each file's name is what players see. A script named after a skill is listed under `Skill Training`, in that skill's category, and any other under its folder's name, such as `Utility`.
- The comment at the top has the script's name, what it does, and how to use it, with an empty `#` between each. The Scripts window shows the last two beside the name, so keep them short, and put anything that could hurt the player or destroy an item in them.
- A script runs without any editing. It asks for targets in game, and settings that some players may want to change go at the top.
- Every command is listed in the [script reference](https://github.com/paradiseuo/client/blob/main/src/ClassicUO.Client/LegionScripting/docs/LegionAPI.md). Scripts use Python 3.4, so the check refuses newer syntax.
- Every loop is `while not API.StopRequested:` with an `API.Pause` in it, so `Stop` works.
- Each script stands alone. Helpers such as `ask` and `trained` are copied into every file that uses them, so a fix to one goes in all of them.
