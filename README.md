# ParadiseUO Macros
Macros for *Paradise*, run straight from the game: open Macro Scripts, choose `Macro Library`, find a macro, and press `Run`.

- `Training`: one macro for each skill, named after it
- `Utility`: macros for everyday play

The client reads whatever is on `main`, so a change reaches players within about 10 minutes of being merged.

## Writing a Macro
- Each folder is a group in the Macro Library, and each file's name is what players see.
- The comment at the top says what the macro needs.
- A macro runs without any editing. It asks for targets in game, and settings that some players may want to change go at the top.
- Macros run on [Legion scripting](https://tazuo.org/legion/legionapi/), which uses Python 3.4, so newer syntax such as f-strings won't pass the check.
- Every loop is `while not API.StopRequested:` with an `API.Pause` in it, so `Stop` works.
- Each macro stands alone. Helpers such as `ask` and `trained` are copied into every file that uses them, so a fix to one goes in all of them.
