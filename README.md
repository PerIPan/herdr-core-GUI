# hcGUI

<p>
  <img src="docs/screenshot-dark.png" width="49%" alt="An hcGUI window in Ghostty, dark theme: sidebar, tab bar and an agent's terminal, with made-up data">
  <img src="docs/screenshot-light.png" width="49%" alt="The same window in a light theme">
</p>

A sidebar and a tab bar for herdr-core terminals and coding agents, in one Ghostty window on macOS.

Python 3 standard library, shell and tmux: no Python packages, no daemon, no network port of its own, no admin
rights asked. Machines and agents in the images are made up.

## What it is, and what it is not

- **A front end for herdr-core.** herdr-core (`hc`) keeps terminals and coding agents running on this Mac and on
  machines reached over SSH. hcGUI lists them and shows one at a time, through `hc attach`.
- **Not herdr-core.** herdr-core is a separate project, [herdrdev/herdr-core](https://github.com/herdrdev/herdr-core),
  and hcGUI is not made by its authors.
- **Not a terminal.** Ghostty draws the window; a tmux of the window's own splits it into sidebar, tab bar and view.
- **No connection of its own.** Every machine is reached through `hc`. The only other things opened: in the default
  browser, a dev server's page (a click or enter on its row) or OpenWhisperer's page on GitHub (a click on its
  link); and [voice](#voice), which talks to OpenWhisperer, a program on the same Mac, at an address only that Mac
  itself reaches. OpenWhisperer is called only while voice is switched on, once more to end what it still speaks
  when voice is switched off, for `p`, and for Voice in an agent's menu.

## Features

- **Spaces.** The home machine's terminals, grouped by project.
- **Servers.** Every machine `hc machine ls` knows, as `user@host`. Hidden until shown (`v`), and with them the
  agents of every machine but the home machine, also this Mac's when a server is the home machine: such an agent
  is then listed only under Needs you, while it needs you.
- **Agents with live status.** `idle`, `working`, `at limit`, `done`, `blocked`, `error`, each a coloured dot (no word on the
  row), read every 2 seconds. Listed by space, and by server while the servers are shown: a heading only for two or more agents; a single agent on one row, with its
  space dim after its name (`notes² · docs`). One blank row between two groups.
- **Needs you.** A section below the dev servers for agents `blocked`, in `error`, or `done` and not shown since.
  Present only while it has a row; the rows above it never move. Such an agent leaves the agents list until it no longer needs you. `option+space` shows the next one from anywhere in the window.
- **Claude Code started from a shell.** `claude` typed in a terminal's shell is listed as an agent too, named
  Claude Code in the tab bar (found as the terminal's foreground program, every 30 seconds).
- **Account marks.** `¹ ² ³` after a Claude Code agent name the Claude login it bills, from the terminal's label
  `account` and `HCGUI_MARKS`.
- **5-hour usage.** One dim line per Claude subscription at the bottom of the sidebar: name, mark, share of its
  5-hour window used (`work²  71%`). Red from 95%. Read every 10 minutes. Needs the
  [setup below](#5-hour-usage).
- **Keychain warning.** One red line while the home machine's login keychain is locked: Claude Code there cannot
  read its login and bills the API instead. Checked at the start, then every 4 hours, and at once on `r`; while
  locked, every minute. Read-only: hcGUI never unlocks the keychain and never asks for a password. A click on the
  line shows the home machine's terminal named `unlock`, whatever runs in it, or starts a shell of that name
  there. Nothing is typed into it: `security unlock-keychain` typed there asks for the password itself.
- **Dev servers.** Pages served on the home machine, one row per port: by `node`, and by any program whose port
  `tailscale serve --tcp` opens to your Tailscale network. Checked every 60 seconds: a page that stops leaves the
  list. A click opens the page.
- **Role assignment.** In a Claude Code agent's menu: a role picked from a list, the agent files
  (`.claude/agents`) of its project and of its account, or written in one's own words. The agent gets it with its next prompt
  and again after `/clear` and compaction; nothing is typed into its terminal. Shown below the tabs. Needs the
  [setup below](#role-assignment). Four roles for a small team come with it: tech lead, architect, product owner, developer.
- **Voice.** With [OpenWhisperer](https://github.com/PerIPan/OpenWhisperer) on this Mac: a prompt dictated to Claude Code
  or Pi is answered aloud, in one or two sentences; a typed one never. Spoken when the agent finishes, also behind
  another tab: then with who speaks first. Off until switched on (`l`).
  Needs the [setup below](#voice).
- **Menus.** A right click on a sidebar row opens its menu; a right click on another row opens that row's menu at
  once. A right click on a tab, or in the shown terminal, opens its menu at the pointer: New terminal, Split right,
  Files, Rename, Move to space, Close.
  `shift+F10` opens the menu of whatever has the keyboard, as a right click there. A row's menu hides only its own
  section (Hide agents on an agent); a hidden section's Show is in the menu of every sidebar row.
- **Active folder.** The line below the tabs names the folder the shown terminal's program runs in, not the one it
  was started in, and follows a `cd` within a few seconds. Split right opens there too. A space does not change with
  it.
- **Files.** The tree of that folder, in a window over hcGUI: a click on the folder below the tabs, Files in a tab's
  menu, or `f` in the tab bar. Also for a terminal on another machine. Enter or a click opens a folder; on a file it
  copies the full path to the clipboard of the Mac the window is on, and closes. Only names are read, one folder at a
  time; no file is opened or changed.
- **Team.** The agents of one space, in a window over hcGUI: Show team in the menu of a space or of an agent in it,
  or `t`. Listed by the folder each one works in, with its git branch, the number of changes and how many agents of the
  space share it. For each agent: its role, its status and since when, and the title of its session. A folder with a
  `blocked` or `error` agent comes first, that agent on top, with the reason it gave. Enter or a click shows an agent's
  terminal; `r` sets its role. Nothing is typed into a terminal, and nothing in a folder is changed.
- **Split right.** A shell in a pane right of the shown terminal, started as that terminal's child: the agent
  there finds it in `hc ls` (its `parent`), reads it (`hc read`), types into it (`hc send`, `hc keys`) and gets
  no notes from it. One per terminal: the oldest; a second one is a tab. Shown only beside its terminal, never as a
  tab; it ends with that terminal. A header on top: its name, its folder and `×`. `×`, or
  a right click in it, asks to close it in that header; `y` closes. A width dragged by hand is kept. Old lines are
  not rewrapped to a new width: herdr-core keeps them as they were printed; new lines use the full width. An agent
  opens one itself:
  `hc run --bg --label pane=right zsh`, or `hc label <child> pane=right` for a child it started already. Agents know
  this only when told: put that line in their instructions (Claude Code: `~/.claude/CLAUDE.md`). Started with
  `--no-parent` it is always a tab.
- **Questions in orange.** What a key does (`y closes`, `enter saves`) and the answer being typed; a new space's
  or server's name also on its `+` row.
- **Safe deletes.** Delete space and End terminal list everything that ends and end it on `y`, taken only after
  half a second; any other key cancels. A tab's Close asked from the menu opened with `a` or `shift+F10` waits
  the same half second; asked by a right click, it takes `y` at once. Forget server asks for the server's name to
  be typed first.
- **Drops.** A file dropped on the window reaches the shown terminal as its path. A terminal on another machine
  gets the file itself, copied with `hc put` over herdr-core's own connection; images over 8 MB go as a smaller
  JPEG.
- **One click, fast switching.** A click acts in any pane at once. 18 ms from a click to the new terminal's first
  byte on one machine; network time comes on top.
- **Display names.** Spaces, servers, terminals and subscriptions can be renamed in hcGUI; the names in `hc`
  stay. Kept in `names.json`. A `names.json` that cannot be understood (after an edit by hand) is kept as
  `names.json.bad` when a name is next saved or removed.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/tabmenu-dark.png">
  <img src="docs/tabmenu-light.png" width="650" alt="A right click on the tab server: its menu at the pointer, with New terminal, Split right, Files, Rename, Move to space and Close">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/files-dark.png">
  <img src="docs/files-light.png" width="650" alt="The files window over hcGUI: the folder ~/dev/api on me@mini as a tree, two folders open, the file health.ts selected">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/team-dark.png">
  <img src="docs/team-light.png" width="650" alt="The team window over hcGUI: the four agents of the space api in two folders, with role, status, time and title; the blocked one first, with its reason">
</picture>

## Status needs agents that report it

The dots and Needs you come from the status each program reports to herdr-core. Claude Code 2.1.295 or newer
reports it by itself, also when started from a shell; `hc run` is not needed. Never reported when Claude Code runs
with `CLAUDE_CODE_DISABLE_TERMINAL_TITLE` set: its dot stays grey and it never shows in Needs you. Other programs
show a status only when they report one.

## Requirements

| What | Version |
|------|---------|
| macOS | Its own AppleScript, `lsof`, `security` and `sips` are used |
| Ghostty | 1.3.0 or newer |
| tmux | 3.5 or newer: `brew install tmux`. Tested with 3.8. `~/.tmux.conf` is never read |
| herdr-core | `hc` at `~/.local/bin/hc`, machines added with `hc machine add`. Tested with 0.1.22 |
| Python | `python3` 3.9 or newer with `curses`; the Xcode Command Line Tools' one is enough |
| git | `xcode-select --install` |
| jq | Only for the 5-hour usage (on the home machine), role assignment and voice with Claude Code (on each machine whose agents get roles or answer aloud). Voice with Pi needs none. Part of recent macOS versions |
| Pi | Only for voice with Pi. Tried with 1.12.0 only. A Pi before 1.1.0 reports no status to herdr-core and is not answered aloud |

## Install

```sh
git clone https://github.com/PerIPan/herdr-core-GUI ~/.local/share/hcgui && sh ~/.local/share/hcgui/build.sh
```

Installed by an AI agent: point it to [AGENTS.md](AGENTS.md) first. What is not obvious once it runs, and what your agents
can do in it: [GUIDE.md](GUIDE.md).

`build.sh` checks that Ghostty 1.3.0 or newer, tmux 3.5 or newer, `python3` 3.9 or newer with `curses` and `hc` are
there; the version of herdr-core is not checked. Then it builds `hcGUI.app` in `/Applications` (in
`~/Applications` when that needs admin rights). Each start of the app opens one new Ghostty window. The app runs
the files in `~/.local/share/hcgui`, so the clone stays there.

Update, then close every hcGUI window and start the app again:

```sh
git -C ~/.local/share/hcgui pull && sh ~/.local/share/hcgui/build.sh
```

Another machine that holds the files for the 5-hour usage, role assignment or voice:
`git -C ~/.local/share/hcgui pull` there.

Remove: take the hooks and the status line of hcGUI out of Claude Code's `settings.json` first, if they were set up,
and its extension out of Pi (`rm ~/.pi/agent/extensions/hcgui-voice.ts`, or the same file in the folder
`PI_CODING_AGENT_DIR` names), then:

```sh
rm -rf /Applications/hcGUI.app ~/Applications/hcGUI.app ~/.local/share/hcgui ~/.local/state/hcgui
```

**From hcG-UI.** Update as above. `build.sh` removes the old `hcG-UI.app`; folders and settings stay.
A clone made under the old name keeps working (GitHub forwards it).

**From mmini.** hcGUI was named mmini. Install as above, then remove the old folder
(`rm -rf ~/.local/share/mmini`). `build.sh` moves `~/.local/state/mmini` to `~/.local/state/hcgui` once (names,
widths and choices carry over), removes the old `mmini.app` and lists any `MMINI_` setting still in the shell:
rename each to `HCGUI_`.

## Setup

Most setups need none. `build.sh` ends with what is set and what is left.

| Case | What to set |
|------|-------------|
| Status dots and Needs you | Agents in herdr-core terminals (`hc`, or `claude` typed in one; `hc run` is not needed), Claude Code 2.1.295 or newer, `CLAUDE_CODE_DISABLE_TERMINAL_TITLE` unset: [Status needs agents that report it](#status-needs-agents-that-report-it) |
| Only this Mac | Nothing |
| This Mac and one server (`hc machine add`) | Nothing: the server is the home machine while a terminal runs there |
| One server, this Mac stays the home machine | `export HCGUI_FIRST="this Mac"` in `~/.zshrc` |
| Several servers | `export HCGUI_FIRST=<name>` in `~/.zshrc`: the machine whose terminals become spaces |
| 5-hour usage lines | A `statusLine` per Claude config folder on the home machine: [5-hour usage](#5-hour-usage) |
| Two or more subscriptions | The same `statusLine`, one name per subscription. Marks after agent names: `export HCGUI_MARKS="personal=¹,work=²"`, same names |

A server is the home machine only while a terminal runs there; with none, this Mac is, and its terminals are the
spaces. A new space (`s`) starts on the home server also while nothing runs there; when that server does not answer,
the sidebar says so and nothing is started. From its first terminal on, the server's terminals are the spaces and
this Mac's are listed under Servers.

One subscription gets no mark and no name under the tabs: there is nothing to tell apart. Settings are read when a
window opens: close the windows and start the app again after a change. Every setting: [Settings](#settings).

## 5-hour usage

After each answer, Claude Code hands its status line command the share of the 5-hour window used and its reset
time ([status line input](https://code.claude.com/docs/en/statusline)). `usage.sh` is such a command: it saves the
numbers to `~/.local/state/hcgui/usage/<name>.json` and prints nothing. The status line stays empty. hcGUI reads
the files on the home machine through `hc exec`. No login, no token, no connection of its own.

Set up by an AI agent: tell it to read [SETUP-USAGE.md](SETUP-USAGE.md). By hand:

On the home machine:

1. Put the files there (`build.sh` is not needed there):

   ```sh
   git clone https://github.com/PerIPan/herdr-core-GUI ~/.local/share/hcgui
   ```

   Skip this step when the home machine is this Mac.

2. Add a `statusLine` to each Claude Code config folder's `settings.json`, one name per subscription. In
   `~/.claude/settings.json`:

   ```json
   {"statusLine": {"type": "command", "command": "sh \"$HOME/.local/share/hcgui/usage.sh\" claude"}}
   ```

   A second subscription with its own folder (`CLAUDE_CONFIG_DIR=~/.claude-work`) gets the same line in that
   folder's `settings.json`, with its own name (`work`). Names: 1 to 32 of `A-Z a-z 0-9 . _ -`. A name in
   `HCGUI_MARKS` shows its mark.

   Folders sharing one `settings.json` pick the name by `CLAUDE_CONFIG_DIR`:

   ```json
   {"statusLine": {"type": "command", "command": "case \"${CLAUDE_CONFIG_DIR:-}\" in */.claude-work | */.claude-work/) n=work ;; *) n=claude ;; esac; sh \"$HOME/.local/share/hcgui/usage.sh\" \"$n\""}}
   ```

   The same line sets each terminal's label `account` to that name, once per terminal: the marks and the line
   under the tabs then know the subscription.

   A `statusLine` already there stays: run both, `usage.sh` first (it prints nothing, so the status line shows
   the other command's output):

   ```json
   {"statusLine": {"type": "command", "command": "i=$(cat); printf '%s' \"$i\" | sh \"$HOME/.local/share/hcgui/usage.sh\" claude; printf '%s' \"$i\" | { <the command already there>; }"}}
   ```

3. Send a message in a session of each subscription. Its line shows within 10 minutes, or at once on `r`.

A right click on a line opens its menu: Rename, Refresh, Hide usage. A display name changes only what hcGUI draws.
Hidden (`u`), the files are not read. Off for good with `HCGUI_USAGE=0`.

## Role assignment

A role is the terminal's herdr-core label `role`. Claude Code runs a program at the start of a session and with each
prompt, and adds what it prints to the session ([hooks](https://code.claude.com/docs/en/hooks)). `role.sh` is such
a program: it reads the label with `hc get` and prints the role. No login, no token, no connection of its own.

On each machine and account whose agents should get their roles:

1. Put the files there (this Mac has them already). `role.sh` needs `jq`.

   ```sh
   git clone https://github.com/PerIPan/herdr-core-GUI ~/.local/share/hcgui
   ```

   There already, for the 5-hour usage: `git -C ~/.local/share/hcgui pull`.

2. Add both hooks to `~/.claude/settings.json`, beside the ones already there (and to each other Claude Code config
   folder's `settings.json`):

   ```json
   {"hooks": {
     "SessionStart": [{"hooks": [{"type": "command", "timeout": 5, "command": "[ ! -r \"$HOME/.local/share/hcgui/role.sh\" ] || sh \"$HOME/.local/share/hcgui/role.sh\""}]}],
     "UserPromptSubmit": [{"hooks": [{"type": "command", "timeout": 5, "command": "[ ! -r \"$HOME/.local/share/hcgui/role.sh\" ] || sh \"$HOME/.local/share/hcgui/role.sh\""}]}]
   }}
   ```

3. Right click an agent, Role assignment, pick one. While `role.sh` is not there, or no Claude Code config folder there
   has the hooks, the role is saved and shown, and hcGUI says that Claude Code there does not run `role.sh` yet.

The list: "Write your own…" (up to 500 characters), "No role" while there is one, then the agent files by name:
those directly in `.claude/agents` of the folder Claude Code runs in or of one above it, and in `agents` of the
account's config folders (`~/.claude`, `~/.claude-*`). Not listed: files in subfolders, and names with anything but
`A-Z a-z 0-9 . _ -`. Of two files with one name the project's counts, then the one of the session's own config folder.

Four role files come with hcGUI, in `roles`: `0tech-lead`, `0architect`, `0product-owner` and `0developer`. The `0` puts
them first in the list, and the key `0` jumps there. The tech lead's file tells it to look for the other agents of its
space, to show its plan and wait for an OK, then to brief them with `hc send`, check their work and report; the other
three are told to take a brief only from a terminal with the role `agent:0tech-lead`. Each works alone too. To use them
(files already there with the same name stay as they are):

```sh
mkdir -p ~/.claude/agents && cp -n ~/.local/share/hcgui/roles/*.md ~/.claude/agents/
```

The role is the file's text only: its model and its tools do not apply. Of a file whose text, without the head
between its two `---` lines, is over 9,000 bytes, the agent gets the description and the path. The whole text is
given once per session, and again after `/clear` and compaction; each
other prompt gets one line that names the role. A changed or removed role comes with the next prompt.
By hand: `hc label <terminal> role=agent:<name>`, `role="<words>"`, or `role=` for none.

## Voice

Optional. [OpenWhisperer](https://github.com/PerIPan/OpenWhisperer) is a separate app for the Mac: it types what is said into
the app the dictation was started in, or the one chosen there (App Focus), and speaks, both with models that run on the Mac
itself. hcGUI never gets the sound. The words pass through it only on their way to the terminal, as typed ones do. Until
OpenWhisperer was started once on this Mac there is no sign, menu entry or key of voice in the lists.

- **A dictated prompt is answered aloud, a typed one never**, unless it replaces dictated words deleted there in the 10
  minutes before. The agent ends its answer to a dictated prompt with one line that starts with 🔊, made for the ear: the
  result, then what it needs, if anything. That line is spoken; of one over 250 characters the first whole
  sentences, then "The rest is on the screen." (a single longer sentence: whole, up to 600 characters). An answer
  without one: its first sentence, or "Finished. The answer is on the screen."
- **Spoken when the agent finishes, whichever tab is shown.** From an agent behind another tab, who speaks comes first
  ("From web.", then the answer): its own name, else its space's. Several answers are spoken one after the other. A new
  dictation, also a short press of its key, ends what is being spoken and drops the answers that still wait; so does
  `l`, and so does `p` before it reads. `p` ends only what its own window handed to OpenWhisperer: an answer from
  another window, or another program's text, is spoken first. In OpenWhisperer's hands-free mode the key does
  not: saying "hold on" does. Another tab never does. `p` in an agent's tab reads its last answer again.
- **An agent that stops with a question** to a dictated prompt says what it waits for. A dictated answer to that question
  is part of the same prompt.
- **`l` switches voice on and off**, in every window. While on, the last line of the open sidebar says `voice`: `listening`,
  `speaking`, `muted` (in OpenWhisperer) or `no voice` (OpenWhisperer does not run, or is too old). A click on that word
  switches voice off.
- **`p` reads the shown agent's last answer aloud**, also with voice off. In the menu of an agent or a tab: Read aloud. It
  works once a prompt was dictated there with voice on. Only Claude Code and Pi have an answer to read: with another
  program in the tab, or only the shell, hcGUI says so.
- **A voice for each agent.** In an agent's menu: Voice. The list is OpenWhisperer's English voices, read each time it
  opens, with the cursor on the one in use. A letter goes to a name, and a pick is heard at once in that voice. For an agent whose role is an agent file the pick counts for
  the role: every agent of that role speaks so, kept on this Mac. For any other agent it is kept with its terminal and ends
  with it. Pi has no role: a pick for a Pi is its terminal's. The four roles that come with hcGUI start as: tech lead Heart, architect Vera, product owner Jane, developer
  Alba. `OpenWhisperer's own` is the voice chosen in OpenWhisperer; it also speaks for an agent without a choice. `↓` after
  a voice: not on this Mac yet. OpenWhisperer downloads it when it is first used, so its first line comes late.

Setup:

1. OpenWhisperer 2.2.0 or newer on this Mac. The voice that speaks is the one chosen there, unless an agent has its own
   (Voice in its menu).
2. Claude Code: the two hooks of [role assignment](#role-assignment), steps 1 and 2, on each machine and account whose
   agents should answer aloud. Set up already: `git -C ~/.local/share/hcgui pull` there. Roles and voice do not need
   each other.
3. Pi: hcGUI's extension, on each machine and account whose Pi should answer aloud. The files as in
   [role assignment](#role-assignment), step 1 (`jq` is not needed), then one link:

   ```sh
   mkdir -p ~/.pi/agent/extensions && ln -s ~/.local/share/hcgui/pi/hcgui-voice.ts ~/.pi/agent/extensions/
   ```

   Where `PI_CODING_AGENT_DIR` names another folder for Pi, the link goes into that folder's `extensions`. A Pi
   that runs already loads it with `/reload`, or at its next start. Nothing else is set in Pi: it reports its
   status to herdr-core by itself.
4. `l` in the sidebar.

Check: with voice on, OpenWhisperer 2.2.1 or newer shows hcGUI as Connected in its settings, under Agents, Integrations.

How: for each dictation OpenWhisperer leaves a file on this Mac, named after the SHA-256 (a fingerprint) of the words, and
names the app the words go to. hcGUI watches that folder: a new file wakes it at once. Until OpenWhisperer has made
the folder, hcGUI looks for it 20 times a second. When a file appears, the app is Ghostty and this window is in front,
hcGUI gives the shown
terminal, when Claude Code or Pi runs in it, the label `voice`. The next prompt there takes it off, and the agent is
asked for that line: Claude Code by `role.sh`, Pi by hcGUI's extension. When
OpenWhisperer presses enter itself (Auto-Submit, hands-free), the label holds the fingerprint, and only a prompt of exactly
these words counts. The same when this window got the keyboard only while the words were typed, when the label took
more than a second to arrive (0.3 seconds while the agent works), or when the agent started to work after the
words: enter may have come first. Once the turn has ended,
hcGUI reads the answer through `hc exec`, Claude Code's from the file Claude Code keeps the conversation in, Pi's from
the file the extension leaves (below), and hands the line to
OpenWhisperer, with the name of who speaks in a field of its own (`from`): OpenWhisperer 2.3.0 shows it under its
wave while the line is spoken ("atlas speaks"), 2.2.0 and 2.2.1 read only the line and the voice. Every call names hcGUI as its sender. Paths, links
and commits are named instead of read out ("the file", "the link"); Markdown's marks and some symbols (`|`, `<`,
`>`, `#` and others) are left out, in a command too.

The extension for Pi (`pi/hcgui-voice.ts`) runs inside Pi, on the machine Pi runs on. With each prompt sent in Pi's
own window it asks `hc` for its terminal's label and takes the label off; the prompt waits for `hc`, at most 2 seconds
a call. No other program is called, no connection opened, nothing spoken. The request for the line goes to the
model with that prompt only: not shown in Pi, not kept in its session. Once a prompt was dictated into a terminal,
that terminal's last answer (its last 20,000 characters) is kept in `~/.local/state/hcgui/voice` there, in a file
only its user can read; files not changed for 30 days are removed there when a prompt is dictated. When Pi starts
in that terminal again, and with `/new` or `/resume`, the file gets the last answer of the session that is there
then, none for a new one. Outside a herdr-core terminal, and in Pi's print, JSON and RPC modes, the extension does
nothing: a Pi another agent starts that way has that agent's terminal, and leaves its label and its kept answer alone.

Only the person's own prompts count. A message another agent sends with `hc send`, herdr-core's own note about a
program that ended, and what another extension sends are none: the label waits for the person's prompt. Of several
prompts Pi holds while it works, the dictated one is asked for the line, whichever Pi takes first. Once the dictated
prompt has its answer, what Pi answers after it in the same run (such a message, or a prompt typed before the
dictated one) is not read aloud in its place; when that later part fails, an answer that has its line is still
read aloud. A message
that comes before the dictated prompt has its answer shares the run: the run's last answer is read aloud. A prompt
typed after a dictated one leaves the answer unspoken: the last prompt the person sent counts. With `notes = false`
in herdr-core's settings another agent's message has no sign of its sender, and counts as the person's.

## Keys

Sidebar (`i`, `?` or a click on `(i)` shows the full list, then what the status dots mean, then the keys of voice and
the underlined word `link`; a click on it opens OpenWhisperer's page on GitHub in the browser):

| Key | Action |
|-----|--------|
| up/down, j/k | Move |
| enter | Show the terminal; the keyboard goes to it |
| a, right click | Menu of the row |
| shift+F10 | Menu of whatever has the keyboard: a row, the shown terminal, the right pane (Close) |
| option+space | The next agent that needs you, with the keyboard; also while typing in a terminal, zoomed, or with the sidebar hidden |
| n / s | New shell / new space (a name, or a folder starting with `/` or `~/`) |
| e / d | Rename / delete, end or forget |
| m | Move an agent to another space |
| t | Show the team: the agents of the space |
| v / g / w | Show or hide servers / agents / dev servers |
| u, right click on a usage line | Show or hide the 5-hour usage lines (the right click opens that line's menu) |
| l, a click on its sign | Voice on or off (with OpenWhisperer on this Mac) |
| p | Read the shown agent's last answer aloud (with OpenWhisperer on this Mac); also in the tab bar |
| c / o / q | Fold to a strip, then hide / open again / hide |
| [ ] (also - =) | Line above the agents up or down |
| z | The shown terminal gets the whole window; `‹ back` on top brings the panes back |
| r | Refresh now |

Tab bar: left/right or h/l between tabs, enter or down to the terminal, `a` the shown terminal's menu, `f` its
files, `i` or `?` for its keys. While the sidebar is hidden, `c`, `o` or a click on `›`, the tab bar's top left
corner, brings it back. A tab dragged left or
right keeps its new place, in every window, per space or server; the agents list follows. "Sort by name" in a tab's
menu goes back to the names' order. The line below the tabs
shows the space, the herdr-core id, the subscription and the key hints for a few seconds each time a terminal is
shown, and again after a click on the bar anywhere but a tab or the folder.

Files: up/down or j/k, page up/down, home/end or g/G and the wheel move; enter or a click opens and closes a folder,
or copies a file's path and closes the window; right/left or l/h into a folder and back out; `c` copies the selected
path, a folder's too; `.` shows or hides hidden files; `r` reads the open folders again; esc or `q` closes.

Team: up/down or j/k, page up/down, home/end or g/G and the wheel move; enter or a click shows the agent's terminal and
closes the window; `r` opens the list of roles (enter chooses, a letter jumps to a name, esc goes back); esc or `q`
closes.

Shown terminal: no tmux keys, so ctrl+b and every other key but `shift+F10` and `option+space` reach it. A drag selects and copies; shift+drag is
Ghostty's own selection; the wheel scrolls back (`q` or esc ends it). ctrl+\ detaches.

A menu opened with a right click takes clicks only: in the sidebar, keys typed then go on to the terminal; a tab's
popup takes the keys while it is open (esc or `q` closes it). A menu opened with `a` or `shift+F10` is picked on the
line below the tabs: left/right moves, enter runs, an entry's letter runs it, esc closes.

## Status dots

Every tab, and every agent in the sidebar, has a dot in the colour of its herdr-core status:

| Dot | Status | Meaning |
|-----|--------|---------|
| red | `blocked`, `error` | Waits for you (a permission or a question), or failed |
| cyan | `at limit` | Cannot go on until its subscription's 5-hour or weekly limit resets |
| yellow | `working` | Working |
| green | `done` | Finished its turn: an answer to read |
| blue | `idle` | Waiting, nothing new |
| grey, hollow | none | No status: a plain shell, or a program that reports none |

A space or server row shows the most urgent dot of its terminals.

`at limit` is hcGUI's own word: Claude Code reports `done` or `working` then. All agents of a used-up subscription
show it, also those with an answer to read (these stay under "needs you"); a `blocked` or `error` one stays red. For all of
them it needs the [5-hour usage](#5-hour-usage) set up and its lines shown; without it, only an agent that says itself
that its limit is reached shows it.

## Settings

Environment variables, read at start; an `export` in `~/.zshrc` applies.

| Variable | Default | Effect |
|----------|---------|--------|
| `HCGUI_FIRST` | the only machine in `hc machine ls`, else this Mac | The home machine: its terminals become spaces; keychain, dev server and usage checks run there. A server only while a terminal runs there: [Setup](#setup) |
| `HCGUI_MARKS` | none | Account marks, `label=mark` pairs: `personal=¹,work=²`. An unlisted label gets `³` |
| `HCGUI_SHARED_USER` | none | An ssh user whose unlabelled Claude Code sessions get `HCGUI_SHARED_MARK` (`³`) |
| `HCGUI_WIDTH` / `HCGUI_NARROW` | `30` / `6` | Sidebar width, open / folded, until dragged |
| `HCGUI_HC` | `~/.local/bin/hc` | The `hc` program |
| `HCGUI_STATE` | `~/.local/state/hcgui` | The shared state folder: names, order and choices. Not moved by it: the window folders of `hcGUI.app`, made in the default folder and, with this set, never removed; and the usage files, which hcGUI reads only from the default folder on the home machine, while `usage.sh` writes where this points |
| `HCGUI_DEV_PROGRAM` | `node` | The program whose ports are dev servers; ports opened with `tailscale serve --tcp` are listed for any program |
| `HCGUI_AUTOSIZE=0`, `HCGUI_AUTOOPEN=0`, `HCGUI_BROWSER=0` | on | No pane resizing / nothing shown until picked / no browser |
| `HCGUI_KEYCHAIN=0`, `HCGUI_USAGE=0` | on | No keychain check / no usage lines |

`usage.sh` sets the terminal's label `account` to its name (once per terminal; `HCGUI_ACCOUNT_LABEL=0` turns this
off). Without `usage.sh`, `hc label my-server/t3 account=work` gives that terminal's agent the mark `²`.

## How it works

`start.sh` runs a tmux server of the window's own (`hcgui.tmux.conf` only) with three panes, all `hcgui.py`:
the sidebar (`hc ls`, `hc get`, the checks through `hc exec`), the tab bar, and the view, a relay around
`hc attach` that passes on what is typed and drawn unchanged, with three exceptions: a drop for another machine is
rewritten, `option+space` is hcGUI's own key, and what a terminal has not taken yet is dropped when another one is
picked. The panes share files
in `~/.local/state/hcgui`, one folder per window, so two windows never switch each other's view. Closing a window
ends its panes; the terminals in herdr-core keep running.

A terminal's space is its label `space`, else its parent's, else its project folder below `~/dev`, else its
folder's name.

## Limits

- A server too busy to answer herdr-core within 3 seconds is left out of its list without an error. hcGUI then asks
  for its terminals: those that run stay listed; they go once the server has not answered for 20 seconds (seen at the
  next check, up to 10 seconds later).
- While the tab bar starts, moves or closes a terminal it says so ("starting a shell…", "moving…",
  "closing 2 terminals…"), and what is typed, pasted or clicked in it meanwhile is dropped, a paste whole. The
  same in the sidebar while it moves an agent, saves a role, ends terminals or forgets a server, and in the right
  pane's header while its Close waits. In the sidebar, while a new shell starts (`n`, `s`, add server, the
  keychain line), clicks are dropped, and so are single keys: fewer than four characters in a row, or one key
  held down. A paste goes to the new shell. So do four or more characters in a row, three of them different, also
  when typed by hand one after another: all of them, with what is typed after them, enter included. All of it is
  dropped when no shell started, when the shell cannot be shown (a full disk), and when another terminal was
  picked while it started. A short command typed ahead (`ls`) is lost. Typed on while the new shell appears, a
  command can reach it with its letters out of order. A paste made while it starts can be lost, or arrive
  without its start and then as plain typing, each line with its enter. A terminal picked in the tab bar while a
  new one starts stays shown: the new one is listed, and a notice names it ("started mini/t7, not shown").
- What is typed or pasted while no terminal is shown, or while the shown one takes nothing, is dropped when
  another terminal is picked, up to 1 MB. Of a paste over 1 MB the rest is typed into the terminal picked next.
- Delete space, End terminal and Close on a server that gives no answer wait for it once, up to 25 seconds: the
  server's other terminals are then not tried and count as failed, and a notice says how many. A terminal that
  could not be ended keeps its display name, and stays shown when it was.
- macOS only. Built against herdr-core 0.1.21's output, tested with 0.1.22; other versions untested.
- herdr-core 0.1.22 cannot rename a terminal: a rename is a display name in hcGUI only.
- Keychain check and dev servers expect the home machine to be a Mac. On another system no keychain line is shown.
  Dev servers: only the home account's own, only ports reachable from other machines.
- Dev servers opened by Tailscale: every `tailscale serve --tcp` port with a program behind it is listed, a web page
  or not; Tailscale's https pages are not. Such a page opens only when the home machine's address in
  `hc machine ls` is its Tailscale name or address and this Mac is on the same Tailscale network. Needs the
  `tailscale` command on the home machine.
- Drops to another machine: only programs that ask for bracketed paste (Claude Code does); others get the path on
  this Mac. At most 8 MB per file. Hidden files, files in hidden folders and `~/Library` are never sent,
  except iCloud Drive and the cloud storage folders there. A link to a hidden file or folder, or to something
  inside `~/Library`, is not recognised: what it leads to is sent. A paste made only of file paths on this Mac counts as a drop. Words typed while a file is
  being sent go only into the terminal shown when they were typed: after a pick of another one they are dropped
  with the paste, without a notice of their own. A drop not sent within 60
  seconds is pasted unchanged.
- 5-hour usage: the last number a session on the home machine saw; use on claude.ai, the phone apps or another
  machine shows with the next answer there. claude.ai subscriptions only, not API keys. Tried with Claude Code
  2.1.331, two subscriptions, one Mac mini.
- Dictated words while the sidebar or the tab bar has the keyboard go to the shown terminal, not to hcGUI's keys: 4
  characters or more that arrive at once, or fewer that OpenWhisperer noted as a dictation in the 3 seconds before
  ("No.", "OK"). From another dictation program a shorter word still counts as keys. An agent that waits for an
  answer gets none of it. Not tried with a dictation program yet.
- Voice: Claude Code and Pi only, and the line is asked for in English only. Tried with a real Claude Code 2.1.358 and a stand-in for
  OpenWhisperer; with OpenWhisperer 2.2.0 itself the calls, and a dictation from microphone to spoken answer in the shown
  tab. Not tried with it yet: an answer behind another tab, several agents, two windows, the watched folder, the
  name of who speaks, as a sentence of its own and in its field (shown by OpenWhisperer 2.3.0), and hcGUI shown as
  Connected in OpenWhisperer 2.2.1. Nothing tried with OpenWhisperer 2.3.0.
  Pi: tried with Pi 1.12.0 and Pi's own scripted stand-in for a model, the extension set up by its link. In a
  herdr-core terminal on the Mac hcGUI's code ran on, with a stand-in for OpenWhisperer: a dictated prompt, a typed
  one, `p`, a message from another agent before a dictated prompt and while Pi answered one (also one Pi's answer
  to failed), a typed prompt kept for
  the end of the run (alt+enter) with a dictated one after it, and Pi's editor for a prompt (ctrl+g) while Pi worked:
  closed before the run ended, closed after it, and with dictated words still in Pi's field. With a stand-in for hc
  too: a prompt dictated while Pi works, alone and after a typed one that waits, a run stopped with escape,
  `/reload`, Pi started again with and without `--continue`. Not tried with Pi yet: a real model, a dictation from
  microphone to spoken answer, an answer behind another tab, a question Pi asks, a voice chosen for a Pi, `/new` and
  `/resume`, and a Pi on another machine than hcGUI's. A Pi on this Mac with OpenWhisperer's own extension beside
  hcGUI's: tried with both extension files as they are, Pi 1.12.0's own classes and a scripted model, with
  stand-ins for OpenWhisperer's app and for `hc`; not with a real model, the app itself or sound.
  A Pi run stopped with escape before the dictated prompt has its answer is not spoken; escape while Pi waits
  to try a failed request again is told as an error. A dictated prompt Pi gave back from its queue (escape, alt+up)
  and that is sent again counts as typed. An answer that ends while Pi's editor for a prompt is
  open is spoken when the editor is closed. Not spoken, and read by `p`: the answer of a run during which that
  editor was open for more than 10 minutes, and of a Pi put in the background with ctrl+z while it worked. A Pi that
  reports no status to herdr-core (inside tmux or screen, with `PI_PROGRAM_STATUS=0`, or before Pi 1.1.0) is not
  answered aloud. An extension Pi cannot load keeps Pi from starting (`pi -ne` starts
  it without extensions); a link whose file is gone is skipped. A
  dictated prompt not sent within 10 minutes counts as typed. Dictated
  words deleted again still count: the next prompt within 10 minutes is answered aloud. With Auto-Submit or hands-free the
  prompt can be faster than its label: its answer stays silent then, and the tab bar says so. When the label took more than a
  second to arrive (0.3 seconds while the agent works), the agent started to work after the words, or this window
  got the keyboard only while the words were typed, a dictated prompt corrected by hand stays silent too,
  without a notice; so does one sent before such a label arrived (for a terminal's first dictation the tab bar
  says so). Dictated with App Focus, only
  Ghostty as the chosen app counts. An agent on this Mac that is connected in OpenWhisperer (Settings, Agents) is read aloud
  by OpenWhisperer, not by hcGUI: typed prompts too if set so there. For a connected Pi that holds only for a prompt
  sent unchanged while Pi is idle; what OpenWhisperer then leaves unspoken (replies muted, or "Only when I'm
  needed" with nothing needed) is not read aloud by hcGUI either. A prompt sent while Pi works is not seen by
  OpenWhisperer's extension: dictated, it is read aloud by hcGUI; typed, by nobody, also with "On every turn" set
  there. Disconnect there leaves the agent to hcGUI; a Pi that runs keeps OpenWhisperer's extension until `/reload`
  or its next start. With hcGUI's two hooks on this Mac too (for Pi: its extension), a dictated prompt changed
  before it is sent is read aloud by hcGUI, and by both when OpenWhisperer is set to "On every turn"; a Pi's also
  when set to "Only when I'm needed" and Pi ends its turn needing the person. An answer OpenWhisperer reads aloud
  is not read a second time by hcGUI, also when the next prompt is dictated while the agent still works: hcGUI
  says nothing of that turn, a question of the agent neither. Read aloud by both all the same: a prompt that is
  hcGUI's to read (changed by hand; for a Pi also one sent while Pi works) sent while the agent works on one
  OpenWhisperer reads; the next prompt dictated in another hcGUI window; a window closed, or hcGUI started again,
  during such a turn, at a later end with a dictated prompt waiting; a prompt dictated before voice was switched
  off and sent after it, when voice is on again and the next prompt is dictated before its turn ends; for Claude
  Code, hcGUI's hook more than half a second slower than OpenWhisperer's. Tried with stand-ins for both programs' hooks, not with a real Claude
  Code connected in OpenWhisperer. With Auto-Submit, a dictation sent
  to a connected Pi behind words typed first is read aloud by nobody while OpenWhisperer is set to "Only when I
  dictate" (its default): the prompt is then not the dictated words alone. Set to "On every turn", OpenWhisperer
  alone reads it. Typed or dictated while the terminal is
  scrolled back, words are lost, a short text as a whole: only `q`, esc or a space that reaches the end ends the
  scrolling. An
  answer that ends while a dictation is recorded is spoken after it, unless the dictation went to the same agent or the
  answer is older than 60 seconds by then. An answer is spoken up to about a
  second after the agent finished; one older than 60 seconds is not. An agent that left work running in the background (a
  workflow, a server it started) counts as working until that ends: its answer is spoken only then, however late. `p`
  reads it before that, and it is then not spoken a second time. An answer is spoken by the window its prompt was dictated
  in: closed before the agent finishes, nothing is spoken. An agent without a name of its own that is shown under its
  server, not in a space, is announced by the server's display name, or as "another agent" when it has none. Who
  speaks is a sentence of its own. OpenWhisperer leaves out each sentence it takes for a language it has no voice for,
  without a notice: a name of 8 letters or more can be one, a name of 5 or more in another script (Greek,
  Cyrillic) always is, and a first sentence of the answer shorter than 5
  characters ("Yes.", "OK.") then goes with it. So can a sentence of the answer itself, for a foreign name or word in
  it: from an agent behind another tab only "From web." is heard then. A text it refuses as a whole is sent again
  without the name. While a server does not answer, other answers and `p` wait for it: up to 25 seconds at a time, and
  up to 30 more for each of its terminals whose dictated words did not arrive. `l` off also forgets
  the prompts agents still work on, in every window: their answers are not spoken
  after `l` on. An answer that ends while OpenWhisperer is muted is not spoken later. `p` reads both. An answer that
  ends in the first moment of a dictation, before OpenWhisperer has opened the microphone, can start and is then cut
  off by that dictation. Answers to a prompt dictated into the sidebar's or the
  tab bar's keyboard are spoken too; to one dictated into the right pane they are not. After a typed prompt nothing is
  spoken, also when a question in between was answered by voice. Words dictated into a text field, a question or a popup of
  hcGUI's own are no prompt. The list of voices has OpenWhisperer's English voices only.
- `option+space`: another app that has claimed it takes it first. ChatGPT's and Raycast's Mac apps do so by default; it
  can be changed there. Not tried in Ghostty yet.
- `option+space` within half a second after a sign that needs option on some keyboards (`|`, `[`, `{`, `@`, `&` and
  others) types a space: option is often still held there. Pressed again, it shows the next agent.
- `at limit`: shown while the subscription named by an agent's label `account` stands at 99% or more, or while Claude
  Code says below its input box "Usage limit reached" with the time of the reset (checked with 2.1.358; other words in a
  later version are not recognised). The usage is read every 10 minutes (`r` in the sidebar: at once), that line within
  30 seconds. Its time is read in the time zone of the Mac hcGUI runs on. With extra usage switched on for the
  subscription, an agent can go on working and still show it. While the sidebar is hidden, only the agent that says so itself
  shows it.
- Role assignment: Claude Code only. A role guides the agent, it does not limit it: what the user asks comes first,
  and no tool is taken away. Every program that may use the account's herdr-core can read or set it. It belongs to
  the terminal and ends with it. A subagent that starts fresh and a `claude -p` started by the agent do not get it; a fork has it with the conversation.
  Tried with Claude Code 2.1.358.
- Files: at most 5,000 entries of one folder are listed. A name with a line break or another control character in it is
  listed but never copied: pasted into a shell, the rest of it would run as a command. The same for a path that is not
  valid text (UTF-8). A path with `$`, a backtick, `;`, `&`, `|`, `<`, `>`, `(`, `)` or `!` in it is copied with a
  backslash before each special character, as a dropped file is pasted, and the notice says so
  ("path copied, escaped for a shell"): pasted into a shell it names the file and runs nothing (tried with sh, zsh
  and bash; `!` not tried). Such a path is right in a shell only: anywhere else (an editor's open box, Finder's Go
  to Folder) the backslashes have to be taken out by hand; a folder such as `app/(marketing)` is among them. A
  path with a space and none of these is copied as it is: pasted after a command, it is read as several words. A folder the account cannot read says so. A swipe to the side on a trackpad can scroll the list
  up or down: macOS's Python takes it for the wheel.
- Team: spaces only, a server has none. An agent of another space in the same folder is not counted there. The time is since the agent's last change of status or message, as herdr-core
  tells it; an agent that sends messages while it works shows `working` without a time. Branch and changes are read
  every 15 seconds with `git status`, for the whole repository, also when the agent works in a folder inside it. A new
  folder counts as one change; changes inside a submodule are not counted. A repository with a filter program in its own
  settings shows only its branch: counting would run that program.
- Active folder: while herdr-core does not tell it (a program with admin rights, such as `top`), the last one it told,
  else the folder the terminal was started in.
- A full disk, or a state folder that cannot be written: the sidebar and the tab bar stay open, and the sidebar
  says "cannot save:" with the system's reason ("No space left on device"). Until there is room again no other
  terminal can be shown, a rename or a choice is not saved, and after 20 seconds the tab bar shows no tabs
  ("waiting for the sidebar…"). A shell started meanwhile (`n`, "+", Split right) runs and is listed once there
  is room. One of Split right is then shown beside its terminal. One of `n` or "+" is not shown, and each further
  `n` or "+" starts one more. What was typed or pasted in the sidebar while it started is dropped. The voice sign
  in the sidebar keeps its last word. Tried with a write that fails, not with a disk that is full.
- tmux sits between Ghostty and the terminal: Ghostty's scrollback and search see what tmux draws.
- Clipboard: a program in a shown terminal can set it, and gets no answer when it asks what is on it; one that
  pastes by asking the terminal for the clipboard gets nothing. That needs tmux 3.7 or newer (tried with 3.8).
  tmux 3.5 and 3.6 have no such setting: by tmux's manual they answer with the text copied last in the hcGUI
  window. Not tried.
- Not tried in Ghostty itself: Show team, `option+space`, drops, and the keychain warning with a really locked
  keychain. The tests use a stand-in `hc`.

## Tests

```sh
/usr/bin/python3 -m unittest discover -s tests
```

Standard library only, about three minutes. The real `hc`, Ghostty and OpenWhisperer are never called; seventeen tests
start the real tmux and are skipped without it. Nine start the real Pi (1.12 or newer), with its scripted stand-in
for a model, in a folder of the test and without the network; they are skipped without it. The tests of the
extension for Pi run `node` (22.18 or newer) and are skipped without it.

## Licence

MIT, in `LICENSE`.
