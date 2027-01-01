# Guide: what is not obvious

The things one would not find by looking. Every key and setting: [README.md](README.md). Or ask an agent: "Read
~/.local/share/hcgui/GUIDE.md and README.md, then answer my questions about hcGUI."

## Every day

- **`option+space` goes to the next agent that needs you**, from anywhere in the window, also while typing in a
  terminal. Pressed again, the one after it. Blocked and failed agents first, then finished ones.
- **Shown means read.** A finished agent leaves Needs you once its terminal was shown for a moment. A blocked one stays until it is
  answered.
- **The sidebar's keys work while it has the keyboard:** click a heading, such as `spaces`. A click on a row shows that
  terminal and gives the keyboard to it. `i`, or a click on `(i)` at the bottom, lists the keys.
- **Speak, and it speaks back; type, and it stays silent.** With OpenWhisperer on this Mac, the setup in README (Voice) and voice on (`l`): the answer to a
  prompt dictated to Claude Code or Pi is read aloud when the agent finishes, also behind another tab: then with who speaks first, its own
  name or its space's. `p` reads the last answer again. Voice in an agent's menu
  picks who speaks: one voice for each role, or for one agent.
- **Closing a window ends nothing.** Terminals and agents run on in herdr-core; the next window shows them again. Only End
  terminal, Delete space and Close end something, each after a `y`.
- **`t` on a space shows its team:** who works in which folder, on which branch, and why a blocked one waits. Two
  agents in one folder are easy to miss anywhere else.
- **A file dropped on the window goes to the machine of the shown terminal**, not only its path. A path the other way:
  a click on the folder below the tabs, then on the file copies its path.
- **Text:** a drag selects and copies. Scrolled back with the wheel, `q` returns to the end.

## The screen

- Tabs can be dragged into another order. The line above `agents`, the sidebar's edge and the edge of a right pane can be
  dragged too.
- Four sections can be hidden, and come back by the same key: `v` servers, `g` agents, `w` dev servers, `u` usage lines.
  The servers are hidden until `v` shows them, and with them the agents of every machine but the home machine.
  A hidden section's Show is also in the menu of every sidebar row.
- `z` gives the whole window to the terminal. The line on top, `‹ back`, ends it with a click.
- `c` folds the sidebar to a strip of dots, a second `c` hides it. `›` in the tab bar brings it back.
- Two windows show two terminals side by side. Names, order and hidden sections are the same in both.

## What the colours do not say

- **Grey, hollow dot on an agent:** it reports no status. Claude Code needs 2.1.295 or newer and must run in a herdr-core
  terminal, without `CLAUDE_CODE_DISABLE_TERMINAL_TITLE`.
- **Cyan:** the agent waits for its subscription's limit to reset. Nothing to answer. For all agents of a
  subscription it needs the [subscription lines](SETUP-USAGE.md); without them, only an agent that says itself
  that its limit is reached shows it.
- **A space's dot is its most urgent agent's.** Red on a space: look inside.
- **Red line about the keychain:** Claude Code on that machine cannot read its login and bills the API instead. Click
  the line, then type `security unlock-keychain` in the terminal it shows: it asks for the password itself.

## Which space a terminal is in

Its own label `space`, else its parent's space, else its folder: `~/dev/<name>/…` is the space `<name>`. A `cd` does not move
it; Move to space sets the label. Renaming a space, a server or a terminal changes only what hcGUI shows: in `hc` commands
the old name counts.

## What agents can do here

An agent in a herdr-core terminal can use these. It knows them only when told: copy the part below into its instructions
(Claude Code: `~/.claude/CLAUDE.md`), for all or for one project.

```markdown
## hcGUI
- My terminal is `$HC_TERMINAL_ID`. `hc ls --json` lists all terminals, `hc get <terminal>` shows one with its labels.
- A shell the user should see beside mine, in the right pane: `hc run --bg --label pane=right zsh`. One per terminal:
  use the one that is open. Read it with `hc read <terminal>`, type with `hc send <terminal> "<command>"`.
- Builds, tests and servers: `hc run --bg` without that label. They become tabs.
- Move a terminal to another space: `hc label <terminal> space=<name>`. Give it a role:
  `hc label <terminal> role=agent:<name>`, or in words, `role="<words>"`. hcGUI shows it within 30 seconds.
- Waiting for the user: ask, and end the turn. The user sees it under "needs you".
```

- **Roles.** A role stays with the terminal through `/clear` and compaction. Four come with hcGUI, for a team with a
  tech lead: [Role assignment](README.md#role-assignment).
- **Set up by an agent.** [AGENTS.md](AGENTS.md) for the installation, [SETUP-USAGE.md](SETUP-USAGE.md) for the
  subscriptions.
