#!/usr/bin/env python3
"""hcGUI: sidebar and tab bar for herdr-core (`hc`) terminals, in one Ghostty window.

herdr-core draws nothing itself, so the window runs a tmux of its own (start.sh, hcgui.tmux.conf) with three panes:
this file draws two of them ("python3 hcgui.py sidebar" on the left, "python3 hcgui.py tabs" on top), the third is
the view: "python3 hcgui.py view" (relay_view), a relay around view.sh, which runs `hc attach` on the terminal the
other two picked. The relay passes every byte on unchanged, except Option+Space and a file dropped (a bracketed paste
of paths of this Mac) while a terminal of another machine is shown: it sends the files there (`hc put`) and pastes
their paths there (ViewRelay). tmux passes a click to the pane under the pointer at once, so no click is spent on
moving the keyboard first; after a pick the keyboard goes to the view (focus_view).

The sidebar lists, top to bottom, "spaces" (projects on the home machine), "servers" (every machine
`hc machine ls` knows, the home machine included, plus "this Mac" while it runs terminals; each drawn as user@host of
its ssh target), "dev servers" (pages of the home machine, opened in this Mac's browser: node programs, or
HCGUI_DEV_PROGRAM, of the home core's own account listening for other machines, and what `tailscale serve --tcp`
passes on to a program there; only while there is one), "needs you" (agents blocked or in
error, and agents done that were not shown since; only while there is one) and "agents" (by space and server, not those in "needs you": a
heading over two or more, an agent alone in its group on its own row with the group's name dim after its own; Claude
Code typed in a shell counts as Claude Code, with_foreground).
The servers section is hidden until shown (v, or "Show servers" in any row menu;
the file "servers"); the agents (g) and the dev servers (w) are shown until hidden (the files "agents",
"devservers"). While the home machine's login keychain is locked (checked through its core at the start, then every
4 hours; HCGUI_KEYCHAIN=0 turns the check off), a red line at the bottom says so; a click on it shows the terminal
"unlock" there (or opens one). Above it, in the open sidebar, one line per Claude subscription: how much of its
5-hour window is used (no reset time), from the files usage.sh (Claude Code's status line command there) saves
on the home machine, read through its core every 10 minutes (HCGUI_USAGE=0 turns it off). A right click on a line
opens that subscription's menu: Rename (a display name, names.json "account:<name>", also drawn in the "?" list's
marks) and Hide usage. They are shown until hidden (u, or "Hide usage"; "Show usage" in any row menu then; the file
"usagelines", as "usage" is usage.sh's folder): hidden, they are not drawn and not checked. A Claude Code agent's
name can carry a mark for the login it bills: its label "account" (set by usage.sh) looked up in HCGUI_MARKS
("personal=¹,work=²"; a value not in it gets ³; no setting, no marks), and with no label HCGUI_SHARED_MARK (³) on a
server whose ssh user is HCGUI_SHARED_USER.
The tab bar shows one tab per terminal of the current space or server. A terminal's space is its herdr-core label
"space", else its parent's space, else the repo folder below ~/dev, else the last folder of its cwd. In the code a
server is still a "rig" (Group.kind, names.json keys "rig:<machine>"); only what is drawn says "server".

The sidebar has three states: open (HCGUI_WIDTH columns), strip (folded to status dots and the start of each
name) and hidden (its program ends, tmux closes its pane, and the tab bar and the view take the full width). The
data side (Engine: `hc ls`, `hc get`, the current group, last.json, the tab snapshot) runs in the sidebar; while a
window has no live sidebar the tab bar runs it itself, so its tabs stay fresh. The tab bar brings the sidebar back
at full height with one tmux split (split_sidebar).

The panes talk through files. Per window ($HCGUI_WINDOW, set by the launcher app; without it the shared folder):
target, gen, view.pid, view.loop, tabs.json, poke, poke.full (the engine asks every label again), ask (requests to
the tab bar, one per line: "menu", a right click in the view, opens the shown terminal's menu; "notice <text>", from
the view relay, a drop it could not send), panes (tmux pane ids: side=, tabs=, view=), sidebar.pid,
title (the window title of the shown terminal, for view.sh), terminfo (xterm-hcgui, compiled by start.sh).
Shared by all windows ($HCGUI_STATE): group, last.json, names.json (display names: {"space:dev": "Main",
"rig:guest": "Guest", "term:mini/t5": "web", "account:work": "Team"}), sidebar ("open", "strip" or "hidden": how
the next sidebar starts; while it does not exist, the old file "collapsed" is read instead, 1 = strip), servers
("shown" or "hidden", default hidden), agents, devservers and usagelines (the same words, default shown), width (the
open sidebar's width once its divider was dragged), split (where the separator above the agents was moved to; no
file: the automatic layout), seen.json (address -> hc's turn at which that terminal was last shown while done:
"needs you" drops it). So a second hcGUI window never switches or signals the first one's view.

Rename, create, delete. A rename is a display name kept in names.json: the space's label and folder, the machine's
hc name and every address stay as they are (herdr-core 0.1.21 has no way to rename a terminal, so terminals get a
display name too). "+ new space" and "+ add server" are the last rows of their sections; adding a server runs
`hc machine add` in a new terminal on this Mac, where its questions can be answered. Deleting a space ends and
removes its terminals (end_steps), ending an agent does the same for one, each after the list of what ends and "y"
(as the tab bar's Close; a y within DELETE_HOLD of the d is not taken, so a word typed into the sidebar ends
nothing, nor one typed into the tab bar: a opens its menu, d is Close); forgetting a server is `hc machine rm`, only
after its name was typed. A question asked from a right-click
menu gives the keyboard back to the view once a key answered or cancelled it.

Keys. Sidebar: up/down (j/k), enter, a the menu of the row (also a right click: Open, New terminal here, Rename,
Move to space, Delete space / Forget server / End terminal, as the row allows; Hide servers, agents or dev servers
on a row of that section; Show servers, agents, dev servers or usage in every menu while that one is hidden), n new
shell, e rename, d delete, s new space, m move an agent,
v show or hide the servers, g the agents, w the dev servers, u the usage lines (also a right click on one: its
menu, Rename, Refresh, Hide usage), l voice on or off and p the shown agent's last answer aloud (both only with
OpenWhisperer on this Mac: Voice), c one step smaller (open, strip, hidden; also a click on "‹" on its last line), o open
the strip again (also a click on "›" on the line above), q hide (the same as hidden: the program ends), z zoom,
[ ] (also - =) the separator up or down, r refresh (also the keychain, the dev servers and the usage), ? the list
of keys, then the account marks and what the status dots' colours mean (also a click on the "(i)" at the end of the
last line; any key or click closes it). Tab bar:
left/right (h/l), enter, z zoom, ? its keys, a left click on the bar off the tabs the key hints and the shown
terminal's hc id for NOTICE_SECONDS (show_hints; also each time a terminal is newly shown, note_shown), a right
click on a tab (or in the view: the shown terminal) its menu (New terminal, Rename, Move to space, Close; Close
asks for "y"; Sort by name while the tabs were dragged), clicks only: keys typed then go on to the view; a tab dragged
left or right keeps its place (order.json, TabDrag);
a paste (a dropped file) in the sidebar or the tab bar goes on to the view too; without a sidebar, c or o (also a
click on "›" at its left edge) brings it back, open. z gives the whole window to the shown terminal (tmux's zoom); a click on the line it shows on top
("‹ back") brings the panes back.

The separator (the line between the upper part and the agents) can be moved: a press on it, the pointer moved with
the button held (the sidebar asks the terminal for such moves, mode 1002, and the line follows), the release puts
it; [ and ] (also - and =) move it one line; a double press gives the automatic layout back. It is kept as a share
of the pane's height in the shared file "split" ("12/40": line 12 of a 40-line pane), so a resized window keeps the
proportion and a notice or a prompt at the bottom does not move it, unless it is so low that the agents would lose
their heading or last row: then it moves up only that far (also in the strip, whose "› open" takes a line). A drag
quiet for DRAG_IDLE that gets a move is dropped (a lost release: ncurses reads the next press as a move).

A dragged divider (tmux lets a pane border be dragged with the mouse) is kept: the sidebar (refit) tells a drag
from a resized window by the window's width (unchanged for a drag), as tmux has it (curses learns sizes late), keeps
the new width and, when open, writes it to "width" for the next window. A resized window (tmux spreads it over the panes)
brings the sidebar back to its width and the tab bar to TAB_ROWS rows. start.sh clears the login shell's folder (an
empty OSC 7), so Ghostty shows no folder icon next to the window title. tmux shows the title of the pane with the
keyboard (set-titles): the sidebar, the tab bar and view.sh each set it to the shown terminal and its server ("web ·
me@mini"; nothing shown: "hcGUI"), each time it changes: the engine writes it to the window's file "title"
(address, then title) and to the snapshot; view.sh sets it before each attach and again after one.

Switching is quick: a click acts on the press of the button (no mouse interval, so ncurses holds nothing back; the
release is dropped, unless it ends a drag of the separator), the other pane sees a pick within LOOP_WAIT_MS
(pick_stamp), the attach to end is found by asking the kernel instead of ps (proc_info), and view.sh no longer wipes
the pane between two attaches.

Runs on Python 3.9, standard library only. Settings (environment): HCGUI_HC, HCGUI_STATE, HCGUI_WINDOW,
HCGUI_FIRST (the home machine; unset: the only machine `hc machine ls` knows, else this Mac), HCGUI_WIDTH (the open
width until a divider is dragged), HCGUI_NARROW (width of the folded strip, default 6), HCGUI_MARKS, HCGUI_SHARED_USER, HCGUI_SHARED_MARK (account marks), HCGUI_DEV_PROGRAM (default node),
HCGUI_KEYCHAIN=0, HCGUI_USAGE=0, HCGUI_BROWSER=0, HCGUI_AUTOSIZE=0, HCGUI_AUTOOPEN=0, HCGUI_TMUX=0 (no tmux calls at
all, for the tests).
"""

from __future__ import annotations

import base64
import concurrent.futures
import curses
import datetime
import errno
import fcntl
import hashlib
import json
import locale
import math
import os
import queue
import re
import select
import shlex
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import termios
import threading
import traceback
import time
import tty
import unicodedata
from collections import deque
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import (Any, Callable, Collection, Deque, Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Set,
                    Tuple, Union)


def env_int(name: str, default: int, low: int, high: int) -> int:
    """An integer setting; junk or out-of-range values fall back instead of stopping the program."""
    try:
        return max(low, min(high, int(os.environ.get(name, ""))))
    except ValueError:
        return default


HC = os.environ.get("HCGUI_HC") or str(Path.home() / ".local/bin/hc")
STATE = Path(os.environ.get("HCGUI_STATE") or str(Path.home() / ".local/state/hcgui"))  # shared: group, last.json
WINDOW = Path(os.environ.get("HCGUI_WINDOW") or str(STATE))  # this window's files (see the docstring)
FIRST = (os.environ.get("HCGUI_FIRST") or "").strip()  # the home machine; "" = chosen by first_machine
WIDTH = env_int("HCGUI_WIDTH", 30, 10, 200)
NARROW = env_int("HCGUI_NARROW", 6, 3, 200)  # the folded sidebar
LOCAL = "this Mac"
GONE_SECONDS = 20.0  # a server that answers nothing any more: how long its terminals stay listed (Engine.left_out)
REFRESH_SECONDS = 2.0  # hc ls
INFO_SECONDS = 30.0  # hc get of every terminal (labels, parents)
NOTICE_SECONDS = 6.0
NOTICE_LINES = 3  # a long notice (the keychain warning) wraps onto at most this many lines
SNAPSHOT_MAX_AGE = 20.0
SNAPSHOT_BEAT = 5.0  # wall clock, as read_snapshot ages the file by it (a slept laptop wakes with an old one)
# The extras' timers (keychain, usage, dev servers): a clock that keeps counting while the Mac sleeps. On macOS
# time.monotonic() stops then (mach_absolute_time), so a check due overnight came hours after waking.
STEADY_CLOCK = getattr(time, "CLOCK_BOOTTIME", time.CLOCK_MONOTONIC)
# The shells (and login, which starts one): no agent while they report no status (Term.is_agent), and Claude Code
# typed in one is found behind them (with_foreground). hc lists a terminal by the program it was started with: zsh
# by default, another of these where its setting names one (shell = ["nu"])
PLAIN_PROGRAMS = ("zsh", "bash", "sh", "fish", "login", "nu", "dash", "ksh", "tcsh", "csh", "elvish", "xonsh", "pwsh")
# hc's word for Claude Code: only its terminals get an account mark, the tab bar names it "Claude Code", and a shell
# with Claude Code in front (typed there: hc names the shell) counts as one (with_foreground)
CLAUDE_AGENT = "claude-code"
# hc's word for Pi (its status says app=pi). Voice works with these two: role.sh is Claude Code's hook, and
# pi/hcgui-voice.ts Pi's extension
PI_AGENT = "pi"
VOICE_AGENTS = (CLAUDE_AGENT, PI_AGENT)
# A shell started from a tab's "New terminal on the right": a child of that tab's terminal with the label pane=right,
# shown in a pane right of the view while its parent is shown, never as a tab of its own (owner, 26 Nov: herdr's
# small pane beside an agent, a terminal the agent can see). Its pane: tmux's @hcgui_role "right", RIGHT_SHARE of
# the view's width, with a view.sh of its own in the window's folder RIGHT_DIR.
RIGHT_PANE = "right"
RIGHT_DIR = "right"
RIGHT_SHARE = "40%"
RIGHT_LOOK = 5.0  # seconds: the tab bar looks at the right pane again with nothing changed (TabBar.sync_right)
RIGHT_WAIT = 10.0  # seconds a shell just started on the right may take to be listed and still get the keyboard
RIGHT_ROOM = 20  # columns the view keeps beside a right pane made again at its dragged width (TabBar.right_width)
# Above the right pane, its header (owner, 26 Nov: "a box with text, looks awkward"; "a bit of space from the top";
# then "take out the gap row on the top"): a pane of its own (@hcgui_role HEAD_ROLE) of HEAD_ROWS rows: the shell's
# name · folder and HEAD_CLOSE at the right, read from the file HEAD_FILE in RIGHT_DIR (the tab bar writes it). No
# background colour of its own (owner, 26 Nov: "tint color not nice.. dont use any").
HEAD_ROLE = "rhead"
HEAD_ROWS = 1
HEAD_FILE = "head"
HEAD_CLOSE = "×"
HEAD_LOOK_MS = 150  # how often the header looks at HEAD_FILE and its "ask" again
HEAD_MAX_ROWS = 8  # the header's rows at most while it asks Close's question
HEAD_ASK_LINE = "close"  # a right click in the right pane (hcgui.tmux.conf): the header asks Close's question
# The files window (owner, 25 Dec: "the folders tree from that active folder ... in a modal window and copy on the
# clipboard the path of a file"): a tmux popup that lists the folder the file FILES_FILE of the window names (the tab
# bar writes it: {"machine", "folder"}). POPUP_SHARE of the window's lines high; FILES_COLUMNS wide with its border, as
# in a wide window that share was "very wide" (owner, 25 Dec), and POPUP_SHARE of a window narrower than that needs.
FILES_FILE = "files.json"
FILES_COLUMNS = 64
POPUP_SHARE = 80  # percent of the window a popup takes at most
POPUP_LOCK = "popup.lock"  # held while one is open (open_popup)
POPUP_BUSY = "close the window that is open first"
FILES_SLOW = 0.3  # seconds a folder may take before its line says "reading…"
FILES_ASKS = 4  # folders read at the same time
FOLDER_WAIT = 1.0  # seconds the tab bar waits for the folder a terminal is in now (folder_now)
FILES_WHEEL = 3  # lines a turn of the wheel scrolls
FILES_HINTS = ("enter open or copy path  c copy path  . hidden  esc close",
               "enter open/copy  c copy  . hidden",
               "enter open/copy  c copy", "c copy")  # the longest that fits is drawn on its last line
# The team window (owner, 25 Dec: "right-click on a 'space' or 'agent' and do 'Show Team(s)', then I see a basic pop-up
# window with info of the folder, and the members of the team"): the agents of one space (TeamWindow). The sidebar writes
# who they are to TEAM_FILE; the window writes the address of the one to show to TEAM_PICK.
TEAM_FILE = "team.json"
TEAM_PICK = "team.pick"
NEXT_FILE = "next"  # Option+Space was pressed (hcgui.tmux.conf or ask_next writes it, Engine.check_next takes it)
LOOK_AFTER = 0.6  # s a terminal is shown before its finished turn counts as read (Option+Space held passes many)
TEAM_COLUMNS = 76
TEAM_LINES = 16  # its lines at least, with the border: the roles have room too
TEAM_GIT_SECONDS = 15.0  # how often it asks for a folder's branch and changes
TEAM_ASKS = 8  # questions at the same time
TEAM_HINTS = ("enter go to it  r role  esc close", "enter go to it  r role", "enter go")
TEAM_PROBLEMS = ("blocked", "error")  # listed first, with the reason
HC_CLAUDE = "claude"  # hc's word for a Claude Code it started (`hc run claude`) before its first status report
# hcGUI's own word: Claude Code says "working" while it waits for its subscription's limit to reset (at_limit)
AT_LIMIT = "at limit"
LIMITED = ("working", "done", "idle")  # the statuses AT_LIMIT is drawn for: blocked and error still need the owner
STATUS_ORDER = ("blocked", "error", AT_LIMIT, "working", "done", "idle")
# status -> colour pair (1 red, 2 green, 3 yellow, 4 blue, 6 cyan); anything else is dim. 5 is no status: ASK_PAIR
STATUS_COLOR = {"blocked": 1, "error": 1, AT_LIMIT: 6, "working": 3, "done": 2, "idle": 4}
ASCII_GLYPHS = {"›": ">", "‹": "<", "●": "*", "○": "o", "│": "|", "·": ".", "←": "<", "→": ">", "↑": "^", "↓": "v",
                "…": "~", "─": "-", "▸": ">", "▾": "v", "⌘": "cmd+", "⇧": "shift+", "⌥": "opt+", "↵": "enter", "┌": "+", "┐": "+",
                "└": "+", "┘": "+", "¹": "1", "²": "2", "³": "3"}
HOME_ROOTS = ("Users", "home")
SIDEBAR_STATES = ("open", "strip", "hidden")  # c steps through them in this order
# Seconds without a live sidebar before the tab bar runs the engine itself: at a normal start both panes start
# together and the sidebar writes its pid a moment later, so two engines never run side by side.
ENGINE_GRACE = 3.0
# A double click is two presses: after a press opened, closed or used the menu or the list of keys, or folded or
# opened the sidebar, presses are dropped for this long, so the second one never acts on what is under it now.
MOUSE_QUIET = 0.4
# A sidebar brought back by a click drops presses for this long: the second press of a slow double click on "›" lands
# on the new sidebar, and must not act on what is drawn there.
BACK_QUIET = 0.6
BACK_ENV = "HCGUI_BACK"  # set for such a sidebar (split_sidebar)
# A drag of the separator with no mouse event for this long: the next move is taken for the press of a new click whose
# drag lost its release (mouse_route), and the drag is dropped. A hand that held the line still this long and moves on
# sees it go back and drags again.
DRAG_IDLE = 2.0
ENGINE_BEAT = 0.25  # seconds between two syncs of the tab bar's engine (the sidebar syncs at every key or 0.25 s)
# The sidebar and the tab bar wait for a key at most LOOP_WAIT_MS, then look at two files (gen: a pick; tabs.json:
# the tabs) and draw again only when one changed or ROUND_SECONDS went by. So a pick in the other pane shows here
# within about 50 ms instead of up to 250 ms, and a quiet pane still does a full round only 4 times a second.
LOOP_WAIT_MS = 50
ROUND_SECONDS = 0.25
OPEN_TIMEOUT = 10.0  # seconds the tab bar waits for the sidebar it brought back ("›") to run
BASE = Path(os.path.abspath(__file__)).parent  # the folder of this file: the panes a rebuild makes start it there
ENV_NAME = re.compile(r"HCGUI_[A-Z0-9_]+")


# ---------------------------------------------------------------------------------------------------------------
# Data: terminals, spaces, groups (pure)
# ---------------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Term:
    """One live terminal as `hc ls --json` reports it."""

    address: str
    machine: str
    name: str
    agent: str
    status: str
    cwd: str
    title: str = ""  # the display name from names.json ("" = none)
    turn: int = 0  # hc's count of the times its status left "working": a "done" is new when this moved on
    mark: str = ""  # the account mark (account_mark): "¹", "²", "³" or ""
    limited: bool = False  # its subscription is used up until the reset (at_limit)

    @property
    def look(self) -> str:
        """The status to draw (dot, word): hc's, but AT_LIMIT for one that cannot go on. What it asks for and what was
        looked at (needs_you, mark_seen) go by hc's status."""
        return AT_LIMIT if self.limited and self.status in LIMITED else self.status

    @property
    def label(self) -> str:
        return self.name or self.address.rsplit("/", 1)[-1]

    @property
    def shown(self) -> str:
        """The name drawn everywhere: the display name, else the hc name, else the id."""
        return self.title or self.label

    @property
    def is_agent(self) -> bool:
        return self.agent not in PLAIN_PROGRAMS or bool(self.status)


@dataclass(frozen=True)
class Info:
    """What only `hc get` knows about a terminal: its "space" label, its parent's address ("" = none), whether it
    ends with that parent (hc's die_with_parent; unknown counts as yes, so a warning is never left out), its
    "account" label, and the program in front of it when hcGUI knows that program (parse_foreground)."""

    space: str = ""
    parent: str = ""
    dies: bool = True
    account: str = ""  # its label "account" (which Claude subscription it runs on; account_mark)
    foreground: str = ""  # CLAUDE_AGENT while Claude Code is in front (with_foreground), else ""
    pane: str = ""  # its label "pane": RIGHT_PANE for a shell shown in the pane right of its parent's view
    created: int = 0  # when it started (hc's created_ms; 0: not known)
    role: str = ""  # its label "role": "agent:<name>" or the role in words (role.sh hands it to Claude Code)
    folder: str = ""  # the folder the program in front runs in ("": hc does not tell; active_folder)
    since: int = 0  # when its status last changed (hc's status_ms; 0: not known)


@dataclass
class Group:
    """What the tab bar shows: a space of the home machine or one whole machine (a server; kind "rig")."""

    key: str
    name: str  # the space's own name (its label and folder rules use it) or the machine's hc name
    kind: str  # "space" or "rig" (drawn as "server")
    machine: str
    cwd: str  # where a new shell of this group starts ("" = that machine's default)
    terms: List[Term] = field(default_factory=list)
    title: str = ""  # the display name from names.json ("" = none)
    alias: str = ""  # a server's user@host (server_label), drawn when it has no display name
    home: bool = False  # the server row of the home machine: its agents are listed under their spaces only
    ordered: bool = False  # its tabs were dragged into an order of their own (order.json), not by name

    @property
    def shown(self) -> str:
        """The name drawn everywhere: the display name, else a server's user@host, else the name."""
        return self.title or self.alias or self.name

    @property
    def own(self) -> str:
        """The name drawn without a display name: typing it at "rename" removes the display name."""
        return self.alias or self.name


@dataclass(frozen=True)
class Machine:
    """One machine of `hc machine ls --json`: its hc name, its ssh target, and whether that target is a command
    (`via`) rather than an ssh target."""

    name: str
    target: str = ""
    via: bool = False


def server_label(machine: Machine) -> str:
    """How a server is drawn: user@host of its ssh target ("me@mini"; a port is left out). A target without a
    user is drawn as hc gives it ("vps", a Host of ~/.ssh/config). A machine reached through a command (`via`), or
    with an empty or unprintable target, is drawn by its hc name."""
    target = machine.target.strip()
    if machine.via or not target or not target.isprintable() or any(c.isspace() for c in target):
        return machine.name
    if "@" not in target:
        return target
    user, _, host = target.rpartition("@")
    host = host.split("]", 1)[0] + "]" if host.startswith("[") else host.split(":", 1)[0]  # [v6]:port, host:port
    return f"{user}@{host}" if user and host else target


def machine_of(address: str) -> str:
    """`rig/t1` is on machine `rig`; a bare `t1` is on this Mac."""
    return address.rsplit("/", 1)[0] if "/" in address else LOCAL


def printable(text: str) -> str:
    """`text` with every unprintable character (a control, escape, line break, format mark) as a space: hc passes on
    names and folders as typed, and curses draws a line break as a jump to the next row, an escape as "^["."""
    return text if text.isprintable() else "".join(c if c.isprintable() else " " for c in text)


def parse(raw: str) -> List[Term]:
    """Terminals from `hc ls --json` output (name, status and cwd may be null or missing). Anything that is not
    the expected shape raises ValueError, so the caller shows one red line instead of crashing."""
    data = json.loads(raw)
    listed = data.get("terminals") if isinstance(data, dict) else None
    if not isinstance(listed, list):
        raise ValueError("unexpected hc ls output")
    terms: List[Term] = []
    for t in listed:
        if not isinstance(t, dict):
            continue
        address = str(t.get("address") or "")
        if address:
            turn = t.get("turn")
            terms.append(Term(address, machine_of(address), printable(str(t.get("name") or "")),
                              printable(str(t.get("agent") or "")), printable(str(t.get("status") or "")),
                              str(t.get("cwd") or ""),
                              turn=turn if isinstance(turn, int) and not isinstance(turn, bool) and turn >= 0 else 0))
    return terms


SCRIPT_RUNNERS = ("node", "bun")  # what runs an npm install of Claude Code (its `claude` link starts with node)
CLAUDE_PACKAGE = ("@anthropic-ai", "claude-code")  # npm's folder of Claude Code, which holds its cli.js
CLAUDE_SCRIPTS = ("cli.js", "cli.mjs")
VERSION_NAME = re.compile(r"[0-9]+(\.[0-9]+)+")  # a native build's file name: its version ("2.1.331")


def claude_argv(argv: Sequence[str]) -> bool:
    """Is `argv` the command line of Claude Code? Its process name is its version ("2.1.331", the native build's
    file name), so the command line decides: a program named exactly `claude` (~/.local/bin/claude, the native
    install's link, or npm's link), a native build run by its own path (.../claude/versions/2.1.331), or node or bun
    running npm's `claude` link or its cli.js (.../@anthropic-ai/claude-code/cli.js), after any options. Strict, so
    no other program counts: "claude-foo", "claudette", "python3 claude.py" and a node script of another name are
    not."""
    if not argv or not argv[0]:
        return False
    program = argv[0].rsplit("/", 1)[-1]
    if program == "claude":
        return True
    parts = argv[0].split("/")
    if len(parts) >= 3 and parts[-3:-1] == ["claude", "versions"] and VERSION_NAME.fullmatch(parts[-1]):
        return True
    if program not in SCRIPT_RUNNERS:
        return False
    script = next((a for a in argv[1:] if not a.startswith("-")), "")
    folders = script.split("/")
    return folders[-1] == "claude" or (len(folders) >= 3 and tuple(folders[-3:-1]) == CLAUDE_PACKAGE
                                       and folders[-1] in CLAUDE_SCRIPTS)


def parse_foreground(value: object) -> str:
    """The "foreground" of `hc get` ({"pid", "name", "argv", "cwd"}: the leader of the terminal's foreground process
    group; null once it has finished) as hc's word for that program when it matters to hcGUI: CLAUDE_AGENT for
    Claude Code (claude_argv), else "". Junk or missing counts as "" (nothing known)."""
    argv = value.get("argv") if isinstance(value, dict) else None
    if not isinstance(argv, list) or not all(isinstance(a, str) for a in argv):
        return ""
    return CLAUDE_AGENT if claude_argv(argv) else ""


def pi_in_front(value: object) -> bool:
    """Is Pi the program in front (the "foreground" of `hc get`)? It names itself "pi". Asked only where herdr-core
    names no program: Pi takes its status back while its editor for a prompt is open (ctrl+g), and herdr-core then
    counts a turn; or it reports none at all (PI_PROGRAM_STATUS=0)."""
    argv = value.get("argv") if isinstance(value, dict) else None
    return (isinstance(argv, list) and bool(argv) and isinstance(argv[0], str)
            and argv[0].rsplit("/", 1)[-1] == PI_AGENT)


def parse_info(raw: str, address: str) -> Info:
    """Labels "space" and "account", the parent and the program in front (parse_foreground) from `hc get <address>
    --json`. The parent is an id on the same machine ("t19"), so it gets the address's machine prefix. Junk raises
    ValueError; junk fields count as absent."""
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("unexpected hc get output")
    labels = data.get("labels")
    space = labels.get("space") if isinstance(labels, dict) else None
    account = labels.get("account") if isinstance(labels, dict) else None
    pane = labels.get("pane") if isinstance(labels, dict) else None
    role = labels.get("role") if isinstance(labels, dict) else None
    def moment(key: str) -> int:
        value = data.get(key)
        return value if isinstance(value, int) and not isinstance(value, bool) and value > 0 else 0

    parent = data.get("parent")
    parent = parent.strip() if isinstance(parent, str) else ""
    if parent and "/" not in parent and "/" in address:
        parent = address.rsplit("/", 1)[0] + "/" + parent
    return Info(printable(space.strip()) if isinstance(space, str) else "", parent,
                data.get("die_with_parent") is not False,
                printable(account.strip()) if isinstance(account, str) else "", parse_foreground(data.get("foreground")),
                pane.strip() if isinstance(pane, str) and pane.strip() == RIGHT_PANE else "",
                moment("created_ms"),
                printable(role.strip()) if isinstance(role, str) else "", front_folder(data.get("foreground")),
                moment("status_ms"))


def front_folder(value: object) -> str:
    """The folder the program in front runs in, from the "foreground" of `hc get`; "" when hc does not tell."""
    cwd = value.get("cwd") if isinstance(value, dict) else None
    return cwd if isinstance(cwd, str) else ""


def parse_folder(raw: str) -> str:
    """front_folder of `hc get --json`'s whole answer."""
    data = json.loads(raw)
    return front_folder(data.get("foreground") if isinstance(data, dict) else None)


def active_folder(term: Term, infos: Mapping[str, Info]) -> str:
    """The folder a terminal is active in (owner, 25 Dec: "the folder the tab is active in"): where its program in
    front runs (Info.folder), so it follows a `cd`; the last one hc told while it tells none (a program run as root, a
    pipeline whose first program has ended); the one it was started in (`hc ls`) while it never told one. Only for
    what a tab shows and opens: spaces go by the folder a terminal was started in (cwd_space)."""
    info = infos.get(term.address)
    return (info.folder if info is not None else "") or term.cwd


def with_foreground(terms: Sequence[Term], infos: Mapping[str, Info]) -> List[Term]:
    """The terminals as hcGUI judges their program. Claude Code started by typing `claude` in a terminal's shell:
    `hc ls` names the program the terminal started with (the shell) and has no status for it (it never reported
    one), but `hc get` sees Claude Code in front (Info.foreground). Such a terminal counts as Claude Code
    (CLAUDE_AGENT) everywhere hcGUI decides by program: listed under the agents (Term.is_agent), its account mark
    (account_marks), "Claude Code" in the tab bar's line (tab_info) and the list of what ends. Its status stays
    hc's (none: a hollow dot, never "needs you"). Only a plain program (PLAIN_PROGRAMS) is judged again: a program
    hc names itself stays as hc names it. The shell in front again (Claude Code ended): a shell again at the next
    `hc get` of it."""
    out: List[Term] = []
    for t in terms:
        info = infos.get(t.address)
        front = info.foreground if info is not None else ""
        if t.agent == HC_CLAUDE:  # started as `hc run claude` and no report yet: hc's word is the program's name
            out.append(replace(t, agent=CLAUDE_AGENT))
        else:
            out.append(replace(t, agent=front) if front and t.agent in PLAIN_PROGRAMS else t)
    return out


def parse_machines(raw: str) -> List[Machine]:
    """The machines of `hc machine ls --json` ({"machines": [{"name", "target", "via", ...}]}, herdr-core 0.1.21's
    MachineView). Junk raises ValueError; an entry without a name is left out, junk fields count as absent."""
    data = json.loads(raw)
    listed = data.get("machines") if isinstance(data, dict) else None
    if not isinstance(listed, list):
        raise ValueError("unexpected hc machine ls output")
    return [Machine(m["name"], m["target"] if isinstance(m.get("target"), str) else "", m.get("via") is True)
            for m in listed if isinstance(m, dict) and isinstance(m.get("name"), str) and m["name"]]


def as_machine(m: object) -> Machine:
    """A Machine, also from a bare name (target unknown: drawn by its name)."""
    return m if isinstance(m, Machine) else Machine(str(m))


def cwd_space(cwd: str) -> str:
    """Space from a folder alone: below a dev root (/Users/<u>/dev/<repo>/...) it is <repo>, the dev root itself
    is "dev", a home folder (or nothing) is "home", anything else is its last folder."""
    parts = [p for p in cwd.split("/") if p]
    if len(parts) >= 2 and parts[0] in HOME_ROOTS:
        if len(parts) == 2:
            return "home"
        if parts[2] == "dev":
            return printable(parts[3]) if len(parts) > 3 else "dev"
    return printable(parts[-1]) if parts else "home"


def resolve_space(address: str, cwds: Mapping[str, str], infos: Mapping[str, Info]) -> str:
    """The space of a home-machine terminal. `cwds` holds every live terminal of that machine. First its own
    label; else up the parent chain to the first labelled terminal; else the folder of the top of the chain.
    The chain stops at a parent that is missing or has ended; a loop falls back to the terminal's own folder."""
    seen = set()
    current = address
    while True:
        info = infos.get(current)
        if info is not None and info.space:
            return info.space
        seen.add(current)
        parent = info.parent if info is not None else ""
        if not parent or parent not in cwds:
            break
        if parent in seen:
            current = address
            break
        current = parent
    return cwd_space(cwds.get(current, ""))


def space_cwd(name: str, terms: Sequence[Term]) -> str:
    """Where a new shell of a space starts: the folder the space is named after when a terminal is in it (the repo
    folder, not a subfolder), else the folder of its first terminal."""
    for t in terms:
        if t.cwd and cwd_space(t.cwd) == name:
            parts = [p for p in t.cwd.split("/") if p]
            if len(parts) > 3 and parts[0] in HOME_ROOTS and parts[2] == "dev":
                parts = parts[:4]
            return "/" + "/".join(parts)
    return next((t.cwd for t in terms if t.cwd), "")


def natural(text: str) -> List[Tuple[int, int, str]]:
    """Sort key that puts t9 before t13. Only 0-9 count as digits: "²" or "①" pass str.isdigit() but int() refuses
    them, and a name from another machine may hold anything."""
    return [(0, int(p), "") if p[0] in "0123456789" else (1, 0, p.lower())
            for p in re.findall(r"[0-9]+|[^0-9]+", text)]


def first_machine(machines: Sequence[object] = (), setting: Optional[str] = None) -> str:
    """The home machine's hc name: `setting` (HCGUI_FIRST, read at each call) when set; else the only machine
    `hc machine ls` knows (`machines`); else this Mac (LOCAL)."""
    setting = (FIRST if setting is None else setting).strip()
    if setting:
        return setting
    names = list(dict.fromkeys(m.name for m in map(as_machine, machines) if m.name and m.name != LOCAL))
    return names[0] if len(names) == 1 else LOCAL


def home_machine(terms: Sequence[Term], first: str = FIRST) -> str:
    """The default machine: `first` (first_machine) if any terminal is on it, otherwise this Mac."""
    return first if first and any(t.machine == first for t in terms) else LOCAL


def build_groups(terms: Sequence[Term], first: str = FIRST, infos: Optional[Mapping[str, Info]] = None,
                 machines: Sequence[object] = (), names: Optional[Mapping[str, str]] = None,
                 marks: Optional[Mapping[str, str]] = None,
                 order: Optional[Mapping[str, Sequence[str]]] = None) -> Tuple[List[Group], List[Group]]:
    """(spaces, servers). Spaces: the home machine's terminals by space. Servers: every machine as one group with
    all its terminals: each machine `hc machine ls` knows (`machines`, Machine or bare names), also one that runs no
    terminal, so a server just added shows up and an empty one can be forgotten; the home machine (its agents stay
    listed under their spaces: `home`); this Mac only while it runs terminals. A server is drawn as user@host of its
    ssh target (server_label). `names`: the display names (names.json); they only change what is drawn and the
    order. `marks`: address -> account mark (account_marks). Servers come home machine first, then by name, this Mac
    last."""
    infos, names, marks = infos or {}, names or {}, marks or {}
    home = home_machine(terms, first)
    known = {m.name: m for m in map(as_machine, machines)}
    cwds = {t.address: t.cwd for t in terms if t.machine == home}
    spaces: Dict[str, Group] = {}
    rigs: Dict[str, Group] = {}

    def server(name: str) -> Group:
        if name not in rigs:
            alias = server_label(known[name]) if name in known else ""
            rigs[name] = Group("rig:" + name, name, "rig", name, "", alias="" if alias == name else alias,
                               home=name == home)
        return rigs[name]

    for t in terms:
        shown = replace(t, title=names.get("term:" + t.address, ""), mark=marks.get(t.address, "")) \
            if names or marks else t
        if t.machine == home:
            name = resolve_space(t.address, cwds, infos)
            spaces.setdefault(name, Group("space:" + name, name, "space", home, "")).terms.append(shown)
        server(t.machine).terms.append(shown)
    for m in known:
        if m != LOCAL:
            server(m)
    for g in list(spaces.values()) + list(rigs.values()):
        g.title = names.get(g.key, "")
        g.terms.sort(key=lambda t: (natural(t.shown), t.address))
        saved = (order or {}).get(g.key)
        if saved:  # dragged tabs (order.json): that order, terminals it does not name after them, by name
            at = {address: i for i, address in enumerate(saved)}
            g.terms.sort(key=lambda t: at.get(t.address, len(at)))
            g.ordered = True
        if g.kind == "space":
            g.cwd = space_cwd(g.name, g.terms)
    return (sorted(spaces.values(), key=lambda g: (g.name != "home", g.shown.lower(), g.shown, g.key)),
            sorted(rigs.values(), key=lambda g: (not g.home, g.name == LOCAL, g.shown.lower(), g.shown, g.key)))


# ---------------------------------------------------------------------------------------------------------------
# Window title (pure): "<shown terminal> · <server>", sent by every pane of the window (OSC 2)
# ---------------------------------------------------------------------------------------------------------------
NO_TITLE = "hcGUI"  # nothing shown
TITLE_SEP = " · "
TITLE_MAX = 80  # characters
# Ghostty 1.3 (stream_handler windowTitle) ignores a title of 256 bytes or more; an ignored title leaves its "no
# title seen" flag as it was, and an empty OSC 7 after it would then clear the title.
TITLE_BYTES = 240


def title_part(text: str) -> str:
    """One name made safe for the title: every unprintable character (controls, escape, bell, line breaks, format
    marks, odd spaces) becomes a space, runs of spaces become one, none at either end."""
    return " ".join("".join(c if c.isprintable() else " " for c in text).split())


def cut_title(text: str, n: int) -> str:
    """`text` in at most `n` characters, "…" marking a cut."""
    return text if len(text) <= n else (text[:n - 1] + "…" if n > 1 else text[:n])


def window_title(terminal: str, server: str, limit: int = TITLE_MAX) -> str:
    """The window title: "web · me@mini". Both names are cleaned (title_part); one missing: the other
    alone; both: NO_TITLE. Too long: the server keeps up to half the room (more when the terminal's name is short),
    the terminal the rest; it also stays under TITLE_BYTES bytes of UTF-8."""
    name, server = title_part(terminal), title_part(server)
    while True:
        if name and server:
            room = max(2, limit - len(TITLE_SEP))
            keep = min(len(server), max(room // 2, room - len(name)))
            text = cut_title(name, max(1, room - keep)) + TITLE_SEP + cut_title(server, keep)
        else:
            text = cut_title(name or server or NO_TITLE, limit)
        if len(text.encode("utf-8")) <= TITLE_BYTES or limit <= 8:
            return text
        limit -= 4


def server_name(machine: str, machines: Sequence[object] = (), names: Optional[Mapping[str, str]] = None) -> str:
    """A machine's name as its server row draws it (Group.shown): the display name, else user@host of its ssh target
    (server_label), else its hc name; LOCAL for this Mac. Known also while the servers section is hidden."""
    names = names or {}
    known = {m.name: m for m in map(as_machine, machines)}
    return names.get("rig:" + machine) or (server_label(known[machine]) if machine in known else machine)


def shown_title(address: str, terms: Sequence[Term], machines: Sequence[object] = (),
                names: Optional[Mapping[str, str]] = None) -> str:
    """The window title for the terminal at `address` ("" = nothing shown: NO_TITLE): its name as the tab draws it
    (display name, else hc name, else its id), then its server's (server_name). Also for a terminal not listed
    (yet): its id and its machine."""
    if not address:
        return NO_TITLE
    names = names or {}
    term = next((t for t in terms if t.address == address), None)
    name = names.get("term:" + address) or (term.label if term else address.rsplit("/", 1)[-1])
    return window_title(name, server_name(machine_of(address), machines, names))


def tab_title(snap: Optional[dict], address: str) -> Optional[str]:
    """The window title for a tab of the snapshot, or a right pane's shell (its label and server), None when
    `address` is neither."""
    t = tab_of(snap, address)
    if t is None:
        return None
    server = str(t.get("server") or (snap or {}).get("server") or machine_of(address))
    return window_title(str(t.get("label") or address.rsplit("/", 1)[-1]), server)


def tabs_title(snap: Optional[dict], shown: str) -> Optional[str]:
    """The tab bar's window title for the shown terminal: NO_TITLE when nothing is shown, the engine's own title
    when the snapshot was made for that terminal, else the title of its tab. None (keep the title) when not known:
    no snapshot yet, or the terminal is no tab of it."""
    if not shown:
        return NO_TITLE
    if snap is None:
        return None
    if snap.get("shown") == shown and isinstance(snap.get("shown_title"), str) and snap["shown_title"]:
        return window_title(snap["shown_title"], "")
    return tab_title(snap, shown)


def title_escape(title: str) -> bytes:
    """OSC 2 (the pane's title) with `title`, cleaned again: no control character ever reaches the terminal."""
    return b"\033]2;" + window_title(title, "").encode("utf-8") + b"\007"


def summary_status(terms: Sequence[Term]) -> str:
    """The most urgent status in a group: blocked/error, at limit, working, done, idle; "" when none has one."""
    present = {t.look for t in terms}
    return next((s for s in STATUS_ORDER if s in present), "")


@dataclass(frozen=True)
class Item:
    """One selectable sidebar row: a group (address ""), an agent of a group, one of the two "+" rows ("new_space",
    "add_rig" = "+ add server"; group and address ""), a "needs you" row ("needs": group "", the terminal's address)
    or a dev server ("dev": group "", address the port)."""

    kind: str
    group: str
    address: str


NEW_SPACE = Item("new_space", "", "")
ADD_RIG = Item("add_rig", "", "")
PLUS_TEXT = {"new_space": "new space", "add_rig": "add server"}
PLUS_PROMPTS = {"space": "new_space", "rig_target": "add_rig", "rig_name": "add_rig"}  # a typed answer -> its "+" row


def agent_groups(spaces: Sequence[Group], rigs: Sequence[Group]) -> List[Group]:
    """The groups whose agents are listed: every space and server, but not the home machine's server row (its
    terminals are the spaces' terminals: each agent is listed once, under its space)."""
    return [g for g in list(spaces) + list(rigs) if not g.home]


def listed_agents(group: Group, needs: Sequence[Term] = ()) -> List[Term]:
    """The agents of `group` the agents section lists: not one that is in "needs you" now (owner, 24 Nov: "we need
    it only top"); it comes back there once it no longer needs you."""
    waiting = {t.address for t in needs}
    return [t for t in group.terms if t.is_agent and t.address not in waiting]


def lone_place(group: Group, term: Term) -> str:
    """The name drawn dim after an agent that is alone in its space, in place of the space's heading ("notes¹ ·
    docs"): the space's shown name, or "" when that is the agent's own shown name, upper and lower case aside (no
    repetition: "api¹" in the space api). Never a server's name (owner, 24 Nov: "not required, too much info")."""
    if group.kind == "rig" or group.shown.casefold() == term.shown.casefold():
        return ""
    return group.shown


def selectable_items(spaces: Sequence[Group], rigs: Sequence[Group], servers: bool = True,
                     needs: Sequence[Term] = (), devs: Sequence[DevServer] = (), agents: bool = True) -> List[Item]:
    """Cursor order, as drawn: the spaces, "+ new space", the servers, "+ add server", the dev servers, "needs you",
    then the agents of each group (not those in "needs you": listed_agents). `servers` False: the servers section is
    hidden (no server rows, no "+ add server", no agents of servers). `needs`, `devs`: those sections' rows (empty:
    not drawn). `agents` False: the agents section is hidden."""
    rigs = rigs if servers else []
    items = [Item("group", g.key, "") for g in spaces] + [NEW_SPACE]
    items += [Item("group", g.key, "") for g in rigs] + [ADD_RIG] if servers else []
    items += [Item("dev", "", str(d.port)) for d in devs]
    items += [Item("needs", "", t.address) for t in needs]
    if agents:
        items += [Item("agent", g.key, t.address) for g in agent_groups(spaces, rigs) for t in listed_agents(g, needs)]
    return items


def fallback_group(spaces: Sequence[Group], rigs: Sequence[Group], shown: str = "") -> str:
    """The group to open when the saved one cannot be used (first start, or it has gone): the group of the terminal
    shown right now (`shown`, its key); else the first space with an agent, so a first start does not open on an
    empty "home"; else the first space; else the first server; "" when there is nothing at all."""
    if shown and any(g.key == shown for g in list(spaces) + list(rigs)):
        return shown
    with_agent = next((g for g in spaces if any(t.is_agent for t in g.terms)), None)
    if with_agent:
        return with_agent.key
    return (list(spaces) + list(rigs))[0].key if spaces or rigs else ""


# ---------------------------------------------------------------------------------------------------------------
# Account marks (pure): which Claude subscription a session bills, from its label "account" in the core it runs in
# ---------------------------------------------------------------------------------------------------------------
OTHER_MARK = "³"  # an account label that HCGUI_MARKS does not name


def valid_mark(mark: str) -> bool:
    """A mark is one printable character one column wide: not a space, not a combining or wide character, not an
    ASCII letter or digit (a tab label ending with one would be taken for a mark)."""
    return (len(mark) == 1 and mark.isprintable() and not mark.isspace() and not unicodedata.combining(mark)
            and unicodedata.east_asian_width(mark) not in ("W", "F") and not (mark.isascii() and mark.isalnum()))


def parse_marks(text: str) -> Dict[str, str]:
    """HCGUI_MARKS ("personal=¹,work=²") as label value -> mark, in the order given. An entry without "=", with
    an empty label or with a mark that is not valid_mark is left out; a label given twice keeps its last mark."""
    marks: Dict[str, str] = {}
    for entry in text.split(","):
        label, sep, mark = entry.partition("=")
        label, mark = label.strip(), mark.strip()
        if sep and label and valid_mark(mark):
            marks[label] = mark
    return marks


# label account=<value> -> mark (HCGUI_MARKS). No setting: no account label gives a mark. Set: a value it does not
# name gets OTHER_MARK. An unlabelled Claude session on a server whose ssh user is SHARED_USER (HCGUI_SHARED_USER,
# no default) gets SHARED_MARK (HCGUI_SHARED_MARK, default ³): that account bills its own login.
ACCOUNT_MARKS = parse_marks(os.environ.get("HCGUI_MARKS") or "")
SHARED_USER = (os.environ.get("HCGUI_SHARED_USER") or "").strip()
SHARED_MARK = (os.environ.get("HCGUI_SHARED_MARK") or "").strip()
SHARED_MARK = SHARED_MARK if valid_mark(SHARED_MARK) else OTHER_MARK
MARK_CHARS = frozenset(ACCOUNT_MARKS.values()) | {OTHER_MARK, SHARED_MARK}


def ssh_user(machine: Optional[Machine]) -> str:
    """The user part of a machine's ssh target ("guest@mini" -> "guest"); "" without one, or when the target is a
    command (`via`)."""
    if machine is None or machine.via or "@" not in machine.target:
        return ""
    return machine.target.strip().rpartition("@")[0]


def account_mark(agent: str, account: str, user: str = "", marks: Optional[Mapping[str, str]] = None,
                 shared_user: Optional[str] = None, shared_mark: Optional[str] = None) -> str:
    """The mark of one terminal: only Claude Code gets one. A label `account`: its mark in `marks` (HCGUI_MARKS),
    OTHER_MARK for a value not in it, none while `marks` is empty. No label: `shared_mark` on a server whose ssh user
    (`user`) is `shared_user` (HCGUI_SHARED_USER), else none. Unset arguments: the settings, read at each call."""
    marks = ACCOUNT_MARKS if marks is None else marks
    shared_user = SHARED_USER if shared_user is None else shared_user
    shared_mark = SHARED_MARK if shared_mark is None else shared_mark
    if agent != CLAUDE_AGENT:
        return ""
    if account:
        return marks.get(account, OTHER_MARK) if marks else ""
    return shared_mark if shared_user and user == shared_user else ""


def mark_legend(marks: Optional[Mapping[str, str]] = None, shared_user: Optional[str] = None,
                shared_mark: Optional[str] = None, names: Optional[Mapping[str, str]] = None) -> List[Tuple[str, str]]:
    """The marks for the "?" list: (mark, what it stands for), one line per mark, in the order of HCGUI_MARKS:
    its labels, then "other" (OTHER_MARK, only when there are marks), then the shared ssh user. Nothing set: [].
    A label is a subscription's name (its usage file's name is the same label), so it is drawn as the usage lines
    draw it: its display name from `names` (names.json, usage_shown), else the label itself."""
    marks = ACCOUNT_MARKS if marks is None else marks
    shared_user = SHARED_USER if shared_user is None else shared_user
    shared_mark = SHARED_MARK if shared_mark is None else shared_mark
    legend: Dict[str, List[str]] = {}
    for label, mark in marks.items():
        legend.setdefault(mark, []).append(usage_shown(label, names or {}))
    if marks:
        legend.setdefault(OTHER_MARK, []).append("other")
    if shared_user:
        legend.setdefault(shared_mark, []).append(shared_user)
    return [(mark, ", ".join(texts)) for mark, texts in legend.items()]


def account_marks(terms: Sequence[Term], infos: Mapping[str, Info], machines: Sequence[object] = ()) -> Dict[str, str]:
    """address -> mark for every terminal that gets one (account_mark), from the labels hc get gave (`infos`) and
    the machines' ssh users."""
    known = {m.name: m for m in map(as_machine, machines)}
    out: Dict[str, str] = {}
    for t in terms:
        info = infos.get(t.address)
        mark = account_mark(t.agent, info.account if info else "", ssh_user(known.get(t.machine)))
        if mark:
            out[t.address] = mark
    return out


def at_limit(terms: Sequence[Term], infos: Mapping[str, Info], used_up: Collection[str],
             stopped: Collection[str] = ()) -> List[Term]:
    """The terminals, each Claude Code marked `limited` that cannot go on until its subscription's reset: one that says
    so itself (`stopped`: addresses, limit_end), and all on a subscription (label "account") in `used_up`. hc calls
    them working or done, as any other."""
    return [replace(t, limited=True) if t.agent == CLAUDE_AGENT
            and (t.address in stopped or infos.get(t.address, Info()).account in used_up) else t
            for t in terms]


# What Claude Code (seen with 2.1.354 to 2.1.358) says below its input box once its usage is up: "⚠ Usage limit reached ·
# limit resets 5am · …". Only there: an agent that writes about limits has such words above it.
LIMIT_NOTICE = re.compile(r"Usage limit reached · limit resets (?:([A-Z][a-z]{2}) (\d{1,2})(?:, (\d{4}))?,?(?: at)? )?"
                          r"(?:(\d{1,2})(?::(\d\d))? ?([ap])m)?")
BOX_LINE = re.compile(r"\s*─{10}")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
LIMIT_SAME = 900.0  # seconds a notice's time and a subscription's saved reset may differ: the notice is rounded
WEEK_NEAR = 90  # the saved share of the week from which a notice with the week's reset can mean the week's limit


def limit_end(screen: str, since: float) -> float:
    """When the agent on `screen` can go on (seconds since 1970), by its notice: the first such time after `since`, when
    its last turn ended, so a notice left standing after the reset counts no more. 0: no notice; endless: a time that
    cannot be read (then until the notice goes)."""
    lines = screen.splitlines()
    box = next((i for i in range(len(lines) - 1, -1, -1) if BOX_LINE.match(lines[i])), None)
    found = LIMIT_NOTICE.search(" ".join(line.strip() for line in lines[box + 1:])) if box is not None else None
    if found is None:
        return 0.0
    month, day, year, hour, minute, half = found.groups()
    if hour is None or (month and month not in MONTHS):
        return float("inf")
    start = datetime.datetime.fromtimestamp(since)
    try:
        end = start.replace(hour=int(hour) % 12 + (12 if half == "p" else 0), minute=int(minute or 0), second=0,
                            microsecond=0)
        if month:
            end = end.replace(year=int(year or end.year), month=MONTHS.index(month) + 1, day=int(day))
            if not year and end < start - datetime.timedelta(days=180):  # said in December of January
                end = end.replace(year=end.year + 1)
        elif end <= start:
            end += datetime.timedelta(days=1)
    except ValueError:
        return float("inf")
    return end.timestamp()


def subscriptions_up(usage: Sequence["Usage"], ends: Mapping[str, float], infos: Mapping[str, Info],
                     now: float) -> FrozenSet[str]:
    """The subscriptions that are used up: by their saved numbers (Usage.used_up), and those one of whose agents says so
    (`ends`: address -> limit_end). The second because an idle agent can save its older, lower number again. Its reset
    must be that subscription's, as a session may run on another login than its label says. The limit of one model alone
    (Fable's) has the week's reset too, and the notice does not say which it is: then the week must be nearly used."""
    said = {(infos.get(a, Info()).account, end) for a, end in ends.items() if end > now}
    return frozenset(u.name for u in usage if u.used_up(now) or any(
        name == u.name and (abs(end - u.resets_at) <= LIMIT_SAME
                            or u.week >= WEEK_NEAR and abs(end - u.week_resets_at) <= LIMIT_SAME)
        for name, end in said))


def with_mark(name: str, mark: str, room: int) -> str:
    """`name` and its mark in `room` screen columns: the name is cut (marked "…"), never the mark, unless the room
    is too small for anything but the mark's own column."""
    if not mark:
        return clip(name, room)
    if text_width(name) + text_width(mark) <= room:
        return name + mark
    return clip(name, room - text_width(mark)) + mark if room > text_width(mark) else clip(name + mark, room)


def clip_marked(text: str, room: int) -> str:
    """clip() for a label that may end with an account mark (the tab bar's labels): the mark stays."""
    if len(text) > 1 and text[-1] in MARK_CHARS:
        return with_mark(text[:-1], text[-1], room)
    return clip(text, room)


# ---------------------------------------------------------------------------------------------------------------
# "needs you" (pure): agents waiting for the user
# ---------------------------------------------------------------------------------------------------------------
# hc's statuses (OSC 7501): "blocked" = a person is needed (a permission or a question), "error" = read why, then
# send or kill. Both stay listed while they last. "done" stays listed until the terminal was shown after it got done.
NEEDS_ALWAYS = ("blocked", "error")
SEEN_MAX = 500  # entries kept in seen.json


def needs_you(terms: Sequence[Term], seen: Mapping[str, int], shown: str = "") -> List[Term]:
    """The terminals for "needs you": blocked or error, and done that was not looked at since it got done (seen:
    address -> the turn it was last shown at; hc's turn goes up each time the status leaves "working", so a newer
    "done" has a higher turn). The terminal this window shows is left out: it is being looked at. Blocked and error
    first, then done, each by name."""
    out = [t for t in terms if t.address != shown and t.is_agent
           and (t.status in NEEDS_ALWAYS or (t.status == "done" and seen.get(t.address) != t.turn))]
    return sorted(out, key=needs_place)


def needs_place(term: Term) -> Tuple[bool, object, str]:
    """Where a terminal stands in "needs you"."""
    return term.status == "done", natural(term.shown), term.address


def next_needed(terms: Sequence[Term], seen: Mapping[str, int], shown: str = "") -> str:
    """The address Option+Space shows: the one below the shown terminal in "needs you", then from the top again, so
    pressing it again and again passes all of them; the top one when the shown terminal needs nothing (any more).
    "" when nobody else needs you."""
    rows = needs_you(terms, seen, shown)
    here = next((t for t in terms if t.address == shown and t.status in (*NEEDS_ALWAYS, "done")), None)
    below = [t for t in rows if needs_place(t) > needs_place(here)] if here is not None else []
    return (below or rows)[0].address if rows else ""


def mark_seen(seen: Mapping[str, int], terms: Sequence[Term], shown: str) -> Dict[str, int]:
    """seen.json after a look: the shown terminal, when it is done, counts as looked at for its turn. Entries of a
    machine that has terminals listed but no longer this one go (ended); a machine that is not listed now (asleep,
    not connected) keeps its entries, so its done agents do not all come back once it is. At most SEEN_MAX."""
    out = dict(seen)
    term = next((t for t in terms if t.address == shown), None) if shown else None
    if term is not None and term.status == "done":
        out.pop(shown, None)  # to the end: the newest are kept
        out[shown] = term.turn
    listed = {t.address for t in terms}
    machines = {t.machine for t in terms}
    out = {a: n for a, n in out.items() if a in listed or machine_of(a) not in machines}
    return dict(list(out.items())[-SEEN_MAX:])


def clean_seen(data: Mapping[object, object]) -> Dict[str, int]:
    """The usable entries of seen.json: address -> a whole number of 0 or more."""
    return {k: v for k, v in data.items()
            if isinstance(k, str) and k and isinstance(v, int) and not isinstance(v, bool) and v >= 0}


def name_parts(name: str, mark: str, place: str, room: int) -> Tuple[str, str]:
    """A name with its account mark, then " · <place>" (a server, a group), in `room` columns, as (the name and
    mark, the place part), so the two can be drawn apart. The name keeps at least half the room; the place is cut,
    or left out (the name gets the whole room) when under 3 of its own columns would be left. No place: ("" for
    the second)."""
    own = name + mark
    if not place:
        return with_mark(name, mark, room), ""
    tail = " · " + place
    if text_width(own) + text_width(tail) <= room:
        return own, tail
    head = with_mark(name, mark, max(room // 2, room - text_width(tail)))
    rest = room - text_width(head)
    return (head, clip(tail, rest)) if rest >= len(" · ") + 3 else (with_mark(name, mark, room), "")


def needs_text(name: str, mark: str, server: str, room: int) -> str:
    """A "needs you" row's name in `room` columns: the name with its account mark, then " · <server>" when it is not
    on the home machine (name_parts)."""
    return "".join(name_parts(name, mark, server, room))


# ---------------------------------------------------------------------------------------------------------------
# The keychain check (pure): is the home machine's login keychain unlocked, as its core sees it?
# ---------------------------------------------------------------------------------------------------------------
# Run by `hc exec` (in the home core: its child, so in the core's own login context, not this Mac's or an ssh
# login's). show-keychain-info only reads the keychain's settings: exit 0 when unlocked; locked, macOS refuses
# without a prompt ("User interaction is not allowed.", exit 36 = errSecInteractionNotAllowed). It never unlocks
# and never asks for a password. $HOME is the home machine's: nothing typed here reaches the line.
KEYCHAIN_SCRIPT = 'exec /usr/bin/security show-keychain-info "$HOME/Library/Keychains/login.keychain-db"'
KEYCHAIN_SECONDS = 4 * 3600.0  # at the start, then every 4 hours
KEYCHAIN_LOCKED_SECONDS = 60.0  # only while locked (the red line is up): so it goes soon after the unlock
# the check could not run (machine asleep, not connected, an hc without exec, no Mac): again in 5 minutes, then
# twice as long after each failure in a row, up to the 4 hours; never a call every 5 minutes for good
KEYCHAIN_FAILED_SECONDS = 300.0
EXEC_TIMEOUT = 20  # seconds hc lets the program run
KEYCHAIN_TEXTS = (" keychain locked: sessions bill the API", " keychain locked: API billing", " keychain locked",
                  " keychain", "! key", "!")
KEYCHAIN_NOTICE = ("keychain locked: Claude sessions bill the API (\"Credit balance too low\"). Terminal unlock is "
                   "shown.")
UNLOCK_NAME = "unlock"


def exec_args(machine: str, script: str) -> List[str]:
    """`hc exec` arguments for a fixed sh script on `machine` (no --on for this Mac): JSON, so its exit code and its
    output come back apart from hc's own."""
    on = [] if machine == LOCAL else ["--on", machine]
    return ["exec", "--json", "--timeout", str(EXEC_TIMEOUT), *on, "/bin/sh", "-c", script]


def exec_result(raw: str) -> Tuple[Optional[int], str, str, bool]:
    """(exit code or None, stdout, stderr, timed out) from `hc exec --json` (herdr-core 0.1.21's ExecResult: the
    output base64). Junk raises ValueError."""
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("unexpected hc exec output")
    code = data.get("code")

    def text(key: str) -> str:
        value = data.get(key, "")
        if not isinstance(value, str):
            raise TypeError(key)
        return base64.b64decode(value, validate=True).decode("utf-8", "replace")

    try:
        out, err = text("stdout"), text("stderr")
    except (ValueError, TypeError) as exc:
        raise ValueError("unexpected hc exec output") from exc
    return (code if isinstance(code, int) and not isinstance(code, bool) else None), out, err, \
        data.get("timed_out") is True


def parse_keychain(raw: str) -> str:
    """"unlocked", "locked" or "failed" from the keychain check's `hc exec --json` answer. Exit 0: unlocked. No
    login keychain there ("could not be found"), a signal or a timeout: failed (nothing is drawn). So are exit 126
    and 127: the shell's own answer where there is no `security` to run (the home machine is no Mac), and nothing
    is locked there. Any other exit of security: locked."""
    try:
        code, _, err, timed_out = exec_result(raw)
    except ValueError:
        return "failed"
    if timed_out or code is None:
        return "failed"
    if code == 0:
        return "unlocked"
    return "failed" if code in (126, 127) or "could not be found" in err else "locked"


# The roles a terminal can get by name: the agent files of its project (.claude/agents in its folder, $1, or one above
# it, below the home folder) and of the account's config folders (~/.claude/agents, ~/.claude-*/agents), as role.sh
# finds them; "hook" first when Claude Code there runs role.sh and the file is there.
ROLES_SCRIPT = ('[ -r "$HOME/.local/share/hcgui/role.sh" ] && '
                'grep -qs hcgui/role.sh "$HOME"/.claude/settings.json "$HOME"/.claude-*/settings.json && echo hook; '
                'list() { for f in "$1"/agents/*.md; do [ -f "$f" ] && f=${f##*/} && echo "role ${f%.md}"; '
                'done; }; at=$1; '
                'while case $at in /?*) [ "$at" != "$HOME" ];; *) false;; esac do list "$at/.claude"; '
                'at=$(dirname "$at"); done; for c in "$HOME"/.claude "$HOME"/.claude-*; do list "$c"; done; exit 0')
ROLES_TIMEOUT = 10.0  # seconds the sidebar waits for them
# What is in one folder ($1), for the files window (FilesWindow): each entry as "d" (a folder, also behind a link) or
# "f", its name as it is on disk, and a NUL (a name may hold anything else, a line break too); hidden ones too, never
# "." and "..". One folder at a time: a project can hold 300,000 files. Past FILES_MAX entries: "m", and no more. Exit
# 3: no such folder; 4: it cannot be read (ls: macOS can refuse a folder whose permissions look fine; -f, no sorting,
# is not in BusyBox's ls).
FILES_MAX = 5000
FILES_SCRIPT = ('cd -- "$1" 2>/dev/null || { [ -d "$1" ] && exit 4; exit 3; }; '
                'ls -f >/dev/null 2>&1 || ls >/dev/null 2>&1 || exit 4; '
                'n=0; for f in * .[!.]* ..?*; do if [ -d "$f" ]; then k=d; elif [ -e "$f" ] || [ -L "$f" ]; then k=f; '
                f'else continue; fi; n=$((n + 1)); [ "$n" -le {FILES_MAX} ] || {{ printf "m\\0"; break; }}; '
                'printf "%s%s\\0" "$k" "$f"; done; exit 0')
FILES_ERRORS = {3: "not there any more", 4: "cannot be read"}
ROLE_AGENT = "agent:"  # a role that is the name of an agent file
ROLE_NAME = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9._-]{0,99}")  # what role.sh takes as a name
ROLE_MAX = 500  # characters of a role in one's own words


def parse_roles(raw: str) -> Tuple[List[str], bool]:
    """(the agent files' names, sorted, each once; does Claude Code there run role.sh?) from ROLES_SCRIPT's answer
    (`hc exec --json`). Junk, a signal or a timeout raises ValueError."""
    code, out, _, timed_out = exec_result(raw)
    if timed_out or code != 0:
        raise ValueError("no list of agents")
    lines = out.splitlines()
    names = {line[5:] for line in lines if line.startswith("role ") and ROLE_NAME.fullmatch(line[5:])}
    return sorted(names, key=lambda n: (n.lower(), n)), "hook" in lines


def files_args(machine: str, folder: str) -> List[str]:
    """`hc exec` arguments that list `folder` on `machine` (FILES_SCRIPT); the folder is an argument of the script,
    never part of it."""
    return [*exec_args(machine, FILES_SCRIPT), "files", folder]


def parse_files(raw: str) -> Tuple[List[Tuple[str, bool]], bool]:
    """([(name, is it a folder)], were some left out?) from FILES_SCRIPT's answer (`hc exec --json`). A folder that
    is not there or cannot be read, junk and a timeout raise ValueError with the words the files window shows."""
    code, out, _, timed_out = exec_result(raw)
    if timed_out or code != 0:
        raise ValueError(FILES_ERRORS.get(code or 0, "could not be listed"))
    *entries, rest = out.split("\0")  # `rest`: "", or the start of a name where hc cut the answer
    return [(e[1:], e[0] == "d") for e in entries if len(e) > 1 and e[0] in "df"], bool(rest) or "m" in entries


@dataclass(frozen=True)
class FileRow:
    """One line of the files window's tree. `note`: what is said after an open folder's name (FileTree.note)."""

    path: str
    name: str
    depth: int
    folder: bool
    open: bool = False
    note: str = ""

    @property
    def text(self) -> str:
        """The line as drawn, without its note: folders with their arrow and a "/"."""
        mark = ("▾ " if self.open else "▸ ") if self.folder else "  "
        return "  " * self.depth + mark + printable(self.name) + ("/" if self.folder else "")


class FileTree:
    """The folders read so far below `root`, and which are open (pure: FilesWindow reads and draws them). `hidden`:
    names that start with a dot are shown."""

    def __init__(self, root: str) -> None:
        self.root = root.rstrip("/") or "/"
        self.open: Set[str] = set()
        self.hidden = False
        self.listed: Dict[str, Tuple[List[Tuple[str, bool]], bool]] = {}  # folder -> parse_files's answer, sorted
        self.errors: Dict[str, str] = {}

    def put(self, folder: str, entries: Sequence[Tuple[str, bool]], more: bool) -> None:
        """What `folder` holds: folders first, then by name as the tabs are (natural)."""
        self.listed[folder] = (sorted(entries, key=lambda e: (not e[1], natural(e[0]), e[0])), more)
        self.errors.pop(folder, None)

    def failed(self, folder: str, why: str) -> None:
        self.listed.pop(folder, None)
        self.errors[folder] = why

    def shut(self, folder: str) -> None:
        """Close a folder and those open below it."""
        self.open = {f for f in self.open if f != folder and not f.startswith(folder + "/")}

    def inside(self, folder: str) -> List[Tuple[str, bool]]:
        """What is shown of `folder`; [] while it is not read."""
        entries = self.listed.get(folder, ([], False))[0]
        return [e for e in entries if self.hidden or not e[0].startswith(".")]

    def note(self, folder: str) -> str:
        """What an open folder's line says besides its entries: why there are none, or that some are left out."""
        if folder in self.errors:
            return self.errors[folder]
        if folder not in self.listed:
            return ""
        entries, more = self.listed[folder]
        if more:
            return f"only the first {min(FILES_MAX, len(entries))} are listed"
        return "" if self.inside(folder) else ("only hidden files" if entries else "empty")

    def rows(self) -> List[FileRow]:
        """The lines, top to bottom (the root itself has none: it is the window's title)."""
        out: List[FileRow] = []

        def add(folder: str, depth: int) -> None:
            for name, is_folder in self.inside(folder):
                path = folder.rstrip("/") + "/" + name
                is_open = is_folder and path in self.open
                out.append(FileRow(path, name, depth, is_folder, is_open, self.note(path) if is_open else ""))
                if is_open:
                    add(path, depth + 1)

        add(self.root, 0)
        return out


def copyable(path: str) -> bool:
    """May this path go to the clipboard? Not with a line break or another control character in it (pasted into a
    shell, the rest of the name would run as a command), nor with one that could not be read (the copy would name no
    file)."""
    return not any(unicodedata.category(c) in ("Cc", "Zl", "Zp", "Cs") or c == "\ufffd" for c in path)


def role_agent(role: str) -> str:
    """The agent file a role names ("agent:<name>"), "" for one in words ("agent: fix the login page" is one too)."""
    name = role[len(ROLE_AGENT):] if role.startswith(ROLE_AGENT) else ""
    return name if ROLE_NAME.fullmatch(name) else ""


def role_name(role: str) -> str:
    """A role as drawn: the agent's name, or the words."""
    return role_agent(role) or role


def role_entries(roles: Sequence[str], role: str) -> List[Entry]:
    """The list "Role assignment" opens: one's own words, "No role" while there is one, then the agents by name. The
    one it has now says so."""
    own = bool(role) and not role_agent(role)
    return ([Entry("role write", "Write your own…", "now" if own else "")] +
            ([Entry("role none", "No role", "")] if role else []) +
            [Entry("role " + ROLE_AGENT + r, r, "now" if role == ROLE_AGENT + r else "") for r in roles])


def menu_page(entries: Sequence[Entry], at: int, room: int) -> List[Entry]:
    """The part of a long list from entry `at` that fits `room` lines, its last line "More…" when it does not all
    fit (after the last part: the first one again)."""
    if len(entries) <= room:
        return list(entries)
    return [*entries[at:at + max(1, room - 1)], Entry("role more", "More…", "")]


# The branch and the changes of the repository the folder $1 is in, for the team window: git's first line
# ("## main...origin/main"), then how many lines it has with that one. It reads only: no index written while an agent works there (--no-optional-locks). And
# it runs no program that the repository's own settings name: core.fsmonitor off, nothing asked inside a submodule
# (dirty), nothing fetched (a clone without the files' contents; no renames, which need them). A filter cannot be
# switched off (filter.<name>.clean, .process): with one of the repository's own only the first line, without a number.
# Those of the person's own settings (Git LFS) run as with their git. 129: a git before 2.26 does not tell whose it is.
# Exit 3: no such folder; 5: no git (on a Mac without Apple's command line tools /usr/bin/git only opens a window that
# offers them); 128, in English: git's own.
GIT_SCRIPT = ('g=$(command -v git) || exit 5; '
              '[ "$g" != /usr/bin/git ] || [ "$(uname)" != Darwin ] || xcode-select -p >/dev/null 2>&1 || exit 5; '
              'cd -- "$1" 2>/dev/null || exit 3; '
              'export LC_ALL=C GIT_NO_LAZY_FETCH=1; '
              'f=$(git config --show-scope --name-only --get-regexp "^filter[.].*[.](clean|process)\\$" 2>/dev/null); '
              'if [ $? = 129 ] || printf "%s\\n" "$f" | grep -Eq "^(local|worktree)"; then '
              'printf "## %s\\n" "$(git symbolic-ref --short -q HEAD || echo "HEAD (no branch)")"; exit 0; fi; '
              's=$(git --no-optional-locks -c core.fsmonitor=false status --porcelain --branch '
              '--untracked-files=normal --no-renames --ignore-submodules=dirty) || exit; '
              'printf "%s\\n" "$s" | sed -n 1p; printf "%s\\n" "$s" | wc -l')


def git_args(machine: str, folder: str) -> List[str]:
    """`hc exec` arguments of GIT_SCRIPT; the folder is an argument of the script, never part of it."""
    return [*exec_args(machine, GIT_SCRIPT), "git", folder]


def parse_git(raw: str) -> str:
    """"main · 3 changes" from GIT_SCRIPT's answer (`hc exec --json`), or "main" when the changes are not counted; why
    there is none, where that is known, else "". A change is a line of `git status`: a file, or a new folder as a whole.
    ValueError when git was too slow: nothing new is known."""
    code, out, err, timed_out = exec_result(raw)
    if timed_out:
        raise ValueError("git took too long")
    if code == 3:
        return FILES_ERRORS[3]
    if code != 0:
        return "not a git folder" if "not a git repository" in err else ""
    head, _, count = out.strip().partition("\n")
    if not head.startswith("## ") or count.strip() and not count.strip().isdecimal():
        return ""
    branch = head[3:]
    for start in ("No commits yet on ", "Initial commit on "):
        branch = branch[len(start):] if branch.startswith(start) else branch
    branch = "no branch" if branch == "HEAD (no branch)" else printable(branch.split("...", 1)[0])
    if not count.strip():
        return branch
    changes = int(count) - 1
    return f"{branch} · " + ("no changes" if changes < 1 else "1 change" if changes == 1 else f"{changes} changes")


@dataclass(frozen=True)
class Member:
    """An agent of a team: what the sidebar writes (its address, its name and mark as drawn there, hc's word for the
    program, the folder it was started in), then what `hc get` tells (member_facts)."""

    address: str
    name: str
    agent: str = ""
    mark: str = ""
    start: str = ""
    status: str = ""
    message: str = ""  # what it said with that status ("You've hit your 5-hour limit")
    since: int = 0  # when hc got that status and message (ms; 0: not known)
    title: str = ""  # what its session is about, as the program tells its terminal
    role: str = ""
    folder: str = ""  # where it runs now ("": not known)
    limit: str = ""  # not "": the sidebar says it waits for its subscription's limit (at_limit)

    @property
    def state(self) -> str:
        """The status to draw: hc's, but for one that waits for its limit while it says it works."""
        return AT_LIMIT if self.limit and self.status in LIMITED else self.status

    @property
    def place(self) -> str:
        return self.folder or self.start

    @property
    def problem(self) -> bool:
        return self.status in TEAM_PROBLEMS


def member_facts(raw: str) -> Dict[str, Any]:
    """The Member fields `hc get <address> --json` tells; no "folder" while hc tells none (the last one stays). Junk
    raises ValueError; junk fields count as absent."""
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("unexpected hc get output")
    status, labels, since = data.get("status"), data.get("labels"), data.get("status_ms")
    status, labels = status if isinstance(status, dict) else {}, labels if isinstance(labels, dict) else {}

    def text(value: object) -> str:
        return printable(value).strip() if isinstance(value, str) else ""

    facts: Dict[str, Any] = {
        "status": text(status.get("state")), "message": text(status.get("msg")), "title": text(data.get("title")),
        "role": text(labels.get("role")),
        "since": since if isinstance(since, int) and not isinstance(since, bool) and since > 0 else 0}
    folder = front_folder(data.get("foreground"))
    return {**facts, "folder": folder} if folder else facts


def status_words(member: Member, now: float) -> str:
    """"done 5 min": the status, and for how long. hc's time starts again with each message, so an agent that says what
    it is doing while it works gets no time: it would not be how long it has worked. Nor does one at its limit: hc's
    time is that of the work before."""
    status = member.state or "no status"
    if not member.since or not member.status or status == AT_LIMIT or status == "working" and member.message:
        return status
    minutes = int(now - member.since / 1000) // 60
    if minutes < 1:
        return status + " just now"
    hours = minutes // 60
    return f"{status} " + (f"{minutes} min" if not hours else f"{hours} h" if hours < 48 else f"{hours // 24} days")


def team_count(members: Sequence[Member]) -> str:
    """"4 agents · 1 working · 2 done", the most urgent first; those without a status only in the whole."""
    if not members:
        return "no agents in this space"
    counts = [(sum(m.state == s for m in members), s) for s in STATUS_ORDER]
    return " · ".join([f"{len(members)} agent" + ("s" if len(members) > 1 else "")] + [f"{n} {s}" for n, s in counts if n])


@dataclass(frozen=True)
class TeamRow:
    """A line of the team window: a "folder" (with how many agents run in it), a "member", "why" (the reason of the
    blocked or failed one above it) or "blank"."""

    kind: str
    folder: str = ""
    count: int = 0
    member: Optional[Member] = None


def team_rows(members: Sequence[Member]) -> List[TeamRow]:
    """The team by folder, so two agents that could write over each other's work stand together. Folders and agents
    with a problem come first, then agents with a role, then by name."""
    folders: Dict[str, List[Member]] = {}
    for m in members:
        folders.setdefault(m.place, []).append(m)
    out: List[TeamRow] = []
    for folder in sorted(folders, key=lambda f: (not any(m.problem for m in folders[f]), not f, natural(f), f)):
        out += ([TeamRow("blank")] if out else []) + [TeamRow("folder", folder, len(folders[folder]))]
        for m in sorted(folders[folder], key=lambda m: (not m.problem, not m.role, natural(m.name), m.address)):
            out.append(TeamRow("member", member=m))
            if m.problem and m.message:
                out.append(TeamRow("why", member=m))
    return out


def keychain_due(last: Optional[float], state: str, now: float, fails: int = 1) -> bool:
    """Is a keychain check due? At the start (`last` None), then KEYCHAIN_SECONDS after the last one; sooner while it
    is locked (KEYCHAIN_LOCKED_SECONDS), and after a failed check (`fails` in a row) KEYCHAIN_FAILED_SECONDS,
    doubled for each further failure, at most KEYCHAIN_SECONDS."""
    if last is None:
        return True
    if state == "locked":
        wait = KEYCHAIN_LOCKED_SECONDS
    elif state == "failed":
        wait = min(KEYCHAIN_FAILED_SECONDS * 2 ** min(max(0, fails - 1), 16), KEYCHAIN_SECONDS)
    else:
        wait = KEYCHAIN_SECONDS
    return now - last >= wait


def keychain_text(room: int) -> str:
    """The red line in `room` columns: the longest of KEYCHAIN_TEXTS that fits."""
    return next((t for t in KEYCHAIN_TEXTS if text_width(t) <= room), "")


# ---------------------------------------------------------------------------------------------------------------
# The 5-hour usage (pure): how much of each Claude subscription's 5-hour window is used, one line per subscription
# ---------------------------------------------------------------------------------------------------------------
# usage.sh, Claude Code's status line command on the home machine (one `sh usage.sh <name>` per config folder),
# saves the rate_limits.five_hour numbers Claude Code hands it after each answer to
# ~/.local/state/hcgui/usage/<name>.json there, one line of JSON. hcGUI only reads those files, through the home
# core (`hc exec`, the default folder of the account that core runs as): no login, no token, no network of its own.
# The number is the last one a session there saw: use elsewhere (claude.ai, the phone) shows up only with the next
# answer on that machine. At most USAGE_FILES files, USAGE_BYTES each; the script always ends with 0, so only hc's
# own failures fail.
USAGE_FILES = 64
USAGE_BYTES = 4096
USAGE_SCRIPT = ('n=0; for f in "$HOME"/.local/state/hcgui/usage/*.json; do [ "$n" -lt ' + str(USAGE_FILES) +
                ' ] || break; if [ -f "$f" ]; then /usr/bin/head -c ' + str(USAGE_BYTES) +
                ' "$f"; echo; n=$((n + 1)); fi; done; exit 0')
USAGE_SECONDS = 600.0  # at the start, then every 10 minutes (r: at once); every minute was too much for the owner
# the check could not run (the home machine asleep, not connected): nothing is drawn, and it runs again in 10
# minutes (never sooner than a check that worked), then twice as long after each failure in a row, at most every
# hour (as the keychain check, with a shorter ceiling: the number goes stale in minutes, a locked keychain does not)
USAGE_FAILED_SECONDS = 600.0
USAGE_FAILED_MAX = 3600.0
USAGE_NAME = re.compile(r"[A-Za-z0-9._-]{1,32}")  # as usage.sh: it is the file's name too
USAGE_MAX = 6  # subscriptions drawn at most
USAGE_RESETS_MAX = 10 ** 10  # a resets_at after the year 2286 is junk (no reset time is drawn; it says only "passed")
USAGE_HIGH = 95  # from it the line is red (the keychain warning's colour); dim always, as the owner asked (24 Nov)
USED_UP = 99  # from it a subscription counts as used up (owner, 26 Dec): the last saved number is often just below 100
# Lines the list keeps before usage lines are drawn: both parts of the separator (rule_limits: "spaces" and a row,
# the line, "agents" and a row). Below that the usage lines go, all of them: never half the subscriptions.
USAGE_LIST_MIN = 5


@dataclass(frozen=True)
class Usage:
    """One subscription's 5-hour window, as usage.sh saved it: its name (the `sh usage.sh <name>` argument, the
    account label), the share used (0-100, may be fractional) and when the window resets (Unix epoch seconds). The
    same of its week: not drawn, only for used_up."""

    name: str
    used: float
    resets_at: int
    week: float = 0.0
    week_resets_at: int = 0

    def used_up(self, now: float) -> bool:
        """Is one of its two limits reached, and not reset yet?"""
        return self.used >= USED_UP and self.resets_at > now or self.week >= USED_UP and self.week_resets_at > now

    def percent(self, now: float) -> int:
        """The share to draw, a whole number (half up), 0-100. A window whose resets_at has passed: 0 (the next
        window starts with the next message, and nothing was used in it yet)."""
        if self.resets_at <= now:
            return 0
        return max(0, min(100, int(self.used + 0.5)))


def usage_enabled() -> bool:
    """Is the 5-hour usage on? Not with HCGUI_USAGE=0 (read at each call): no check, no lines."""
    return os.environ.get("HCGUI_USAGE", "1") != "0"


def parse_usage(out: str) -> List[Usage]:
    """USAGE_SCRIPT's output (one JSON object per line, as usage.sh writes them) as at most USAGE_MAX subscriptions,
    by name. A line is left out unless it is an object with a valid name (USAGE_NAME), a five_hour object whose
    used_percentage is a finite number (not true/false) and whose resets_at is a whole number from 0 to
    USAGE_RESETS_MAX. A name given twice keeps its first line.

    Never raises on what a file holds: a line json reads but Python cannot use is left out too, as any junk (a
    file in that folder may be hand-written or broken, not usage.sh's): a whole number too large for a float
    (OverflowError; jq keeps such a literal as it is) and nesting deeper than the stack (RecursionError, Python
    3.9's json). An exception here would leave the check before it counted (fetch_usage: a failure, backing off)."""
    found: Dict[str, Usage] = {}
    for line in out.splitlines():
        try:
            entry = usage_entry(json.loads(line))
        except (ValueError, TypeError, OverflowError, RecursionError):
            continue
        if entry is not None:
            found.setdefault(entry.name, entry)
    return [found[n] for n in sorted(found, key=lambda n: (natural(n), n))][:USAGE_MAX]


def usage_entry(data: object) -> Optional[Usage]:
    """One parsed line of parse_usage as a Usage, or None when it is not one (parse_usage says what is kept).
    float() of an int too large raises OverflowError, which parse_usage catches."""
    if not isinstance(data, dict):
        return None
    name, five, week = data.get("name"), usage_window(data.get("five_hour")), usage_window(data.get("seven_day"))
    if not isinstance(name, str) or not USAGE_NAME.fullmatch(name) or five is None:
        return None
    return Usage(name, *five, *(week or ()))


def usage_window(data: object) -> Optional[Tuple[float, int]]:
    """(share used, when it resets) of one window, None when that is not what it holds."""
    if not isinstance(data, dict):
        return None
    used, resets = data.get("used_percentage"), data.get("resets_at")
    if not isinstance(used, (int, float)) or isinstance(used, bool) or not math.isfinite(float(used)):
        return None
    if not isinstance(resets, int) or isinstance(resets, bool) or not 0 <= resets <= USAGE_RESETS_MAX:
        return None
    return float(used), resets


def usage_due(last: Optional[float], now: float, fails: int = 0) -> bool:
    """Is a usage check due? At the start (`last` None), then USAGE_SECONDS after the last one; after a failed check
    (`fails` in a row) USAGE_FAILED_SECONDS, doubled for each further failure, at most USAGE_FAILED_MAX."""
    if last is None:
        return True
    if fails > 0:
        wait = min(USAGE_FAILED_SECONDS * 2 ** min(fails - 1, 16), USAGE_FAILED_MAX)
    else:
        wait = USAGE_SECONDS
    return now - last >= wait


USAGE_CLIP_MIN = 4  # columns of a name kept before its "…" in the cut form; fewer: the mark alone (a name of 4
# columns or less is never cut there)
USAGE_SHARE = 4  # columns of the share in the lined-up forms: "100%"


def usage_texts(entries: Sequence[Usage], now: float, room: int, marks: Optional[Mapping[str, str]] = None,
                names: Optional[Mapping[str, str]] = None) -> List[str]:
    """One line per subscription in `room` columns, every line in the same form: the widest that fits them all.

        " claude¹  42%"     the name, its account mark (HCGUI_MARKS; none: the name alone), the share used
        " claude¹ 42%"
        " Personal…¹  42%"  the names cut to fit, the mark kept (as a row's name: with_mark); only while every
                            name keeps at least USAGE_CLIP_MIN columns before its "…"
        " ¹ 42%"            the mark alone (no mark: the name, cut to fit)

    The name is the subscription's display name (`names`: names.json, usage_shown), else its usage file's name; a
    display name may be 32 columns or more (wide characters), so a single long one would otherwise leave every line
    with its mark alone at the default width. The mark is looked up by the file's name (the account label), never
    by the display name. In the first and the third form the names are padded to the longest one and the share
    takes USAGE_SHARE columns, so the shares line up. No reset time (owner, 24 Nov: "no need for the 'resets
    xx:xx'"): the line is the name and the share only. A window that has passed shows 0% (Usage.percent). A line
    nothing fits in is ""."""
    marks = ACCOUNT_MARKS if marks is None else marks
    names = {} if names is None else names
    if not entries:
        return []
    shown = [usage_shown(u.name, names) for u in entries]
    tags = [marks.get(u.name, "") for u in entries]  # right after the name (owner, 24 Nov: no space before it)
    shares = [u.percent(now) for u in entries]

    def lined_up(labels: Sequence[str]) -> List[str]:
        pad = max(text_width(label) for label in labels)
        return [f" {lb}{' ' * (pad - text_width(lb))} {sh:>{USAGE_SHARE - 1}}%" for lb, sh in zip(labels, shares)]

    labels = [name + tag for name, tag in zip(shown, tags)]
    forms = [lined_up(labels), [f" {lb} {sh}%" for lb, sh in zip(labels, shares)]]
    label_room = room - 2 - USAGE_SHARE  # the space before the name and the one before the share
    if all(label_room - text_width(tag) >= min(text_width(name), USAGE_CLIP_MIN + 1) for name, tag in zip(shown, tags)):
        forms.append(lined_up([with_mark(name, tag, label_room) for name, tag in zip(shown, tags)]))
    for lines in forms:
        if all(text_width(line) <= room for line in lines):
            return lines
    out = []
    for u, name, share in zip(entries, shown, shares):
        tail = f" {share}%"
        name = marks.get(u.name, "") or clip(name, room - 1 - len(tail))
        line = f" {name}{tail}"
        out.append(line if name and text_width(line) <= room else (tail if len(tail) <= room else ""))
    return out


def usage_tone(percent: int) -> str:
    """How a line with this share is drawn: "" (dim) or "high" (USAGE_HIGH and more: dim too, in the keychain
    warning's colour). The lines stay quiet beside the list: never bold, never normal."""
    return "high" if percent >= USAGE_HIGH else ""


# ---------------------------------------------------------------------------------------------------------------
# Dev servers (pure): pages of the home machine, opened in this Mac's browser
# ---------------------------------------------------------------------------------------------------------------
# Two kinds, one row per port: a port one program (HCGUI_DEV_PROGRAM, default node) listens on for other machines,
# and a port `tailscale serve --tcp` passes on to a program, any one, that listens on the machine itself
# (127.0.0.1). A forward with nothing behind it now is no row. DEV_SCRIPT asks once for all of it, each part after a
# marker line of its own: lsof for the listeners, "--cwd" lsof for their folders, "--page" the folder Python's
# http.server was told to serve (its --directory; the folder it was started in says nothing), "--serve" Tailscale's
# forwards. Of the command lines only that folder leaves the machine: a line counts only when it runs Python with
# -m http.server (LC_ALL=C: bytes that are no text would end sed). A tailscale that does not answer within 3 seconds
# is ended: only its rows are missing then. lsof ends with 1 when it found nothing: the script always ends with 0,
# so only hc's own failures fail. Without admin rights lsof sees only the programs of the account the core runs as:
# another account's pages are not listed.
DEV_PROGRAM_RE = re.compile(r"[A-Za-z0-9._+-]{1,15}")  # a macOS program name: at most 15 characters (MAXCOMLEN)


def dev_program(setting: str) -> str:
    """The program name whose listeners are dev servers: HCGUI_DEV_PROGRAM, "node" when unset or not a plain name."""
    setting = setting.strip()
    return setting if DEV_PROGRAM_RE.fullmatch(setting) and not setting.startswith("-") else "node"


DEV_CWD, DEV_PAGE, DEV_SERVE = "--cwd", "--page", "--serve"  # the marker lines of DEV_SCRIPT's output
# For the lsof and the ps that print folders: a core started without a locale (no LANG) runs them in the C locale,
# where lsof writes the "é" of a folder as "\xc3\xa9" and ps as "M-CM-)", and the row would show that
DEV_LOCALE = "LC_ALL=en_US.UTF-8"
DEV_SCRIPT = (  # the sh script `hc exec` runs on the home machine: read-only
    'l=$(/usr/sbin/lsof -nP -iTCP -sTCP:LISTEN -a -F pcn 2>/dev/null); printf "%s\\n" "$l"; '
    'p=$(printf "%s\\n" "$l" | /usr/bin/sed -n "s/^p//p" | /usr/bin/paste -sd, -); '
    f'echo {DEV_CWD}; if [ -n "$p" ]; then {DEV_LOCALE} /usr/sbin/lsof -a -p "$p" -d cwd -Fpn 2>/dev/null; fi; '
    f'echo {DEV_PAGE}; if [ -n "$p" ]; then {DEV_LOCALE} /bin/ps -ww -o pid=,command= -p "$p" 2>/dev/null | '
    'LC_ALL=C /usr/bin/sed -nE '
    "'s/^ *([0-9]+) [^ ]*[Pp]ython[0-9.]* (-[A-Za-z]+ )*-m http\\.server( .*)? (-d|--directory)[ =](.*)$/\\1 \\5/p'; "
    'fi; '
    f'echo {DEV_SERVE}; PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"; '
    'if command -v tailscale >/dev/null 2>&1; then tailscale serve status --json 2>/dev/null & t=$!; '
    '(sleep 3; kill $t) >/dev/null 2>&1 & w=$!; wait $t; kill $w; fi 2>/dev/null; exit 0')
DEV_PROGRAM = dev_program(os.environ.get("HCGUI_DEV_PROGRAM") or "")
DEV_SECONDS = 60.0
LOOPBACK_HOSTS = ("127.", "[::1]", "localhost", "[::ffff:127.")
HTTP_SERVER_OPTIONS = re.compile(r"\s+(?:-[bpd]|--(?:bind|protocol|directory|cgi|tls-[a-z-]+))(?:[ =]|$)")
TUNNELS = ("ssh", "limactl")  # programs that bring a page of another machine here: their folder says nothing
HOST_RE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9.-]{0,252})|\[[0-9A-Fa-f:.]{2,45}\]")


@dataclass(frozen=True)
class DevServer:
    """A port of the home machine a browser elsewhere reaches, the folder its program runs in ("" unknown), what
    names it better than that folder ("" nothing does: page_name, TUNNELS), and the port a browser on the home
    machine itself needs (another one when Tailscale passes `port` on to it; 0: the same)."""

    port: int
    folder: str = ""
    pid: int = 0
    name: str = ""
    local_port: int = 0

    @property
    def label(self) -> str:
        """":3917 feature": the port, then its name, else the last folder of where it runs (its project)."""
        name = self.name or last_folder(self.folder)
        return f":{self.port}" + (f" {name}" if name else "")


def last_folder(path: str) -> str:
    return path.rstrip("/").rsplit("/", 1)[-1]


def dev_text(dev: DevServer, room: int) -> str:
    """The label in at most `room` columns. Of "project/folder" the project is cut first, or left out when fewer than
    4 columns are left for it: the folder tells two pages of one project apart."""
    project, slash, folder = dev.name.rpartition("/")
    if not slash or text_width(dev.label) <= room:
        return clip(dev.label, room)
    left = room - text_width(f":{dev.port} /{folder}")
    return clip(f":{dev.port} " + (f"{clip(project, left)}/" if left >= 4 else "") + folder, room)


def page_name(served: str, cwd: str, port: int) -> str:
    """The name of a page served from the folder `served` (the rest of the command line after --directory, so
    http.server's other options and `port` may follow it): its project (cwd_space) and its last folder,
    "site/2026-12-08"; the folder alone when that is the project, or outside one. "" for none."""
    folder = HTTP_SERVER_OPTIONS.split(served.strip(), maxsplit=1)[0].strip()
    folder = folder.removesuffix(f" {port}").strip()
    if not folder:
        return ""
    folder = os.path.normpath(os.path.join(cwd, folder))
    last, project = printable(last_folder(folder)), cwd_space(folder)
    return last if project == last or project.startswith(".") else f"{project}/{last}"


def lsof_records(text: str) -> List[Dict[str, str]]:
    """lsof -F output as one dict per file: a "p" line starts a process (its "c" and the pid carry on), an "f" line
    a file of it, an "n" line names that file."""
    records: List[Dict[str, str]] = []
    process: Dict[str, str] = {}
    for line in text.splitlines():
        if not line:
            continue
        tag, value = line[0], line[1:]
        if tag == "p":
            process = {"p": value}
        elif tag == "c":
            process["c"] = value
        elif tag == "f":
            records.append(dict(process, f=value))
        elif tag == "n" and records and "n" not in records[-1]:
            records[-1]["n"] = value
    return records


def listen_port(name: str) -> Optional[int]:
    """The port of an lsof name ("*:3917", "[::]:3000", "192.168.1.5:8080") when other machines can reach it: None
    for a loopback address (127.0.0.1, [::1]: only the machine itself) or anything that is no port 1-65535."""
    host, sep, port = name.rpartition(":")
    if not sep or not port.isdigit() or host.startswith(LOOPBACK_HOSTS):
        return None
    number = int(port)
    return number if 1 <= number <= 65535 else None


def served_ports(text: str) -> Dict[int, Tuple[str, int]]:
    """{port the Tailscale network reaches: (host, port) of the machine itself it is passed on to} from `tailscale
    serve status --json` ({"TCP": {"8192": {"TCPForward": "127.0.0.1:8192"}}}; started without --bg, the same below
    "Foreground" and a session's id). Only plain forwards to the machine itself (`tailscale serve --tcp`): the https
    ones answer under another address than http://<host>:<port>/. Junk, or no Tailscale: {}."""
    try:
        data = json.loads(text)
    except ValueError:
        return {}
    data = data if isinstance(data, dict) else {}
    sessions = data.get("Foreground")
    ports: Dict[int, Tuple[str, int]] = {}
    for config in [data, *(sessions.values() if isinstance(sessions, dict) else ())]:
        forwards = config.get("TCP") if isinstance(config, dict) else None
        for port, forward in (forwards.items() if isinstance(forwards, dict) else ()):
            target = forward.get("TCPForward") if isinstance(forward, dict) and not forward.get("TerminateTLS") else ""
            host, _, number = target.rpartition(":") if isinstance(target, str) else ("", "", "")
            outer, inner = listen_port(f"*:{port}"), listen_port(f"*:{number}")
            if outer is not None and inner is not None and host.startswith(LOOPBACK_HOSTS):
                ports[outer] = (host, inner)
    return ports


def behind(host: str, port: int, listeners: Sequence[Mapping[str, str]]) -> Optional[Mapping[str, str]]:
    """The listener that answers at `host`:`port` on the machine itself: one at that address, else one at every
    address. A page at [::1] alone does not answer at 127.0.0.1, nor the other way round; "localhost" tries both."""
    v4, v6 = ("127.", "[::ffff:127.", "localhost"), ("[::1]", "localhost")
    near = v4 + v6 if host == "localhost" else v6 if host.startswith("[::1]") else v4
    at = [(r.get("n", "").rpartition(":")[0], r) for r in listeners if r.get("n", "").endswith(f":{port}")]
    return next((r for h, r in at if h.startswith(near)), None) or next(
        (r for h, r in at if h == "*" or h == ("[::]" if near == v6 else "0.0.0.0")), None)


def dev_parts(out: str) -> Dict[str, str]:
    """DEV_SCRIPT's output by the marker line each part comes after ("": the listeners, before the first)."""
    parts: Dict[str, List[str]] = {"": []}
    lines = parts[""]
    for line in out.splitlines():
        if line in (DEV_CWD, DEV_PAGE, DEV_SERVE):
            lines = parts[line] = []
        else:
            lines.append(line)
    return {marker: "\n".join(found) for marker, found in parts.items()}


def parse_dev_servers(out: str, program: Optional[str] = None) -> List[DevServer]:
    """The pages in DEV_SCRIPT's output, one per port (IPv4 and IPv6 of one program are one row), by port: the
    listeners of `program` (DEV_PROGRAM when unset) other machines reach, then every port Tailscale passes on to a
    listener of this machine (served_ports), whatever program that is."""
    program = DEV_PROGRAM if program is None else program
    parts = dev_parts(out)
    folders = {r.get("p", ""): r.get("n", "") for r in lsof_records(parts.get(DEV_CWD, "")) if r.get("f") == "cwd"}
    pages = {pid: served for pid, _, served in (line.partition(" ") for line in parts.get(DEV_PAGE, "").splitlines())}

    def server(port: int, r: Mapping[str, str], local_port: int) -> DevServer:
        pid = r.get("p", "")
        folder, command = folders.get(pid, ""), r.get("c", "")
        name = command if command in TUNNELS else page_name(pages.get(pid, ""), folder, local_port)
        return DevServer(port, folder, int(pid) if pid.isdigit() else 0, name, local_port)

    listeners = lsof_records(parts[""])
    found: Dict[int, DevServer] = {}
    for r in listeners:
        port = listen_port(r.get("n", ""))
        if port is not None and r.get("c") == program and port not in found:
            found[port] = server(port, r, port)
    for port, (host, inner) in served_ports(parts.get(DEV_SERVE, "")).items():
        r = behind(host, inner, listeners)
        if r is not None and port not in found:
            found[port] = server(port, r, inner)
    return [found[p] for p in sorted(found)]


def dev_due(last: Optional[float], now: float) -> bool:
    """At the start, then every DEV_SECONDS (r: at once)."""
    return last is None or now - last >= DEV_SECONDS


def home_host(machines: Sequence[object], home: str) -> str:
    """The host a browser on this Mac reaches the home machine by: the host part of its ssh target ("me@mini"
    -> "mini", a port left out), else its hc name; "localhost" when the home machine is this Mac. "" when that is
    no usable host name."""
    if home == LOCAL:
        return "localhost"
    known = {m.name: m for m in map(as_machine, machines)}
    machine = known.get(home)
    target = machine.target.strip() if machine is not None and not machine.via else ""
    host = target.rpartition("@")[2] if target else home
    host = host.split("]", 1)[0] + "]" if host.startswith("[") else host.split(":", 1)[0]
    return host if HOST_RE.fullmatch(host) else ""


def open_url_args(host: str, port: object) -> List[str]:
    """`open http://<host>:<port>/` as an argument list (never a shell line). Raises ValueError for a port that is
    not 1-65535 or a host that is not a plain name or address."""
    if not isinstance(port, int) or isinstance(port, bool) or not 1 <= port <= 65535:
        raise ValueError("not a port")
    if not HOST_RE.fullmatch(host or ""):
        raise ValueError("no usable host")
    return ["/usr/bin/open", f"http://{host}:{port}/"]


# ---------------------------------------------------------------------------------------------------------------
# The "s" and "m" prompts (pure)
# ---------------------------------------------------------------------------------------------------------------
def valid_space_name(name: str) -> bool:
    """A space name the prompts accept: 1-40 printable characters, no "/", not starting with "~" or "-"."""
    return (0 < len(name) <= 40 and "/" not in name and name[0] not in "~-" and name not in (".", "..")
            and all(32 <= ord(c) < 127 for c in name))


def classify_space_input(text: str) -> Tuple[str, str]:
    """What was typed at the "s" prompt: ("empty", ""), ("folder", path), ("name", name) or ("bad", why).
    Anything with "/" or a leading "~" is a folder and must be absolute or start with "~/": the folder is on the
    home machine, so nothing here may depend on this Mac's shell or home."""
    text = text.strip()
    if not text:
        return ("empty", "")
    if "/" in text or text.startswith("~"):
        if text == "~" or text.startswith("~/") or text.startswith("/"):
            return ("folder", text)
        return ("bad", "start a folder with / or ~/")
    if valid_space_name(text):
        return ("name", text)
    return ("bad", "not a usable space name")


def probe_arg(kind: str, value: str) -> str:
    """The folder to look for on the home machine: absolute, or relative to that machine's home folder."""
    if kind == "name":
        return "dev/" + value
    if value.startswith("~"):
        return value[1:].lstrip("/") or "."
    return value


def join_home(home_dir: str, path: str) -> str:
    """`path` as an absolute folder ("" when it is relative and the home folder is not known)."""
    if not path.startswith("/"):
        if not home_dir.startswith("/"):
            return ""
        path = home_dir + "/" + path
    return os.path.normpath(path)


def plan_new_space(kind: str, value: str, home_dir: str, exists: Optional[bool]) -> Tuple[str, str, str]:
    """(cwd, space label, problem) for the "s" prompt. `exists`: is probe_arg's folder there (None = could not ask).
    A folder: start there, the folder names the space. A name: dev/<name> under the home folder when that exists,
    otherwise the home folder with the label space=<name>."""
    path = join_home(home_dir, probe_arg(kind, value))
    if kind == "folder":
        if not path:
            return ("", "", "home unknown: use a full path")
        if exists is False:
            return ("", "", "no folder " + value)
        return (path, "", "")
    if exists and path:
        return (path, "", "")
    return (home_dir if home_dir.startswith("/") else "", value, "")


PROBE = ('printf "%s\\n" "$HOME"; case "$1" in /*) p=$1;; *) p=$HOME/$1;; esac; '
         'if [ -d "$p" ]; then echo dir; else echo none; fi')


def parse_probe(out: str) -> Tuple[str, bool]:
    """(home folder, folder exists) from the probe's two lines."""
    lines = out.splitlines()
    if len(lines) < 2 or not lines[0].startswith("/") or lines[-1] not in ("dir", "none"):
        raise ValueError("unexpected answer about the folder")
    return (lines[0].rstrip("/") or "/", lines[-1] == "dir")


def home_dir_from_cwds(cwds: Iterable[str]) -> str:
    """Best guess of a machine's home folder from its terminals' folders ("" when none is below one)."""
    counts: Dict[str, int] = {}
    for cwd in cwds:
        parts = [p for p in cwd.split("/") if p]
        if len(parts) >= 2 and parts[0] in HOME_ROOTS:
            home = "/" + "/".join(parts[:2])
            counts[home] = counts.get(home, 0) + 1
    return max(counts, key=lambda h: counts[h]) if counts else ""


# ---------------------------------------------------------------------------------------------------------------
# Display names: names.json (pure, apart from the file helpers further down)
# ---------------------------------------------------------------------------------------------------------------
NAME_MAX = 32
# A subscription's display name (a usage line, the "?" list's marks) is keyed by its usage file's name, which is its
# hc label "account" too: "account:<name>", only for a name usage.sh can save (USAGE_NAME).
ACCOUNT_KEY = "account:"
NAME_KEY = re.compile(r"(?:space|rig|term):.+|" + re.escape(ACCOUNT_KEY) + USAGE_NAME.pattern)


def valid_display_name(text: str) -> bool:
    """1-32 printable characters (no control characters, no line breaks), without spaces at either end."""
    return 0 < len(text) <= NAME_MAX and text == text.strip() and text.isprintable()


def clean_names(data: Mapping[object, object]) -> Dict[str, str]:
    """The usable entries of names.json: keys "space:…", "rig:…", "term:…" or "account:<a usage file's name>",
    values valid display names."""
    return {k: v for k, v in data.items()
            if isinstance(k, str) and NAME_KEY.fullmatch(k) and isinstance(v, str) and valid_display_name(v)}


def usage_key(name: str) -> str:
    """The names.json key of the display name of the subscription whose usage file is `name`."""
    return ACCOUNT_KEY + name


def usage_shown(name: str, names: Mapping[str, str]) -> str:
    """The name a subscription is drawn with (its usage line, its marks in the "?" list, its menu's title): its
    display name in `names` (names.json), else `name`, its usage file's name."""
    return names.get(usage_key(name)) or name


def usage_taken(name: str, others: Iterable[str], names: Mapping[str, str]) -> List[str]:
    """The names a rename of the subscription `name` is refused (plan_rename), for every other subscription of
    `others` (usage files' names; `name` itself and repeats are skipped): what it shows (its display name or its own
    name), and its own name also behind a display name: removing that display name brings the own name back, which
    would then be drawn on two lines (a removal is never refused: plan_rename's "remove" looks at nothing taken)."""
    rest = [other for other in dict.fromkeys(others) if other != name]
    return list(dict.fromkeys([usage_shown(other, names) for other in rest] + rest))


def plan_rename(text: str, own: str, taken: Iterable[str]) -> Tuple[str, str]:
    """What the rename prompt does: ("remove", "") for an empty name or the thing's own name (the display name goes),
    ("set", name), or ("bad", why). A name another group (or terminal) already shows is refused, ignoring case: two
    rows with one name could not be told apart, and a suffix nobody typed would be a surprise."""
    name = text.strip()
    if not name or name == own:
        return ("remove", "")
    if not valid_display_name(name):
        return ("bad", f"a name is 1-{NAME_MAX} printable characters")
    if name.casefold() in {t.casefold() for t in taken}:
        return ("bad", f"{name} is taken")
    return ("set", name)


def renamed(names: Mapping[str, str], key: str, value: str) -> Dict[str, str]:
    """`names` with `key` set to `value`, or removed when `value` is ""."""
    out = dict(names)
    if value:
        out[key] = value
    else:
        out.pop(key, None)
    return out


# ---------------------------------------------------------------------------------------------------------------
# The action menu (pure)
# ---------------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Entry:
    """One line of the action menu: what it does, what it says, and the key that does the same without the menu."""

    action: str
    label: str
    key: str


OPEN = Entry("open", "Open", "↵")
NEW_HERE = Entry("new", "New terminal here", "n")
RENAME = Entry("rename", "Rename", "e")
ROLE = Entry("role", "Role assignment", "")  # Claude Code only: role.sh is a hook of Claude Code


TEAM = Entry("team", "Show team", "t")  # a space, or an agent of one (Sidebar.team_of)


SERVERS_KEY = "v"  # shows or hides the servers section
AGENTS_KEY = "g"  # shows or hides the agents section ("a" is the menu)
DEVS_KEY = "w"  # shows or hides the dev servers (web pages)
USAGE_KEY = "u"  # shows or hides the 5-hour usage lines (free in the sidebar and the tab bar)
# The usage lines are no rows (no cursor, a left click does nothing), but a right click on one opens that
# subscription's menu (usage_item: the item names it by its usage file's name), titled with its shown name:
# "Rename", "Refresh", "Hide usage" (menu_entries).
USAGE_KIND = "usage"
# No direct key: the cursor never sits on a usage line, so `e` cannot name one (and a right-click menu shows none).
USAGE_RENAME = Entry("rename", "Rename", "")
# a usage line's "Refresh": the same as r (all checks now, the usage too; owner, 24 Nov: "I just needed it")
USAGE_REFRESH = Entry("refresh", "Refresh", "r")


def usage_item(name: str) -> Item:
    """The menu item of the usage line of the subscription whose usage file is `name`."""
    return Item(USAGE_KIND, "", name)


def servers_entry(shown: bool) -> Entry:
    """The servers section's switch, named for what it does now (menu_entries: Hide on its own rows, Show in every
    menu)."""
    return Entry("servers", "Hide servers" if shown else "Show servers", SERVERS_KEY)


def agents_entry(shown: bool) -> Entry:
    """The agents section's switch (as servers_entry), named for what it does now."""
    return Entry("agents", "Hide agents" if shown else "Show agents", AGENTS_KEY)


def devs_entry(shown: bool) -> Entry:
    """The dev servers section's switch (as servers_entry), named for what it does now."""
    return Entry("devs", "Hide dev servers" if shown else "Show dev servers", DEVS_KEY)


def usage_switch(shown: bool) -> Entry:
    """The usage lines' switch, named for what it does now."""
    return Entry("usage", "Hide usage" if shown else "Show usage", USAGE_KEY)


def menu_entries(item: Item, group: Optional[Group], first: str = FIRST, servers: bool = False,
                 agents: bool = True, devs: bool = True, usage: bool = True, claude: bool = False,
                 team: bool = False, voice: Optional[bool] = None) -> List[Entry]:
    """The menu of a row: its own entries (menu_actions), then the switch of its own section while that section is
    shown ("Hide servers" on a server row or "+ add server", "Hide agents" on an agent, "Hide dev servers" on a dev
    server), then "Show …" for every section hidden now (`servers`, `agents`, `devs`, `usage`: shown now): a hidden
    section has no row left to right-click. Owner, 26 Nov: "be more specific": no "Hide servers" on an agent.

    A usage line's own menu (usage_item, a right click on one) has only "Rename" (that subscription's display name),
    "Refresh" (the same as r) and "Hide usage". HCGUI_USAGE=0: the caller passes `usage` True (no entry). `claude`:
    the row's terminal runs Claude Code (ROLE). `team`: the row is a space or an agent of one (TEAM). `voice`: is voice
    on (its switch, "Read aloud" and "Voice")? None: no entries, the row is no agent voice works with (VOICE_AGENTS), or
    OpenWhisperer is not on this Mac."""
    if item.kind == USAGE_KIND:
        return [USAGE_RENAME, USAGE_REFRESH, usage_switch(True)]
    section = menu_section(item, group)
    own = [e for name, e, shown in (("servers", servers_entry(True), servers), ("agents", agents_entry(True), agents),
                                    ("devs", devs_entry(True), devs)) if name == section and shown]
    hidden = [e for e, shown in ((servers_entry(False), servers), (agents_entry(False), agents),
                                 (devs_entry(False), devs), (usage_switch(False), usage)) if not shown]
    aloud = [SAY_ENTRY, SPEAKER, voice_entry(voice)] if voice is not None else []
    return menu_actions(item, group, first, claude, team) + aloud + own + hidden


def menu_section(item: Item, group: Optional[Group]) -> str:
    """The sidebar section a row is in, as its switch's action: "servers" (a server row, "+ add server"), "agents"
    (an agent), "devs" (a dev server); "" for a section without a switch (spaces, "+ new space", needs you)."""
    if item.kind == "agent":
        return "agents"
    if item.kind == "dev":
        return "devs"
    if item.kind == "add_rig" or (item.kind == "group" and group is not None and group.kind != "space"):
        return "servers"
    return ""


def menu_actions(item: Item, group: Optional[Group], first: str = FIRST, claude: bool = False,
                 team: bool = False) -> List[Entry]:
    """The entries of a row's menu that act on that row (see menu_entries; the usage lines' menu is built there)."""
    show_team = [TEAM] if team else []
    if item.kind == "needs":
        return [OPEN] + ([ROLE] if claude else []) + show_team
    if item.kind == "dev":
        return [Entry("browse", "Open in browser", "↵")]
    if item.kind == "new_space":
        return [Entry("new_space", "New space", "s")]
    if item.kind == "add_rig":
        return [Entry("add_rig", "Add server", "↵")]
    if item.kind == "agent":
        entries = [OPEN, RENAME] + ([ROLE] if claude else []) + show_team
        if item.group.startswith("space:"):
            entries.append(Entry("move", "Move to space", "m"))
        return entries + [Entry("end", "End terminal", "d")]
    if group is not None and group.kind == "space":
        return [OPEN, NEW_HERE, *show_team, RENAME, Entry("delete", "Delete space", "d")]
    entries = [OPEN, NEW_HERE, RENAME]
    if group is not None and group.machine not in (LOCAL, first) and not group.home:
        entries.append(Entry("forget", "Forget server", "d"))
    return entries


@dataclass(frozen=True)
class MenuBox:
    """Where the menu is drawn: top line, left column, width, with or without a border, and which entries are on
    screen (from `offset`, `shown` of them) when the screen is too short for all."""

    top: int
    left: int
    width: int
    bordered: bool
    offset: int
    shown: int

    @property
    def height(self) -> int:
        return self.shown + (2 if self.bordered else 0)

    def entry_y(self, index: int) -> int:
        return self.top + (1 if self.bordered else 0) + index - self.offset


def menu_width(entries: Sequence[Entry]) -> int:
    """Border, a space, the longest label, two spaces, the key as drawn (ASCII "enter" for ↵), a space, border."""
    labels = max((len(e.label) for e in entries), default=0)
    return 4 + labels + 2 + max((len(glyph(e.key)) for e in entries), default=0)


def menu_box(row_y: int, count: int, selected: int, height: int, width: int, want: int) -> Optional[MenuBox]:
    """The menu next to the row on line `row_y`: below it when it fits, else above it, else as low as the screen
    allows. Two columns in from the left, like a list that drops down from the row, and never in the last column
    (Screen keeps it empty). The border goes when the screen is too short for it; then the entries scroll so the
    selected one is on screen. None when there is no room at all."""
    usable = width - 1
    if height <= 0 or usable <= 0 or count <= 0:
        return None
    box_w = min(want, usable)
    left = max(0, min(2, usable - box_w))
    bordered = height >= count + 2 and box_w >= 6
    shown = count if bordered else min(count, height)
    h = shown + (2 if bordered else 0)
    if row_y + 1 + h <= height:
        top = row_y + 1
    elif row_y - h >= 0:
        top = row_y - h
    else:
        top = max(0, height - h)
    offset = min(max(0, selected - shown + 1), count - shown)
    return MenuBox(top, left, box_w, bordered, offset, shown)


def menu_hit(box: MenuBox, x: int, y: int) -> Tuple[str, int]:
    """A click with the menu open: ("entry", index), ("box", -1) on its border, or ("outside", -1)."""
    if not (box.left <= x < box.left + box.width and box.top <= y < box.top + box.height):
        return ("outside", -1)
    index = y - box.entry_y(box.offset) + box.offset
    if box.offset <= index < box.offset + box.shown:
        return ("entry", index)
    return ("box", -1)


def menu_lines(title: str, entries: Sequence[Entry], box: MenuBox, selected: int) -> List[Tuple[int, str, bool]]:
    """The menu as (line, text, selected) at column box.left. The top border carries the row's name."""
    inner = box.width - 2 if box.bordered else box.width
    lines: List[Tuple[int, str, bool]] = []
    if box.bordered:
        head = clip(f" {title} ", max(0, inner - 1)) if inner >= 4 else ""
        lines.append((box.top, "┌" + "─" + head + "─" * max(0, inner - 1 - text_width(head)) + "┐", False))
    for i in range(box.offset, box.offset + box.shown):
        e = entries[i]
        key = glyph(e.key)
        room = inner - 2 - len(key) - 1
        body = " " + clip(e.label, max(1, room)).ljust(max(1, room)) + " " + key + " " if room >= 1 else \
            " " + clip(e.label, max(1, inner - 1))
        body = fit_columns(body, inner).ljust(inner)
        lines.append((box.entry_y(i), ("│" + body + "│") if box.bordered else body, i == selected))
    if box.bordered:
        lines.append((box.top + box.height - 1, "└" + "─" * inner + "┘", False))
    return lines


# ---------------------------------------------------------------------------------------------------------------
# Add a server (pure)
# ---------------------------------------------------------------------------------------------------------------
# What may be typed at "add server": user@host[:port] or a bare Host of ~/.ssh/config, ASCII letters, digits and
# . _ - only (plus the one @ and the one :), never a leading dash: ssh would read "-oProxyCommand=..." as an option.
RIG_TARGET = re.compile(r"(?:[A-Za-z0-9._][A-Za-z0-9._-]*@)?[A-Za-z0-9._][A-Za-z0-9._-]*(?::[0-9]{1,5})?")
RIG_NAME = re.compile(r"[a-z][a-z0-9_-]{0,31}")
# Run in the new terminal as `sh -c ADD_RIG_SCRIPT add-server <hc> <target> [<name>]`: what was typed arrives as
# arguments, never as part of a shell line. "--" ends hc's options, so a target can never be read as one.
ADD_RIG_SCRIPT = ('hc=$1; target=$2; shift 2; '
           'if [ $# -gt 0 ]; then "$hc" machine add --name "$1" -- "$target"; '
           'else "$hc" machine add -- "$target"; fi; rc=$?; echo; '
           'if [ "$rc" -eq 0 ]; then echo "add server: done."; else echo "add server: hc ended with exit $rc."; fi; '
           'printf "%s" "This terminal can be closed: press enter. "; read -r _')


def valid_rig_target(text: str) -> bool:
    return 0 < len(text) <= 255 and RIG_TARGET.fullmatch(text) is not None


def valid_rig_name(text: str) -> bool:
    return RIG_NAME.fullmatch(text) is not None


def add_rig_args(hc: str, target: str, name: str, home: str) -> List[str]:
    """`hc run` arguments for a new terminal on this Mac (the local core, no --on) that adds the machine. Adding
    asks questions (install hc there? a password, a code), so it runs where the user can answer, never inside
    curses. Raises ValueError for a target or name that is not allowed: nothing is built from them then."""
    if not valid_rig_target(target):
        raise ValueError("not a usable ssh target")
    if name and not valid_rig_name(name):
        raise ValueError("name: a-z 0-9 _ -, 32 at most")
    args = ["run", "--bg", "--json", "--no-parent", "--rm", "--name", "add-server"]
    args += ["--cwd", home] if home.startswith("/") else []
    return args + ["/bin/sh", "-c", ADD_RIG_SCRIPT, "add-server", hc, target] + ([name] if name else [])


# ---------------------------------------------------------------------------------------------------------------
# Delete: end terminals, forget a server (pure)
# ---------------------------------------------------------------------------------------------------------------
END_WAIT = 15  # seconds `hc wait` may take after the kill (it returns at once for a finished terminal)


def end_steps(address: str) -> List[Tuple[str, ...]]:
    """The hc calls that end a terminal for good, in this order (proved on herdr-core 0.1.21, see the README):
    recovery off first (a kept terminal is otherwise given a shell after a signal death), then end its program,
    wait until it has finished, then remove it from the list."""
    return [("keep", address, "--off"), ("kill", address), ("wait", address, "--timeout", str(END_WAIT)),
            ("rm", address)]


def forget_args(machine: str) -> Tuple[str, ...]:
    """Forget a rig: hc stops reaching it; its terminals keep running there."""
    return ("machine", "rm", machine)


def ending(terms: Sequence[Term], everything: Sequence[Term], infos: Mapping[str, Info]) -> List[Term]:
    """What ends: `terms`, then the child terminals that end with them (their parent's end ends them too, unless
    started with --outlive-parent), children of children included, on every machine (`infos` holds the parent of
    each listed terminal: Engine.refresh_once)."""
    out = list(terms)
    seen = {t.address for t in out}
    at = 0
    while at < len(out):
        parent = out[at].address
        at += 1
        for t in everything:
            info = infos.get(t.address)
            if t.address not in seen and info is not None and info.parent == parent and info.dies:
                out.append(t)
                seen.add(t.address)
    return out


def ends_text(terms: Sequence[Term]) -> str:
    """ "ends 3: web (claude-code), api (claude-code), t1f (zsh)": by name and program."""
    return ends_line([(t.shown, t.agent) for t in terms])


def ends_line(pairs: Sequence[Tuple[str, str]]) -> str:
    """ends_text from (shown name, program) pairs."""
    return f"ends {len(pairs)}: " + ", ".join(f"{name} ({agent or '?'})" for name, agent in pairs)


def confirm_matches(typed: str, accepted: Sequence[str]) -> bool:
    """Forget server goes ahead only on exactly one of the accepted names (spaces at the ends do not count)."""
    typed = typed.strip()
    return bool(typed) and typed in accepted


def agent_row(item: Item, items: Sequence[Item]) -> Optional[int]:
    """Where the agent of the row `item` is in `items` once that row itself is not: it changed space, or went from
    "agents" to "needs you" or back (it finished or blocked; it works again or is shown now). None: `item` is no
    agent's row, or that agent has no row any more."""
    if item.kind in ("agent", "needs"):
        for i, other in enumerate(items):
            if other.kind in ("agent", "needs") and other.address == item.address:
                return i
    return None


def neighbour(before: Sequence[Item], index: int, after: Sequence[Item]) -> Optional[Item]:
    """The row the cursor goes to once before[index] has gone: for an agent the next agent of its group that is
    still there, else the one before it, else its group; for a group (or when that found nothing) the next group of
    the same section (spaces, servers) still there, else the one before it, else any group. None: nothing left (then
    the existing fall-back rule decides)."""
    if not 0 <= index < len(before):
        return None
    gone = before[index]
    still = set(after)
    order = list(before[index + 1:]) + list(reversed(before[:index]))
    if gone.kind == "agent":
        found = next((i for i in order if i.kind == "agent" and i.group == gone.group and i in still), None)
        if found:
            return found
        group = Item("group", gone.group, "")
        if group in still:
            return group
        if group in before:  # its group has gone too: that group's neighbour
            return neighbour(before, list(before).index(group), after)
    section = gone.group.split(":", 1)[0]
    groups = [i for i in order if i.kind == "group" and i in still]
    return next((i for i in groups if i.group.split(":", 1)[0] == section), groups[0] if groups else None)


# ---------------------------------------------------------------------------------------------------------------
# Sidebar layout (pure)
# ---------------------------------------------------------------------------------------------------------------
@dataclass
class Row:
    """One line of the sidebar. kind: header, group, plus ("+ new space", "+ add server"), blank, rule, agents,
    agent_group (the heading of a group with two or more agents), agent, more, needs (a "needs you" row), dev (a dev
    server)."""

    kind: str
    text: str = ""
    group: Optional[Group] = None
    term: Optional[Term] = None
    item: int = -1  # index into selectable_items() for group, plus, agent, needs and dev rows
    count: int = 0
    dev: Optional[DevServer] = None
    place: str = ""  # an agent alone in its group (no heading): the group's name, drawn dim after its own (lone_place)


MENU_KEY = "a"  # opens the action menu of the row under the cursor (a right click does the same)
# Shift+F10 (hcgui.tmux.conf), the menu key wherever the keyboard is: as a right click there (owner, 26 Nov: "a
# right-click in the focused tab or pane or... whatever has a right click")
MENU_ANYWHERE = "⇧F10"
# Shift+F10 reaches the sidebar and the tab bar as F12 (hcgui.tmux.conf): their menu key, which a name being typed
# never takes as a letter (python-pro review, 26 Nov: "a" went into it)
MENU_FKEY = curses.KEY_F12
# The list of keys (KEY_HELP), drawn over the sidebar until the next key or click: i, or a click on the sign at the end
# of the last line (owner, 25 Dec: "maybe instead of a ?, we use a (i)?"); ? opens it too, as before
HELP_SIGN = "(i)"
HELP_KEYS = (ord("i"), ord("I"), ord("?"))
# The sidebar's keys, for "?": (key, what it does). Every line fits 29 columns (a 30-column sidebar keeps its last
# column empty). The way back from a zoom has a line of its own: while zoomed nothing of hcGUI can be seen.
KEY_HELP = (("↑↓ j k", "move"), ("enter", "show it"), (MENU_KEY, "menu (right click)"),
            (MENU_ANYWHERE, "menu anywhere"), ("⌥space", "next that needs you"), ("e", "rename"),
            ("d", "delete, forget, end"), ("n", "new terminal here"), ("s", "new space"), ("m", "move to a space"),
            ("t", "show the team"),
            (SERVERS_KEY, "show/hide servers"), (AGENTS_KEY, "show/hide agents"), (DEVS_KEY, "dev servers on/off"),
            (USAGE_KEY, "show/hide usage"), ("", "(or right click it)"),
            ("c", "fold, then hide"), ("o", "open the strip"), ("q", "hide"),
            ("z", "zoom the view"), ("‹ back", "click: zoom ends"), ("[ ] - =", "separator up/down"), ("r", "refresh"),
            ("i ?", "this list"), ("", "more: GUIDE.md"))
HELP_TITLE = "keys · any key closes"
HELP_TEXT_X = 9  # the column a "?" line's text starts at: a space, the 7-column key, a space
# The status dots, last in the "?" list, as dot_attr draws them (STATUS_COLOR; summary_status for a space or server
# row): (a status of that colour, the dot, its colour word, what it means). Cut to the 20 columns of text a
# 30-column sidebar has; README's "Status dots" says the same in full. "" is no status: the hollow dot, dim (grey).
DOT_HELP = (("blocked", "●", "red", "blocked, error"), (AT_LIMIT, "●", "cyan", "at limit"),
            ("working", "●", "yellow", "working"),
            ("done", "●", "green", "done, to read"), ("idle", "●", "blue", "idle, no news"),
            ("", "○", "grey", "no status"))
DOT_TITLE = "status dots"
DOT_NOTE = "spaces, servers: most urgent"


@dataclass(frozen=True)
class HelpLine:
    """One line of the "?" list as draw_help puts it: the text, dim or not, and on a status dot's line the status
    whose colour (dot_attr) its dot and colour word take, at `spans` ((column, columns), cut to the text drawn).
    `status` None: no colour."""

    text: str
    dim: bool = False
    status: Optional[str] = None
    spans: Tuple[Tuple[int, int], ...] = ()
    link: str = ""  # a page a click on this line's words opens (open_page); they are drawn underlined


def help_entries(names: Optional[Mapping[str, str]] = None) -> List[Tuple[str, str]]:
    """The "?" list's key lines: KEY_HELP, then the account marks (mark_legend; none while no mark is set), each
    subscription by its display name in `names` (names.json). Voice's keys are not among them (VOICE_HELP)."""
    return [*KEY_HELP, *mark_legend(names=names)]


def help_rows(width: int, height: int, names: Optional[Mapping[str, str]] = None) -> List[HelpLine]:
    """The "?" list in `width` columns and `height` lines: a title, then one key per line, the key in a column of
    its own, then the status dots (DOT_HELP under DOT_TITLE, then DOT_NOTE), then, with OpenWhisperer on this Mac, voice:
    a feature of its own, so VOICE_GAP empty lines, VOICE_TITLE, VOICE_HELP and a link to OpenWhisperer's page
    (VOICE_LINK). On a short pane that gap shrinks to one
    line first; when the lines still do not all fit, the last one that does says "…" (any key closes the list, so it
    never scrolls), and what is last goes first. `names`: the display names (help_entries)."""
    if width <= 0 or height <= 0:
        return []
    # the key column is 7 wide; an ASCII stand-in that is longer ("cmd+shift+enter") pushes its text along
    # then the account marks after an agent's name (mark_legend): not keys, but this is where they are explained
    rows = [HelpLine(" " + glyph(HELP_TITLE), dim=True)]
    rows += [HelpLine(f" {glyph(k).ljust(7)} {text}") for k, text in help_entries(names)]
    rows.append(HelpLine(" " + DOT_TITLE, dim=True))
    rows += [HelpLine(f" {glyph(dot).ljust(7)} {word}: {meaning}", status=status,
                      spans=((1, 1), (HELP_TEXT_X, len(word)))) for status, dot, word, meaning in DOT_HELP]
    rows.append(HelpLine(" " + DOT_NOTE, dim=True))
    if voice_app():
        gap = max(1, min(VOICE_GAP, height - len(rows) - 2 - len(VOICE_HELP)))
        rows += [HelpLine("")] * gap + [HelpLine(" " + VOICE_TITLE, dim=True)]
        rows += [HelpLine(f" {key.ljust(7)} {text}") for key, text in VOICE_HELP]
        rows.append(HelpLine(" " + VOICE_LINK_TEXT, link=VOICE_LINK))
    out = []
    for row in rows:
        text = clip(row.text, width)
        kept = len(text) - (1 if text != row.text else 0)  # a cut line ends with "…": that stays plain
        out.append(replace(row, text=text, spans=tuple((x, min(n, kept - x)) for x, n in row.spans if x < kept)))
    if len(out) > height:
        out = out[:height - 1] + [HelpLine(" …")]
    return out


def help_lines(width: int, height: int, names: Optional[Mapping[str, str]] = None) -> List[str]:
    """The text of the "?" list's lines (help_rows)."""
    return [row.text for row in help_rows(width, height, names)]


PROMPT_TITLE_MAX = 8  # lines a typed prompt's question may take; the list keeps the rest (a delete: yes_height)


def next_sidebar_state(current: str) -> str:
    """The key c: open -> strip -> hidden. From hidden (the tab bar's c) it is open again."""
    at = SIDEBAR_STATES.index(current) if current in SIDEBAR_STATES else 0
    return SIDEBAR_STATES[(at + 1) % len(SIDEBAR_STATES)]


def sidebar_frame(height: int, message: bool, prompt: bool, strip: bool = False, title_lines: int = 1,
                  keychain: bool = False, message_lines: int = 1, usage: int = 0) -> Tuple[int, int, int, int]:
    """(lines for the list, line of "‹" or -1, line of "›" or -1, lines for the prompt or message just above them).
    "‹" (fold; in the strip: hide) always takes the last line, except on a one-line screen, where that line is the
    cursor's. In the strip "›" (open) takes the line above it from three lines on: the cursor's line wins, then "‹",
    then "›". Then the keychain warning (`keychain`) takes the line above those (keychain_line), and a message
    (notice, hc error; up to `message_lines` lines) or the prompt gets a line above that, the prompt its question too
    (up to `title_lines` lines) when there is room; the list keeps at least two lines then, one for the cursor.
    Last, the `usage` lines (one per subscription; the caller passes 0 for the strip) sit between the prompt or
    message and the keychain warning (usage_rows), all of them or none: only while the list keeps USAGE_LIST_MIN
    lines; a blank line above them and one below them too while the list still keeps that many (the one above
    first)."""
    height = max(0, height)
    arrow = 1 if height >= 2 else 0
    opener = 1 if strip and height >= 3 else 0
    left = height - arrow - opener
    left -= 1 if keychain and left >= 2 else 0
    if prompt and left >= 2:
        extra = 1 + max(0, min(title_lines, left - 3))
    elif message and left >= 2:
        extra = max(1, min(message_lines, left - 2))
    else:
        extra = 0
    shown = usage if usage > 0 and left - extra - usage >= USAGE_LIST_MIN else 0
    # a blank line between the list and the usage lines when there is room (owner, 24 Nov: the agents sat right on
    # the subscriptions); the usage lines take the last of the lines usage_rows gives
    # and one below them, off "‹ fold" (owner, 24 Nov), when there is still room: the one above comes first
    gaps = min(2, max(0, left - extra - shown - USAGE_LIST_MIN)) if shown else 0
    return left - extra - shown - gaps, height - 1 if arrow else -1, height - 2 if opener else -1, extra


def usage_rows(height: int, strip: bool, keychain: bool, body: int, extra: int,
               count: Optional[int] = None) -> List[int]:
    """The lines of the usage lines in sidebar_frame's layout (`body` and `extra` as it gave them): from below the
    list and the prompt or message down to just above the keychain warning (or "›", or "‹"); with `count` (the
    subscriptions) only `count` of them: after the blank line sidebar_frame left above them, before the one it left
    below. Empty when it gave them none."""
    end = keychain_line(height, strip, keychain)
    if end < 0:
        height = max(0, height)
        end = height - (1 if height >= 2 else 0) - (1 if strip and height >= 3 else 0)
    rows = list(range(body + extra, end))
    if count is None:
        return rows
    if count <= 0:
        return []
    above = 1 if len(rows) > count else 0
    return rows[above:above + count]


def keychain_line(height: int, strip: bool, keychain: bool) -> int:
    """The line of the keychain warning in sidebar_frame's layout: just above "‹" (and the strip's "›"), or -1 when
    it is not drawn (unlocked or unknown, or a sidebar too short: the cursor's line wins)."""
    height = max(0, height)
    arrow = 1 if height >= 2 else 0
    opener = 1 if strip and height >= 3 else 0
    left = height - arrow - opener
    return left - 1 if keychain and left >= 2 else -1


def wrap_words(text: str, width: int, whole: bool = False) -> List[str]:
    """`text` in lines of at most `width` screen columns, broken at spaces; a word longer than a line is cut. With
    `whole` it goes on over the next lines instead (a question that one key answers: every name of what ends is
    on screen to its end, also two long names that differ only there)."""
    lines: List[str] = []
    line = ""
    for word in text.split():
        candidate = f"{line} {word}" if line else word
        if text_width(candidate) <= width:
            line = candidate
            continue
        if line:
            lines.append(line)
        while whole and text_width(word) > width:
            part = fit_columns(word, width) or word[:1]  # no room for one character: it gets a line all the same
            lines.append(part)
            word = word[len(part):]
        line = clip(word, width) if text_width(word) > width else word
    if line:
        lines.append(line)
    return lines


def prompt_lines(title: str, ask: str, width: int, room: int, whole: bool = False) -> List[str]:
    """The question of a prompt in `room` lines: the title wrapped, then `ask` (what to type). When it does not all
    fit the end of the title goes (marked "…"), never `ask`: without it nobody would know what to type. `whole`:
    no word of the title is cut (wrap_words)."""
    if room <= 0:
        return []
    head, tail = wrap_words(title, width, whole), wrap_words(ask, width) if ask else []
    if len(head) + len(tail) <= room:
        return head + tail
    tail = tail[-room:]
    keep = room - len(tail)
    if keep <= 0:
        return tail
    return head[:keep - 1] + [clip(head[keep - 1] + " …", width) if keep < len(head) else head[keep - 1]] + tail


def yes_height(title: str, ask: str, width: int) -> int:
    """The lines a one-key question of the sidebar needs to be on screen whole: its title (what ends) and `ask` (its
    keys), wrapped. Unlike a typed question it has no PROMPT_TITLE_MAX: sidebar_frame gives it all of them, up to
    the last two lines of the list. A name longer than a line takes the lines it needs (wrap_words' `whole`)."""
    return len(wrap_words(title, width, True)) + len(wrap_words(ask, width))


def yes_lines(title: str, ask: str, width: int, room: int) -> Tuple[List[str], bool]:
    """A one-key question of the sidebar (d on a space or an agent) in `room` lines of `width` columns: (its title
    wrapped then `ask`, False). When that does not all fit: (prompt_lines' cut title, marked "…", with DELETE_CUT in
    place of `ask`, True). A cut question does not take CLOSE_YES, as the tab bar's Close: nothing ends that was not
    on screen."""
    if yes_height(title, ask, width) <= room:
        return prompt_lines(title, ask, width, room, True), False
    return prompt_lines(title, DELETE_CUT, width, room, True), True


def line_label(arrow: str, word: str, room: int) -> str:
    """One of the sidebar's arrow lines: " ‹ fold", " ‹ hide" or " › open", the word only when it fits."""
    whole = f" {arrow} {word}"
    return whole if room >= len(whole) else f" {arrow}" if room >= 2 else arrow


def fold_label(mode: str, room: int) -> str:
    """The last line names the next step of c: "fold" in the open sidebar, "hide" in the strip."""
    return line_label("‹", "fold" if mode == "open" else "hide", room)


def open_label(room: int) -> str:
    """The strip's line above the last one: back to the open sidebar."""
    return line_label("›", "open", room)


def help_column(label: str, width: int) -> int:
    """The column of the dim HELP_SIGN at the end of the "‹" line (a click on it opens the list of keys), or -1 when
    the line has no room for it beside its label: the last column stays empty, one space keeps them apart."""
    x = width - 1 - len(HELP_SIGN)
    return x if x > len(label) else -1


def sidebar_hit(y: int, arrow_y: int, open_y: int, rows: Mapping[int, Item], x: int = -1,
                help_x: int = -1, rule_y: int = -1, keychain_y: int = -1,
                usage_ys: Sequence[int] = (),
                voice_at: Tuple[int, int] = (-1, -1)) -> Tuple[str, Optional[Item]]:
    """What a click at column x of line y of the sidebar hits: ("help", None) on HELP_SIGN at the end of the "‹" line
    (help_x), ("voice", None) on voice's sign before it (voice_at), ("step", None) anywhere else on the "‹" line (what
    c does), ("open", None) anywhere on the "›" line,
    ("rule", None) anywhere on the separator's line (rule_y: a drag starts there; never a row, never a menu),
    ("keychain", None) anywhere on the keychain warning (keychain_y), ("usage", None) anywhere on a usage line
    (usage_ys: a right click opens its menu, a left click does nothing), ("item", the item drawn on that line) or
    ("", None)."""
    if keychain_y >= 0 and y == keychain_y:
        return ("keychain", None)
    if y in usage_ys:
        return ("usage", None)
    if arrow_y >= 0 and y == arrow_y:
        if 0 <= voice_at[0] <= x < voice_at[1]:
            return ("voice", None)
        return ("help", None) if 0 <= help_x <= x < help_x + len(HELP_SIGN) else ("step", None)
    if open_y >= 0 and y == open_y:
        return ("open", None)
    if rule_y >= 0 and y == rule_y:
        return ("rule", None)
    item = rows.get(y)
    return ("item", item) if item else ("", None)


def pick_agent_rows(entries: Sequence[Row], cap: int, cursor: int) -> List[Row]:
    """The agent lines that fit in `cap` lines. When they do not all fit: a window that always holds the cursor's
    agent, with its group heading on top when there is room (an agent alone in its group has none: its row names
    the group), and a last line "+N more". A heading is never the last line under other rows: it stands right
    above its own agents."""
    if cap <= 0 or not entries:
        return []
    if len(entries) <= cap:
        return list(entries)
    pos = next((i for i, e in enumerate(entries) if e.kind == "agent" and e.item == cursor), -1)
    body = cap - 1 if cap >= 2 else (1 if pos >= 0 else 0)

    def window(start: int) -> List[Row]:
        rows: List[Row] = []
        if body >= 2 and entries[start].kind == "agent":
            rows += [e for e in entries if e.kind == "agent_group" and e.group is entries[start].group][:1]
        return rows + list(entries[start:start + body - len(rows)])

    start = 0
    while pos >= 0 and all(r is not entries[pos] for r in window(start)):
        start += 1
    shown = window(start) if body else []
    # A window cut short can end on the next group's heading, over none of its agents (likely after a lone agent's
    # row): dropped, never the cursor's line (an agent). A heading that is the window's only line stays: with the
    # cursor outside the agents it names the group "+N more" counts, and ] still takes a line.
    while len(shown) >= 2 and shown[-1].kind == "agent_group":
        shown.pop()
    hidden = sum(1 for e in entries if e.kind == "agent") - sum(1 for e in shown if e.kind == "agent")
    if hidden and (cap >= 2 or not shown):
        shown.append(Row("more", f"+{hidden} more", count=hidden))
    return shown


# The separator (the rule between the upper part and the agents) can be moved: dragged with the mouse, or [ ] (also
# - =). Each part keeps at least its heading and one row: above it "spaces" and a row, from it down the line itself,
# "agents" and a row.
RULE_TOP_MIN = 2
RULE_LOW_MIN = 3
SPLIT_MAX = 1000  # lines: a "split" file naming a taller pane is junk
SPLIT_RE = re.compile(r"([0-9]{1,4})/([0-9]{1,4})")
RULE_KEYS = {ord("["): -1, ord("-"): -1, ord("]"): 1, ord("="): 1}  # the separator one line up or down


def rule_limits(height: int) -> Optional[Tuple[int, int]]:
    """The first and the last line the separator may be on in a list of `height` lines, or None when the list is
    too short for both parts (the automatic layout then)."""
    low, high = RULE_TOP_MIN, height - RULE_LOW_MIN
    return (low, high) if low <= high else None


def clamp_rule(y: int, height: int) -> Optional[int]:
    """Line y for the separator, moved into rule_limits (a drag let go above or below the pane lands at the limit);
    None when the list has no room for a moved separator."""
    limits = rule_limits(height)
    return max(limits[0], min(limits[1], y)) if limits else None


def rule_step(current: int, step: int, height: int) -> Optional[int]:
    """The separator's line after [ (step -1) or ] (+1), from `current` (its line as drawn; `height` when none is
    drawn: the upper part took every line). A separator already past a limit in that direction stays: ] never
    moves it up. None when the list has no room for a moved separator."""
    limits = rule_limits(height)
    if limits is None:
        return None
    to = max(limits[0], min(limits[1], current + step))
    return current if (to - current) * step < 0 else to


RULE_DROPPED = {"rule": 0, "agents": 1}  # lines above the agents part's first row that the automatic layout gave up


def rule_line(plan: Sequence[Tuple[int, "Row"]], height: int) -> int:
    """The separator's line in a plan, for [ and ]: where it is drawn, else where it would be above the same agent
    rows (a crowded upper part makes the automatic layout drop the line, then "agents"), else `height` (no agents
    part: the upper part took every line). So [ always gives the agents a row and ] always takes one."""
    lower = [(y, row.kind) for y, row in plan if row.kind in ("rule", "agents", "agent_group", "agent", "more")]
    if not lower:
        return height
    y, kind = min(lower)
    return y - RULE_DROPPED.get(kind, 2)


def parse_split(text: str) -> Optional[Tuple[int, int]]:
    """The file "split": "12/40" = the separator on line 12 of a 40-line pane. None for anything else (no file,
    junk, a line outside the pane): the automatic layout."""
    match = SPLIT_RE.fullmatch(text.strip())
    if not match:
        return None
    row, of = int(match.group(1)), int(match.group(2))
    return (row, of) if 0 < of <= SPLIT_MAX and 0 <= row < of else None


def split_row(split: Optional[Tuple[int, int]], height: int) -> Optional[int]:
    """The line the separator was put on, for a pane of `height` lines now: the same share of the pane, rounded
    (exact at the height it was set at). None without a split. The caller clamps it (clamp_rule)."""
    if split is None or height <= 0:
        return None
    row, of = split
    return (2 * row * height + of) // (2 * of)


def plan_sidebar(spaces: Sequence[Group], rigs: Sequence[Group], height: int, cursor: int = 0,
                 compact: bool = False, servers: bool = True, rule: Optional[int] = None,
                 needs: Sequence[Term] = (), devs: Sequence[DevServer] = (),
                 agents: bool = True) -> List[Tuple[int, Row]]:
    """Rows with their screen line. The top part (spaces, servers, dev servers, "needs you") always wins. The
    bottom block (rule, agents) is anchored to the last line; when the screen is short the rule and the header go
    first, so the agents keep at least a heading, the cursor's agent and "+N more". No key hints: "?" lists the keys. `compact`: the folded
    strip (drawn narrower, same rows). `servers` False: the servers section is hidden (no heading, no server rows,
    no "+ add server", no agents of servers), as selectable_items. `height` is what sidebar_frame leaves for the
    list: the collapse arrow's line is not part of it.

    `rule`: the line the separator was moved to (a drag, [ or ]), clamped by clamp_rule; None (or a list too
    short for it) is the automatic layout above. The upper part then has the lines above it and scrolls to keep
    the cursor's row, the agents the lines from it down (the line, "agents", then the rows, with "+N more" and the
    cursor's agent as above).

    `needs`: the "needs you" rows, a section below the dev servers, last of the top part (none: not drawn). `devs`: the dev servers, a section
    below the servers (none: not drawn). `agents` False: the agents section is hidden: no separator, no "agents", no
    rows; the upper part has every line (a moved separator is kept for when they come back).

    The agents come by group (agent_groups): a group of two or more under its heading ("dev · 2"), an agent alone in
    its group as its row only, with the group's name in Row.place (lone_place); one blank row between two groups
    while every agent line fits."""
    height = max(0, height)
    manual = clamp_rule(rule, height) if rule is not None and agents else None
    top_room = height if manual is None else manual
    rigs = rigs if servers else []
    # while shown, the servers section is always there: "+ add server" lives in it. Rows in selectable_items' order.
    top: List[Row] = [Row("header", "spaces")] + [Row("group", group=g) for g in spaces] + [Row("plus", "new_space")]
    if servers:
        top += [Row("blank"), Row("header", "servers")] + [Row("group", group=g) for g in rigs]
        top += [Row("plus", "add_rig")]
    if devs:
        top += [Row("blank"), Row("header", "dev servers")] + [Row("dev", dev=d) for d in devs]
    if needs:  # last of the top part (owner, 26 Nov: at the top it moved every row below it as it came and went)
        top += [Row("blank"), Row("header", "needs you")] + [Row("needs", term=t) for t in needs]
    index = 0
    for row in top:
        if row.kind in ("group", "plus", "needs", "dev"):
            row.item, index = index, index + 1
    n_groups = index
    scroll = 0
    if len(top) > top_room:  # keep the cursor's group visible
        at = next((i for i, r in enumerate(top) if r.item == cursor), 0) if cursor < n_groups else 0
        scroll = max(0, min(at - top_room + 1, len(top) - top_room))
    placed = [(i - scroll, r) for i, r in enumerate(top) if 0 <= i - scroll < top_room]
    if not agents:
        return placed
    room = height - len(placed)

    entries: List[Row] = []
    gapped: List[Row] = []  # the same with one blank row between two groups
    for g in agent_groups(spaces, rigs):
        listed = listed_agents(g, needs)
        if not listed:
            continue
        rows = [Row("agent_group", group=g, count=len(listed))] if len(listed) > 1 else []  # alone: its row only
        for t in listed:
            rows.append(Row("agent", group=g, term=t, item=index, place=lone_place(g, t) if len(listed) == 1 else ""))
            index += 1
        if gapped:  # one blank row after a group, also an agent alone in its group (owner, 25 and 26 Nov)
            gapped.append(Row("blank"))
        entries += rows
        gapped += rows
    fixed = [Row("rule"), Row("agents", "agents")]

    def spaced(cap: int) -> List[Row]:
        """The agent lines for `cap` lines: with the blank rows while they all fit (owner, 25 Nov: one row of space
        after a group, before the next agent), else without them (pick_agent_rows)."""
        return list(gapped) if 0 < len(gapped) <= cap else pick_agent_rows(entries, cap, cursor)

    if manual is not None:
        block = fixed + spaced(height - manual - len(fixed))
        return placed + [(manual + i, r) for i, r in enumerate(block)]
    want = min(len(entries), 3)
    while fixed and len(fixed) + want > room:
        fixed.pop(0)
    block = fixed + spaced(room - len(fixed))
    y0 = height - len(block)
    return placed + [(y0 + i, r) for i, r in enumerate(block)]


# ---------------------------------------------------------------------------------------------------------------
# Tab bar layout (pure)
# ---------------------------------------------------------------------------------------------------------------
@dataclass
class Seg:
    """A piece of the tab bar at row y, column x. kind: "tab" (index), "sep", "plus" or "cut" (‹ › at a cut edge)."""

    y: int
    x: int
    text: str
    kind: str
    index: int = -1

    @property
    def end(self) -> int:
        return self.x + text_width(self.text)

    @property
    def dot_x(self) -> int:
        return self.x + 1 if self.kind == "tab" else -1


@dataclass
class TabLayout:
    segs: List[Seg]
    rows: int  # rows used
    left_cut: bool = False  # tabs hidden before the first visible row
    right_cut: bool = False  # tabs hidden after the last visible row


def cell_width(c: str) -> int:
    """Screen columns a character takes: 2 for a wide one (CJK, most emoji), 0 for a combining mark, else 1."""
    if unicodedata.combining(c) or unicodedata.category(c) in ("Mn", "Me"):
        return 0
    return 2 if unicodedata.east_asian_width(c) in ("W", "F") else 1


def text_width(text: str) -> int:
    """Screen columns `text` takes (see cell_width)."""
    return len(text) if text.isascii() else sum(cell_width(c) for c in text)


def fit_columns(text: str, room: int) -> str:
    """The longest start of `text` that takes at most `room` screen columns. curses counts characters, not
    columns: a wide name cut by its length alone runs past the pane's edge and wraps onto the next line."""
    if text.isascii():
        return text[:max(0, room)]
    used = 0
    for i, c in enumerate(text):
        used += cell_width(c)
        if used > room:
            return text[:i]
    return text


def clip(text: str, n: int) -> str:
    """`text` in at most n screen columns, the cut marked with "…"."""
    if text_width(text) <= n:
        return text
    return fit_columns(text, n - 1) + "…" if n > 1 else fit_columns(text, max(0, n))


def clip_start(text: str, n: int) -> str:
    """`text` in at most n screen columns (n >= 1), the cut at its start marked with "…"."""
    if text_width(text) <= n:
        return text
    while text and text_width(text) > n - 1:
        text = text[1:]
    return "…" + text


def flow_tabs(labels: Sequence[str], width: int) -> Tuple[List[Seg], int, int]:
    """Tabs " ● name " with "│" between them, wrapped onto as many rows as it takes. Returns the pieces and where
    the next piece would go (row, column). A label too long for a whole row is shortened (an account mark at its
    end stays)."""
    segs: List[Seg] = []
    y = x = 0
    for i, label in enumerate(labels):
        cell = " ● " + clip_marked(label, max(1, width - 4)) + " "
        if x and x + 1 + text_width(cell) > width:
            y, x = y + 1, 0
        if x:
            segs.append(Seg(y, x, "│", "sep"))
            x += 1
        segs.append(Seg(y, x, cell, "tab", i))
        x += text_width(cell)
    return segs, y, x


def tab_label(tab: Mapping[str, object]) -> str:
    """A tab of the snapshot as drawn: its label, then its account mark (only a known mark character)."""
    mark = str(tab.get("mark") or "")
    return str(tab.get("label", "")) + (mark if mark in MARK_CHARS else "")


def layout_tabs(labels: Sequence[str], active: int, width: int, max_rows: int = 1) -> TabLayout:
    """Lay out " ● name │ ● name │ + " in `width` columns and up to `max_rows` rows. Tabs wrap onto further rows.
    Only when even all rows are not enough: the "+" is pinned to the right end of the first row and the rows
    scroll so the active tab is visible, with "‹" / "›" where tabs are cut off."""
    width, max_rows = max(0, width), max(1, max_rows)
    segs, y, x = flow_tabs(labels, width)
    if x and x + 4 > width:
        y, x = y + 1, 0
    if x:
        segs.append(Seg(y, x, "│", "sep"))
        x += 1
    segs.append(Seg(y, x, " + ", "plus"))
    if y < max_rows:
        return TabLayout(segs, y + 1)

    avail = max(1, width - 4)
    segs, y, _ = flow_tabs(labels, avail)
    total = y + 1
    active_row = next((s.y for s in segs if s.kind == "tab" and s.index == active), 0)
    first = min(max(0, active_row - max_rows + 1), max(0, total - max_rows))
    shown = [Seg(s.y - first, s.x, s.text, s.kind, s.index) for s in segs if first <= s.y < first + max_rows]
    shown += [Seg(0, width - 4, "│", "sep"), Seg(0, width - 3, " + ", "plus")]
    left, right = first > 0, first + max_rows < total
    if left:
        shown.append(Seg(0, 0, "‹", "cut"))
    if right:
        shown.append(Seg(min(max_rows, total) - 1, avail - 1, "›", "cut"))
    return TabLayout(shown, min(max_rows, total), left, right)


def with_opener(layout: TabLayout) -> TabLayout:
    """The tab bar of a window without a sidebar: "›" in the first cell of the first row brings the sidebar back,
    and every piece moves one column right (the caller lays the tabs out one column narrower)."""
    segs = [Seg(0, 0, "›", "open")] + [Seg(s.y, s.x + 1, s.text, s.kind, s.index) for s in layout.segs]
    return TabLayout(segs, max(1, layout.rows), layout.left_cut, layout.right_cut)


def hit_test(layout: TabLayout, x: int, y: int = 0) -> Optional[Tuple[str, int]]:
    """What a click at column x of row y hits: ("tab", index), ("plus", -1), ("open", -1) or None."""
    for s in layout.segs:
        if s.kind in ("tab", "plus", "open") and s.y == y and s.x <= x < s.end:
            return (s.kind, s.index)
    return None


TAB_HINTS = ("←→ switch  enter focus  a menu  z zoom", "←→ switch  a menu  z zoom", "←→ switch  z zoom", "z zoom")
TAB_HINTS_ALONE = ("c sidebar  ←→ switch  enter focus  a menu  z zoom", "c sidebar  ←→ switch  a menu  z zoom",
                   "c sidebar  ←→ switch  z zoom", "c sidebar  z zoom", "z zoom")  # without a sidebar


def tab_hint(room: int, alone: bool = False) -> str:
    """The longest tab bar hint that fits in `room` columns as drawn (ASCII stand-ins may be longer). The way back
    from a zoom needs no hint: the line it is clicked on says it. `alone`: no sidebar, so the hint names the key
    that brings it back first."""
    return next((h for h in (TAB_HINTS_ALONE if alone else TAB_HINTS) if len(glyph(h)) <= room), "")


def tab_keys(alone: bool = False) -> str:
    """The tab bar's "?": all of its keys in one notice line (its hint line drops some when the pane is narrow)."""
    keys = ("←→ h l switch · enter ↓ focus · a, ⇧F10 or right click: menu (←→ enter) · f files · "
            + (f"{SAY_KEY} read aloud · " if voice_app() else "") + "⌥space next that needs you · z zoom (a click on "
            "the top line ends it)")
    return "keys: " + ("c o sidebar · " if alone else "") + keys


def tab_bar_rows(height: int) -> Tuple[int, int]:
    """(rows the tabs may use, row of the info row or -1) for a pane of `height` rows (TAB_ROWS in an hcGUI window).
    The info row (info_row) takes the last row when there are two: the line about the shown terminal; after a click
    on the bar also the space's name, hc's id and the key hints; a notice while one shows."""
    if height < 2:
        return (max(0, height), -1)
    return (height - 1, height - 1)


def short_folder(cwd: str) -> str:
    """A folder with the home part written as "~"."""
    parts = [p for p in cwd.split("/") if p]
    if len(parts) >= 2 and parts[0] in HOME_ROOTS:
        return printable("/".join(["~"] + parts[2:]))
    return printable(cwd)


# hc's program words drawn as the product's own name in the line about the shown terminal (tab_info); others as hc
# gives them ("zsh", "node")
PROGRAM_NAMES = {CLAUDE_AGENT: "Claude Code", PI_AGENT: "Pi"}


def tab_info(tab: Mapping[str, object], room: int = 200, with_id: bool = False) -> str:
    """One line about the shown terminal: what runs there, where, and what it does ("Claude Code · ~/dev/api ·
    working", "zsh · ~"). hc's id ("mini/t1", the address `hc attach` takes) only `with_id`, at the end: shown with
    the key hints after a click on the bar (owner, 24 Nov: the id all the time said nothing; on a click it is
    useful). In a narrow pane the folder loses its start, so the program, the status and the id stay readable;
    narrower still, what comes before the id is cut, never the id (the one thing the click adds), unless the id
    alone is wider than `room`. Without the id the caller's clip() cuts the line's end."""
    agent = str(tab.get("agent") or "")
    program, status = PROGRAM_NAMES.get(agent, agent), str(tab.get("status") or "")
    address = str(tab.get("address") or "") if with_id else ""
    folder = short_folder(str(tab.get("cwd") or ""))
    left = room - len(" · ".join(p for p in (program, status, address) if p)) - 3
    if text_width(folder) > left:
        folder = clip_start(folder, left) if left >= 8 else ""
    line = " · ".join(p for p in (program, folder, status, address) if p)
    if address and text_width(line) > room:
        head = " · ".join(p for p in (program, folder, status) if p)
        head_room = room - text_width(address) - 3
        return f"{clip(head, head_room)} · {address}" if head and head_room >= 2 else clip(address, room)
    return line


def folder_span(line: str, tab: Mapping[str, object]) -> Optional[Tuple[int, int]]:
    """Where the folder is in the line about the shown terminal (tab_info, info_row) as drawn: (its first screen
    column, the one after its last), None when it is not in it. A click there opens the files window. tab_info may
    have cut its start ("…")."""
    folder = short_folder(str(tab.get("cwd") or ""))
    for shown in [folder] + ["…" + folder[i:] for i in range(1, len(folder))]:
        at = f" · {line} · ".find(f" · {shown} · ") if shown else -1
        if at >= 0:
            start = text_width(line[:at])
            return (start, start + text_width(shown))
    return None


ROLE_BESIDE_HINTS = 40  # columns " · role: …" gets beside the folder and the key hints; more where there is room


def info_row(space: str, tab: Optional[Mapping[str, object]], room: int, hints: bool,
             alone: bool = False) -> Tuple[str, str]:
    """The row below the tabs in `room` columns: (left text, key hint drawn at the right end or ""). Normally the line
    about the shown terminal only (tab_info, then its role; nothing while none is shown). After a click on the bar
    (`hints`): the space's name first, then that line with hc's id and, for Claude Code, the subscription it runs on
    (the tab's "account", as drawn, and its mark) and the start of its role, and the longest key hint that fits two
    columns after it; when none fits beside the whole line, the folder gives way for one (then the hint goes too).
    Owner, 24 Nov: the name and the hints only on a click, one row below the tabs; 24 Dec: the role only here."""
    role = " · role: " + str(tab.get("role")) if tab is not None and tab.get("role") else ""
    if not hints:  # the folder gives way for the role's start, then the role is cut
        keep = min(text_width(role), ROLE_BESIDE_HINTS)
        return (clip(tab_info(tab, max(1, room - keep)) + role, room) if tab is not None else "", "")
    prefix = space + " · " if space and tab is not None else space
    # the subscription a Claude Code tab runs on, at the end (owner, 24 Nov): its shown name and mark
    account = " ".join(p for p in (str(tab.get("account") or ""), str(tab.get("mark") or "")) if p) \
        if tab is not None and tab.get("account") else ""
    suffix = " · " + account if account else ""
    if role:  # after the id: that is what the click is for
        beside = min(ROLE_BESIDE_HINTS, room - text_width(prefix + str(tab.get("address") or "") + suffix))
        suffix += clip(role, beside) if beside >= 10 else ""
    prefix_room = len(prefix) + text_width(suffix)
    whole = prefix_room + (len(tab_info(tab, room, True)) if tab is not None else 0)
    if tab is not None:  # the line without its folder: program, status, id
        agent = str(tab.get("agent") or "")
        bare = (PROGRAM_NAMES.get(agent, agent), str(tab.get("status") or ""), str(tab.get("address") or ""))
        least = prefix_room + text_width(" · ".join(p for p in bare if p))
    else:
        least = len(prefix)
    hint = tab_hint(room - whole - 2, alone) or tab_hint(room - least - 2, alone)
    left_room = room - (len(glyph(hint)) + 2 if hint else 0)
    left = prefix + (tab_info(tab, left_room - prefix_room, True) + suffix if tab is not None else "")
    return (clip(left, max(1, left_room)), hint)


# ---------------------------------------------------------------------------------------------------------------
# The tab menu (pure): a right click on a tab
# ---------------------------------------------------------------------------------------------------------------
# the one key that closes a tab after its question, and deletes a space or ends an agent after the sidebar's d (is_yes);
# any other key or a click cancels
CLOSE_YES = "y"
TAB_MENU_HINT = "a click picks · a key closes"
TAB_MENU_KEYS_HINT = "←→ pick · enter runs · esc closes"  # a menu opened by a key (TabMenu.selected)
# The popup at the pointer (owner, 26 Nov: "the right-click, on a menu, on the mouse pointer (the standard)"): tmux's
# own menu (display-menu) with the tab menu's entries, alone (first "Popup and the row"; then "when the right click
# menu disappears/cancelled, the option below the tabs should disappear", and tmux reports no cancel). A choice
# appends ASK_PICK "<action> <address>" to the window's ask file; the tab bar runs that entry (check_ask). Only an
# address of MENU_ADDRESS characters goes into that command (else: the row only).
ASK_PICK = "pick "
MENU_ADDRESS = re.compile(r"[A-Za-z0-9._@/-]+")
CLOSE_ROWS = 10  # the most rows the tab bar takes while Close's question shows what ends
CLOSE_AGAIN = 1.0  # seconds a y is not taken after Close or d asked again (what ends had changed: changed_question)
TAB_ASK = {"rename": "enter saves · empty: own name · esc cancels", "move": "enter moves · esc cancels",
           "close": f"{CLOSE_YES} closes · any other key cancels"}
# in place of TAB_ASK["close"] while Close's list is cut: CLOSE_YES does nothing then, every other key cancels
CLOSE_CUT = "the list is cut: widen the window, or end it in the sidebar · any other key cancels"
# the same in the right pane's header (RightHead), on its last rows, in place of the names that do not fit and the key
HEAD_CUT = "the list is cut: widen the pane · any other key cancels"
# The sidebar's d on a space or an agent asks as Close does (owner, 24 Nov: y is enough, no name typed again): the
# list of what ends, then CLOSE_YES (Sidebar.answer_delete). Forget server still asks for the server's typed name: the
# one-key request was for spaces, and forgetting ends nothing.
DELETE_ASK = {"space": f"{CLOSE_YES} deletes · any other key cancels",
              "end": f"{CLOSE_YES} ends · any other key cancels"}
# in place of DELETE_ASK while d's list is cut: CLOSE_YES does nothing then, every other key cancels
DELETE_CUT = "the list is cut: widen the sidebar · any other key cancels"
# Seconds a y is not taken after the sidebar's d asked (yes_waits). The sidebar can keep the keyboard unnoticed (after
# j/k, or a click on a heading), and a word typed there brings its y right after its d: "tidy", "dynamic", or "lady"
# (a opens the menu, d is its Delete space). Each key is handled on its own, so without this that y ended the space
# (review of 24 Nov). Typed keys come a few tenths of a second apart; a y pressed after reading the list comes later.
# The tab bar's Close has the same hold when its menu was opened by a key (a, Shift+F10): the tab bar keeps the keyboard
# after a click on it off the tabs, and "ready" typed there is a, d, y too. Asked from a right click it needs none: a
# key typed after that click goes to the view.
DELETE_HOLD = 0.5
DELETE_NO = "cancelled: nothing ended"  # d's question went unanswered (any other key, a click, a paste)


def tab_menu_entries(kind: str, ordered: bool = False, right: bool = False, aloud: bool = False) -> List[Entry]:
    """The menu of a tab (and of the shown terminal, a right click in the view): New terminal (in the tab bar's space
    or server), "Split right" (`right`: the tab has no right pane yet, RIGHT_PANE), Files (the files window of its
    folder), Rename, Move to space (only in a space), Close, and "Sort by name" while the tabs were dragged into an
    order of their own (`ordered`). Clicks pick; the keys are the sidebar's for the same actions, and run an entry
    only in a menu opened by a key (TabBar.menu_key: after a right click, keys go on to the terminal). The right
    pane's shell has no menu: its header asks Close (RightHead).
    `aloud`: "Read aloud" too (Claude Code or Pi, OpenWhisperer on this Mac)."""
    entries = [Entry("new", "New terminal", "n")] + ([Entry("right", "Split right", "")] if right else [])
    entries += [Entry("files", "Files", "f"), Entry("rename", "Rename", "e")]
    if kind == "space":
        entries.append(Entry("move", "Move to space", "m"))
    entries += [SAY_ENTRY] if aloud else []
    return entries + [Entry("close", "Close", "d")] + ([Entry("sort", "Sort by name", "")] if ordered else [])


def tab_menu_segs(title: str, entries: Sequence[Entry], width: int) -> List[Seg]:
    """The tab menu in one row of `width` columns, from column 0: "api: New terminal · Rename · Close". When it does
    not fit: without the title, then each entry by its first word in lower case ("new", "rename", "move",
    "close"); entries that still do not fit are left out. Pieces: "title", "entry" (its index), "sep"."""
    long = [e.label for e in entries]
    short = [e.label.split()[0].lower() for e in entries]
    segs: List[Seg] = []
    for head, labels in ((clip(title, 16) + ":", long), ("", long), ("", short)):
        segs, x = [], 0
        if head != ":" and head:
            segs.append(Seg(0, 0, head, "title"))
            x = text_width(head) + 1
        for i, label in enumerate(labels):
            if i:
                segs.append(Seg(0, x + 1, "·", "sep"))
                x += 3
            segs.append(Seg(0, x, label, "entry", i))
            x += text_width(label)
        if x <= width:
            return segs
    kept = [s for s in segs if s.end <= width]
    return kept[:-1] if kept and kept[-1].kind == "sep" else kept


def menu_entry_at(segs: Sequence[Seg], x: int) -> Optional[int]:
    """The index of the tab menu entry at column x, None between or after them."""
    return next((s.index for s in segs if s.kind == "entry" and s.x <= x < s.end), None)


def tab_entries(snap: Mapping[str, object], address: str) -> List[Entry]:
    """The menu entries of the tab at `address` as the snapshot has it now (tab_menu_entries)."""
    aloud = (tab_of(snap, address) or {}).get("agent") in VOICE_AGENTS and voice_app()
    return tab_menu_entries(str(snap.get("kind") or ""), bool(snap.get("ordered")), right=not right_of(snap, address),
                            aloud=aloud)


def tmux_text(text: str) -> str:
    """`text` for a place where tmux expands formats (a menu's title): every "#" doubled, nothing unprintable."""
    return printable(text).replace("#", "##")


def menu_popup_args(menu: TabMenu, x: int, top: int) -> Optional[List[str]]:
    """tmux's display-menu for the tab menu `menu`, its top-left corner at column x, line `top` of the window (tmux
    moves it in when it would not fit), in tmux's own menu colours. -O: the right button's release does not close
    it; -M: it takes the mouse, though no mouse binding opened it. None when the address cannot go into the command
    (MENU_ADDRESS)."""
    if not MENU_ADDRESS.fullmatch(menu.address) or not menu.entries:
        return None
    rows = len(menu.entries) + 2  # the borders; -y is the line below the menu
    below = max(0, top) + rows
    # Above the pointer (the line above `top`) when it does not fit below it: tmux would move it up, under the pointer, and
    # letting the button go there closed it or, after a move of one cell, ran the entry under it (review, 26 Dec).
    y = f"#{{?#{{e|>:{below},#{{window_height}}}},{top - 1},{below}}}" if top - 1 >= rows else str(below)
    args = ["display-menu", "-O", "-M", "-x", str(max(0, x)), "-y", y, "-T", " " + tmux_text(menu.label) + " "]
    for e in menu.entries:
        line = f"{ASK_PICK}{e.action} {menu.address}"
        args += [e.label, "", f"run-shell -b 'printf \"{line}\\n\" >> \"$HCGUI_WINDOW/ask\"'"]
    return args


def parse_menu_ask(lines: Sequence[str]) -> Optional[Tuple[str, Optional[Tuple[int, int]]]]:
    """The last menu request among the ask file's lines (hcgui.tmux.conf): "menu key" (Shift+F10 in the view) ->
    ("key", None); "menu <x> <y>" (a right click there, the window's column and line) -> ("mouse", (x, y)); a bare
    "menu" -> ("mouse", None). None when there is none."""
    for line in reversed(lines):
        words = line.split()
        if not words or words[0] != "menu":
            continue
        if words[1:] == ["key"]:
            return ("key", None)
        if len(words) == 3 and words[1].isdigit() and words[2].isdigit():
            return ("mouse", (int(words[1]), int(words[2])))
        return ("mouse", None)
    return None


def parse_pick(lines: Sequence[str]) -> Optional[Tuple[str, str]]:
    """The last popup choice among the ask file's lines: (action, address), None when there is none."""
    for line in reversed(lines):
        if line.startswith(ASK_PICK):
            words = line[len(ASK_PICK):].split()
            if len(words) == 2:
                return (words[0], words[1])
    return None


def pane_box(pane: str) -> Optional[Tuple[int, int, int]]:
    """A pane's left column, top line and height in the window, None when tmux cannot tell."""
    parts = (tmux("display", "-p", "-t", pane, "#{pane_left} #{pane_top} #{pane_height}") or "").split()
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        return None
    return (int(parts[0]), int(parts[1]), int(parts[2]))


def tab_of(snap: Optional[Mapping[str, object]], address: str) -> Optional[Mapping[str, object]]:
    """The tab of `address` in the snapshot, also a right pane's shell ("panes"), None when it is not there (any
    more)."""
    for key in ("tabs", "panes"):
        tabs = snap.get(key) if snap else None
        found = next((t for t in tabs if t.get("address") == address), None) if isinstance(tabs, list) else None
        if found is not None:
            return found
    return None


def right_of(snap: Optional[Mapping[str, object]], address: str) -> str:
    """The shell shown right of `address` (its tab's "right", while that shell is in the snapshot's "panes"), ""
    for none."""
    tabs = snap.get("tabs") if snap else None
    tab = next((t for t in tabs if t.get("address") == address), None) if isinstance(tabs, list) and address else None
    child = str(tab.get("right") or "") if tab is not None else ""
    panes = snap.get("panes") if snap else None
    return child if child and isinstance(panes, list) and any(p.get("address") == child for p in panes) else ""


def right_head_text(snap: Optional[Mapping[str, object]], address: str, home: str = "") -> str:
    """The right pane's header for its shell at `address`: its name, its folder with the home folder as "~" (`home`
    on this Mac; on another machine the usual one of its user: server_homes) and, on another machine, its server:
    "zsh · ~/dev/hcgui · me@box". "" when it is not in the snapshot."""
    tab = tab_of(snap, address) if address else None
    if tab is None:
        return ""
    cwd = str(tab.get("cwd") or "")
    remote = machine_of(address) != LOCAL
    server = str(tab.get("server") or (snap or {}).get("server") or machine_of(address)) if remote else ""
    for base in (server_homes(server) if remote else [home] if home else []):
        base = base.rstrip("/")
        if base and (cwd == base or cwd.startswith(base + "/")):
            cwd = "~" + cwd[len(base):]
            break
    name = tab_label(tab) or address.rsplit("/", 1)[-1]
    return printable(" · ".join(p for p in (name, cwd, server) if p))


def server_homes(server: str) -> List[str]:
    """The home folders a server's user usually has, from its name "user@host" (macOS, Linux; root's own): what the
    header shows as "~" there (hcGUI cannot ask that machine for its home folder). [] without a user."""
    user = server.split("@", 1)[0] if "@" in server else ""
    if not user or "/" in user:
        return []
    return ["/root"] if user == "root" else [f"/Users/{user}", f"/home/{user}"]


def head_line(text: str, width: int) -> Tuple[str, int]:
    """The header's text row in `width` columns: " text", cut to leave room for HEAD_CLOSE, and the column of
    HEAD_CLOSE (two from the right: the last column stays empty), -1 when the pane is too narrow for it."""
    if width < 5:
        return "", -1
    close_x = width - 3
    return " " + clip(text, close_x - 2), close_x


def tab_ends(tab: Mapping[str, object]) -> List[Tuple[str, str, str]]:
    """The child terminals that end with a tab, as the snapshot has them: (address, shown name, program). Entries
    that are not three strings are left out."""
    ends = tab.get("ends")
    out: List[Tuple[str, str, str]] = []
    for e in ends if isinstance(ends, list) else []:
        if isinstance(e, list) and len(e) == 3 and all(isinstance(v, str) for v in e) and e[0]:
            out.append((e[0], e[1], e[2]))
    return out


def snapshot_names(snap: Optional[Mapping[str, object]]) -> Dict[str, str]:
    """address -> shown name of every listed terminal (the snapshot's "names"), for the rename's "taken" check."""
    names = snap.get("names") if snap else None
    return {a: v for a, v in names.items() if isinstance(a, str) and isinstance(v, str)} \
        if isinstance(names, dict) else {}


def close_question(tab: Mapping[str, object]) -> Prompt:
    """Close's question for a tab of the snapshot: what ends (the tab's terminal, then the children that end with
    it), and those addresses as the prompt's data."""
    address = str(tab.get("address") or "")
    label = str(tab.get("label") or address)
    ends = tab_ends(tab)
    question = f"close {tab_label(tab) or address}? " + ends_line([(label, str(tab.get("agent") or ""))] +
                                                                  [(name, agent) for _, name, agent in ends])
    return Prompt("close", question, address=address, data=(address,) + tuple(a for a, _, _ in ends))


def is_yes(key: int) -> bool:
    """CLOSE_YES in either case: the one key that answers a one-key question (the tab's Close, the sidebar's d on a
    space or an agent). Any other key cancels it."""
    return key in (ord(CLOSE_YES), ord(CLOSE_YES.upper()))


def yes_waits(cut: bool, asked_at: float, now: float, hold: float = CLOSE_AGAIN) -> bool:
    """CLOSE_YES is not taken yet: the question is cut (what ends is not all on screen), or it was asked less than
    `hold` ago. After a question was asked again (changed_question): CLOSE_AGAIN, so a y meant for the old list never
    ends the new one. After the sidebar's d first asked, or the d of a tab menu opened by a key: DELETE_HOLD, so a d
    and a y typed in one go end nothing."""
    return cut or now - asked_at < hold


def changed_question(asked: Prompt, again: Prompt) -> Optional[Prompt]:
    """A one-key question built again at CLOSE_YES from what is listed now: None when the same terminals end (the y
    goes ahead), else `again` titled "changed: …", to be asked instead."""
    if set(again.data) == set(asked.data):
        return None
    return replace(again, title="changed: " + again.title, by_mouse=asked.by_mouse)


def tab_after_close(order: Sequence[str], gone: Collection[str], shown: str) -> str:
    """The tab to show once the shown one closed: the next one after it that stays, else the nearest before it,
    else "" (nothing). `shown` still open: it stays."""
    if shown not in gone:
        return shown
    at = order.index(shown) if shown in order else len(order)
    after = [a for a in order[at + 1:] if a not in gone]
    before = [a for a in order[:at] if a not in gone]
    return after[0] if after else (before[-1] if before else "")


# ---------------------------------------------------------------------------------------------------------------
# State folders
# ---------------------------------------------------------------------------------------------------------------
def write_atomic(path: Path, text: str, encoding: Optional[str] = None) -> None:
    """Write via a temp file and os.replace, so readers never see half a file. A write or replace that fails (a
    folder at `path`, a full disk) removes the temp file, then raises: no stray .<name>.<pid>.<tid>.tmp is left."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    try:
        tmp.write_text(text, encoding=encoding)
        os.replace(tmp, path)
    except BaseException:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise


def read_text(path: Path) -> str:
    try:
        return path.read_text().strip()
    except (OSError, ValueError):
        return ""


def read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def mtime(path: Path) -> int:
    try:
        return path.stat().st_mtime_ns
    except OSError:
        return 0


def current_target(win: Path = WINDOW) -> str:
    return read_text(win / "target")


def pick_stamp(win: Path = WINDOW) -> Tuple[int, ...]:
    """What a pane's loop watches between two rounds: the times gen (each pick), tabs.json (the tabs), ask (a right
    click in the view, written by hcgui.tmux.conf), team.pick (the agent picked in the team window) and next
    (Option+Space) last changed. Five stats, no read: cheap enough for every LOOP_WAIT_MS."""
    return tuple(mtime(win / name) for name in ("gen", "tabs.json", "ask", TEAM_PICK, NEXT_FILE))


def round_due(stamp: Tuple[int, ...], seen: Tuple[int, ...], now: float, last_round: float,
              beat: float = ROUND_SECONDS) -> bool:
    """After a getch without a key: draw again now? Yes when a pick or the tabs changed since the last round, or
    `beat` seconds went by (the data, a notice running out, a resize loop)."""
    return stamp != seen or now - last_round >= beat


def read_last(state: Path = STATE) -> Dict[str, str]:
    return {str(k): str(v) for k, v in read_json(state / "last.json").items()}


def write_last(last: Dict[str, str], state: Path = STATE) -> None:
    write_atomic(state / "last.json", json.dumps(last, sort_keys=True) + "\n")


def remember(key: str, address: str, state: Path = STATE) -> Dict[str, str]:
    """Record the terminal last shown for a group. Read, change, write: another window's entries stay."""
    last = read_last(state)
    if last.get(key) != address:
        last[key] = address
        write_last(last, state)
    return last


# Tabs dragged into an order of their own (owner, 25 Nov): order.json in the shared state folder, {group key: [its
# terminals' addresses in that order]}, for every window. A terminal it does not name (new since) goes after them,
# by name; one that ended is skipped. "Sort by name" (the tab menu) removes the group's entry.
ORDER_GROUPS_MAX = 200
ORDER_TERMS_MAX = 200


def read_order(state: Path = STATE) -> Dict[str, List[str]]:
    """order.json: group key -> addresses. Junk (not a list of short strings, too many) is left out."""
    out: Dict[str, List[str]] = {}
    for key, value in list(read_json(state / "order.json").items())[:ORDER_GROUPS_MAX]:
        if isinstance(key, str) and key and len(key) <= 200 and isinstance(value, list) \
                and all(isinstance(a, str) and 0 < len(a) <= 200 for a in value) and len(value) <= ORDER_TERMS_MAX:
            out[key] = list(dict.fromkeys(value))
    return out


def write_order(group: str, addresses: Optional[Sequence[str]], state: Path = STATE) -> None:
    """Keep `addresses` as the order of the group `group` (None: its tabs by name again). Read, change, write: other
    groups' orders, also another window's, stay."""
    order = read_order(state)
    order.pop(group, None)
    if addresses:
        order[group] = list(dict.fromkeys(addresses))[:ORDER_TERMS_MAX]
    write_atomic(state / "order.json", json.dumps(dict(list(order.items())[-ORDER_GROUPS_MAX:])) + "\n")


def moved(addresses: Sequence[str], address: str, to: int) -> List[str]:
    """`addresses` with `address` taken out and put back at index `to` (clamped): a dragged tab's new order."""
    rest = [a for a in addresses if a != address]
    to = max(0, min(to, len(rest)))
    return rest[:to] + [address] + rest[to:]


def read_names(state: Path = STATE) -> Dict[str, str]:
    """The display names (names.json, shared by all windows): {"space:dev": "Main", "rig:guest": "Guest",
    "term:mini/t5": "web"}. Junk entries are left out."""
    return clean_names(read_json(state / "names.json"))


def change_names(changes: Mapping[str, str], state: Path = STATE) -> Dict[str, str]:
    """Set (or, for "", remove) display names. Read, change, write: another window's renames stay. Keys of a kind
    this version does not know (NAME_KEY) are written back as they were, so a window still running an older
    version keeps a later version's names (the "account:" names were lost that way); junk of a known kind goes.
    A file that is there but cannot be understood (no JSON object: one comma too many after an edit by hand) is
    kept as names.json.bad before the new one is written: else a tab closed next would leave every display name
    gone for good. One that cannot be read at all is left as it is: OSError."""
    path = state / "names.json"
    raw: dict = {}
    try:
        text: Optional[str] = path.read_text()
    except FileNotFoundError:
        text = ""
    except ValueError:  # no text
        text = None
    if text is None or text.strip():
        try:
            data = json.loads(text) if text is not None else None
        except ValueError:
            data = None
        if isinstance(data, dict):
            raw = data
        else:
            try:
                os.replace(path, path.with_name(path.name + ".bad"))
            except OSError:
                pass
    names = clean_names(raw)
    for key, value in changes.items():
        names = renamed(names, key, value)
    kept = {k: v for k, v in raw.items() if not NAME_KEY.fullmatch(k)}
    write_atomic(path, json.dumps({**kept, **names}, sort_keys=True, ensure_ascii=False) + "\n")
    return names


def read_panes(win: Path = WINDOW) -> Dict[str, str]:
    """The window's tmux pane ids, written by start.sh (a sidebar brought back writes its own):
    {"side": "%1", "tabs": "%2", "view": "%0"}."""
    panes: Dict[str, str] = {}
    for line in read_text(win / "panes").splitlines():
        key, _, value = line.partition("=")
        if key.strip() and value.strip():
            panes[key.strip()] = value.strip()
    return panes


def parse_sidebar_state(text: Optional[str], collapsed: str = "") -> str:
    """The sidebar's state from the file "sidebar" (None: there is no such file). Without that file the old file
    "collapsed" counts ("1" = strip), so an older install keeps its folded sidebar; junk counts as open."""
    if text is None:
        return "strip" if collapsed == "1" else "open"
    return text if text in SIDEBAR_STATES else "open"


def read_sidebar_state(state: Path = STATE) -> str:
    """"open", "strip" or "hidden": how the next sidebar starts (shared by all windows)."""
    path = state / "sidebar"
    if path.exists():
        return parse_sidebar_state(read_text(path))
    return parse_sidebar_state(None, read_text(state / "collapsed"))


def write_sidebar_state(value: str, state: Path = STATE) -> None:
    write_atomic(state / "sidebar", value + "\n")


def read_servers_shown(state: Path = STATE) -> bool:
    """Is the servers section shown? The shared file "servers" says "shown"; anything else (no file: the default)
    is hidden."""
    return read_text(state / "servers") == "shown"


def write_servers_shown(shown: bool, state: Path = STATE) -> None:
    write_atomic(state / "servers", ("shown" if shown else "hidden") + "\n")


def read_agents_shown(state: Path = STATE) -> bool:
    """Is the agents section shown? The shared file "agents" says "hidden"; anything else (no file: the default) is
    shown."""
    return read_text(state / "agents") != "hidden"


def write_agents_shown(shown: bool, state: Path = STATE) -> None:
    write_atomic(state / "agents", ("shown" if shown else "hidden") + "\n")


def read_devs_shown(state: Path = STATE) -> bool:
    """Is the dev servers section shown (while it has rows)? The shared file "devservers" says "hidden"; anything
    else (no file: the default) is shown."""
    return read_text(state / "devservers") != "hidden"


def write_devs_shown(shown: bool, state: Path = STATE) -> None:
    write_atomic(state / "devservers", ("shown" if shown else "hidden") + "\n")


# The usage lines' switch (u, Hide usage). Not "usage": that is the folder usage.sh saves its numbers in
# (${HCGUI_STATE:-~/.local/state/hcgui}/usage/<name>.json), this very state folder where the sidebar runs on the home
# machine itself. A file there made usage.sh's mkdir fail (nothing saved, ever); a folder there made every hide fail.
USAGE_SWITCH = "usagelines"


def read_usage_shown(state: Path = STATE) -> bool:
    """Are the 5-hour usage lines shown (and checked)? The shared file "usagelines" (USAGE_SWITCH) says "hidden";
    anything else (no file: the default) is shown."""
    return read_text(state / USAGE_SWITCH) != "hidden"


def write_usage_shown(shown: bool, state: Path = STATE) -> None:
    write_atomic(state / USAGE_SWITCH, ("shown" if shown else "hidden") + "\n")


def read_seen(state: Path = STATE) -> Dict[str, int]:
    """seen.json: address -> the turn at which that terminal was last shown while done (needs_you)."""
    return clean_seen(read_json(state / "seen.json"))


def write_seen(seen: Mapping[str, int], state: Path = STATE) -> None:
    write_atomic(state / "seen.json", json.dumps(dict(seen)) + "\n")  # in order: mark_seen keeps the newest


WIDTH_LIMITS = (10, 200)  # as HCGUI_WIDTH


def read_open_width(state: Path = STATE, default: int = WIDTH) -> int:
    """The open sidebar's width: the one its divider was last dragged to (the shared file "width"), else
    HCGUI_WIDTH. Junk or a width out of 10-200 counts as no file."""
    try:
        width = int(read_text(state / "width"))
    except ValueError:
        return default
    return width if WIDTH_LIMITS[0] <= width <= WIDTH_LIMITS[1] else default


def write_open_width(width: int, state: Path = STATE) -> int:
    """Keep a dragged width for the next sidebar (all windows), within 10-200 columns; returns what was kept."""
    width = max(WIDTH_LIMITS[0], min(WIDTH_LIMITS[1], width))
    write_atomic(state / "width", f"{width}\n")
    return width


def read_split(state: Path = STATE) -> Optional[Tuple[int, int]]:
    """Where the separator was moved to (the shared file "split", parse_split); None: the automatic layout."""
    return parse_split(read_text(state / "split"))


def write_split(row: int, height: int, state: Path = STATE) -> None:
    """Keep the separator on line `row` of a `height`-line pane, for every sidebar (all windows, the next start)."""
    write_atomic(state / "split", f"{row}/{height}\n")


def clear_split(state: Path = STATE) -> None:
    """Back to the automatic layout: the file "split" goes (no file is fine)."""
    try:
        (state / "split").unlink()
    except FileNotFoundError:
        pass


def sidebar_alive(win: Path = WINDOW) -> bool:
    """Does this window have a running sidebar? The pid in sidebar.pid, looked at with signal 0 (nothing is sent).
    A sidebar ended by a hangup leaves its file behind: a dead pid counts as no sidebar."""
    try:
        pid = int(read_text(win / "sidebar.pid"))
    except ValueError:
        return False
    if pid <= 0:  # 0 or less would address a process group
        return False
    try:
        os.kill(pid, 0)
    except PermissionError:
        return True  # it exists, as another user's process
    except OSError:
        return False
    return True


def remove_own_pid(win: Path = WINDOW) -> None:
    """Remove sidebar.pid when it holds this program's pid: a newer sidebar's file is never touched."""
    if read_text(win / "sidebar.pid") == str(os.getpid()):
        try:
            (win / "sidebar.pid").unlink()
        except OSError:
            pass


def tab_engine_wanted(alive: bool, missing_for: float, hidden: bool, grace: float = ENGINE_GRACE) -> bool:
    """Should the tab bar run the engine? Only while this window has no live sidebar: at once when the sidebar was
    hidden (it writes "hidden" before it ends), else after `grace` seconds without one, so a normal start (both
    panes start together, the sidebar writes its pid a moment later) never runs two engines."""
    return not alive and (hidden or missing_for >= grace)


def make_snapshot(group: Group, now: float, servers: Optional[Mapping[str, str]] = None, shown: str = "",
                  shown_title: str = NO_TITLE, everything: Sequence[Term] = (),
                  infos: Optional[Mapping[str, Info]] = None, names: Optional[Mapping[str, str]] = None) -> dict:
    """What the tab bar needs about the current group. "name" is the space's own name (the label a new shell gets),
    "title" what is drawn (the display name); a tab's "label" is the terminal's shown name, its "mark" the account
    mark drawn after it (never part of the window title). "server" (the group's,
    and each tab's) is the server's drawn name (`servers`: machine -> server_name; a machine missing there: its hc
    name), known also while the servers are hidden: the tab bar builds the window title from it. "shown" and
    "shown_title": the terminal shown when this was written and its window title (the engine's own).

    A tab's "cwd" is the folder it is active in (active_folder); the group's own "cwd" is where a new shell starts.
    For the tab menu: a tab's "own" is its name without a rename (a rename to it removes the rename), its "ends"
    the child terminals that end with it ([address, shown name, program], from `everything` and `infos`, see
    ending); "names" is the shown name of every listed terminal (`everything`), so a rename can refuse a taken one."""
    servers, infos = servers or {}, infos or {}
    # a right pane's shell (right_children) is no tab: its parent's tab names it ("right"), its own tab is in "panes"
    right = right_children(group.terms, infos)
    in_pane = set(right.values())

    def ends(t: Term) -> List[List[str]]:
        return [[c.address, c.shown, c.agent] for c in ending([t], everything, infos)[1:]]

    names = names or {}

    def label_of(t: Term) -> str:
        info = infos.get(t.address)
        return info.account if t.agent == CLAUDE_AGENT and info else ""

    def login_of(t: Term) -> str:
        """What tells a Claude Code terminal's login apart: its label, else its mark (the shared server's ³)."""
        return label_of(t) or (f"mark:{t.mark}" if t.agent == CLAUDE_AGENT and t.mark else "")

    # one subscription in sight (one label on every listed Claude Code terminal, no unlabelled one with a mark,
    # HCGUI_MARKS naming at most one): no name, it tells nothing apart (owner, 24 Nov: "too much to say 1
    # everywhere")
    several = len({login_of(t) for t in [*everything, *group.terms]} - {""}) > 1 or len(ACCOUNT_MARKS) > 1

    def account_of(t: Term) -> str:
        """The subscription a Claude Code tab runs on, as drawn (its display name, usage_shown); "" for others, and
        for every tab while only one subscription is in sight (`several`)."""
        return usage_shown(label_of(t), names) if several and label_of(t) else ""

    def tab(t: Term) -> dict:
        out = {"address": t.address, "label": t.shown, "status": t.look, "agent": t.agent,
               "cwd": active_folder(t, infos), "start": t.cwd,
               "server": servers.get(t.machine, t.machine), "mark": t.mark, "own": t.label, "ends": ends(t),
               "account": account_of(t)}
        if t.agent == CLAUDE_AGENT and t.address in infos and infos[t.address].role:
            out["role"] = role_name(infos[t.address].role)
        if t.address in right:
            out["right"] = right[t.address]
        return out

    return {"group": group.key, "name": group.name, "title": group.shown, "kind": group.kind, "machine": group.machine,
            "ordered": group.ordered,
            "server": servers.get(group.machine, group.machine), "cwd": group.cwd, "ts": now, "shown": shown,
            "shown_title": shown_title, "asks": asking(shown, everything), "names": {t.address: t.shown for t in everything},
            "tabs": [tab(t) for t in group.terms if t.address not in in_pane],
            "panes": [tab(t) for t in group.terms if t.address in in_pane]}


def right_children(terms: Sequence[Term], infos: Mapping[str, Info]) -> Dict[str, str]:
    """parent address -> the shell of its right pane: a terminal of `terms` labelled pane=right (Info.pane) whose
    parent is a tab of `terms`. Any other is a tab itself: its parent has gone, is in another group, or is in a
    right pane (nothing would show the shell then). Of several with one parent the oldest has the pane, whatever
    their names: a later one never pushes it out."""
    listed = {t.address for t in terms}
    shells = [(info.created, i, t.address, info.parent) for i, t in enumerate(terms)
              if (info := infos.get(t.address)) is not None and info.pane == RIGHT_PANE
              and info.parent in listed and info.parent != t.address]
    out: Dict[str, str] = {}
    for _, _, address, parent in sorted(shells):
        if parent not in out.values() and out.setdefault(parent, address) == address:
            out.pop(address, None)  # in a pane now, so its own shell (listed first when no age is known) is a tab
    return out


def asking(shown: str, terms: Sequence[Term]) -> str:
    """The name of the shown agent while it waits for an answer, else "" (also one of another group than the tabs')."""
    return next((t.shown for t in terms if t.address == shown and t.is_agent and t.status == "blocked"), "")


def write_snapshot(group: Optional[Group], win: Path = WINDOW, now: Optional[float] = None,
                   servers: Optional[Mapping[str, str]] = None, shown: str = "", shown_title: str = NO_TITLE,
                   everything: Sequence[Term] = (), infos: Optional[Mapping[str, Info]] = None,
                   names: Optional[Mapping[str, str]] = None) -> None:
    now = time.time() if now is None else now
    snap = make_snapshot(group, now, servers, shown, shown_title, everything, infos, names) if group else {
        "group": "", "name": "", "title": "", "kind": "", "machine": LOCAL, "server": LOCAL, "cwd": "", "ts": now,
        "shown": shown, "shown_title": shown_title, "asks": asking(shown, everything), "names": {}, "tabs": [], "panes": []}
    write_atomic(win / "tabs.json", json.dumps(snap) + "\n")


def write_title(address: str, title: str, win: Path = WINDOW) -> None:
    """The file "title" of the window, for view.sh (it sets the view's title before each attach): the address on
    the first line, its window title on the second. The title holds no line break (window_title)."""
    write_atomic(win / "title", f"{address}\n{window_title(title, '')}\n", encoding="utf-8")


def read_snapshot(win: Path = WINDOW, now: Optional[float] = None) -> Optional[dict]:
    """The sidebar's snapshot, or None when missing, broken or older than SNAPSHOT_MAX_AGE (sidebar not running)."""
    now = time.time() if now is None else now
    snap = read_json(win / "tabs.json")
    try:
        if not snap or now - float(snap.get("ts", 0)) > SNAPSHOT_MAX_AGE:
            return None
    except (TypeError, ValueError):
        return None
    tabs = snap.get("tabs")
    if not isinstance(tabs, list):
        return None
    snap["tabs"] = [t for t in tabs if isinstance(t, dict) and t.get("address")]
    panes = snap.get("panes")
    snap["panes"] = [t for t in panes if isinstance(t, dict) and t.get("address")] if isinstance(panes, list) else []
    return snap


ATTACH_RE = re.compile(r"(?:^|[\s/])(?:hc|herdr-core) attach\b")


def attach_pid(win: Path = WINDOW) -> int:
    """The pid of this window's running `hc attach`, or 0. Nobody is signalled unless three things hold: the pid
    is in this window's view.pid, the process is a child of this window's view loop (pid in view.loop), and its
    command line is an attach. A stale file or a reused pid therefore never reaches another program."""
    try:
        pid, loop = int(read_text(win / "view.pid")), int(read_text(win / "view.loop"))
        found = proc_info(pid)
        if found is None:  # the kernel could not be asked: ps (2-7 ms more on every pick)
            out = subprocess.run(["/bin/ps", "-p", str(pid), "-o", "ppid=,command="], capture_output=True, text=True,
                                 check=False, timeout=5, stdin=subprocess.DEVNULL).stdout.split(None, 1)
            found = (int(out[0]), out[1]) if len(out) == 2 else (0, "")
        if found[0] == loop and ATTACH_RE.search(found[1]):
            return pid
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return 0


PROC_PIDTBSDINFO, BSDINFO_SIZE, BSDINFO_PPID = 3, 136, 16  # <sys/proc_info.h>: struct proc_bsdinfo, pbi_ppid
CTL_KERN, KERN_PROCARGS2 = 1, 49  # <sys/sysctl.h>


def proc_info(pid: int) -> Optional[Tuple[int, str]]:
    """(parent pid, command line) of a running process, asked from the macOS kernel (proc_pidinfo, sysctl
    KERN_PROCARGS2) in a tenth of a millisecond, where ps took 2-7 ms on one Mac. (0, "") when no such process
    runs (or it has ended and waits to be reaped). None when the kernel cannot be asked this way (not macOS, an
    error): the caller then runs ps."""
    if sys.platform != "darwin" or pid <= 0:
        return None
    try:
        import ctypes  # here: only this function needs it

        libc = ctypes.CDLL(None, use_errno=True)
        libc.proc_pidinfo.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int]
        libc.proc_pidinfo.restype = ctypes.c_int
        info = ctypes.create_string_buffer(BSDINFO_SIZE)
        if libc.proc_pidinfo(pid, PROC_PIDTBSDINFO, 0, info, BSDINFO_SIZE) != BSDINFO_SIZE:
            return (0, "") if ctypes.get_errno() == errno.ESRCH else None  # not running
        ppid = struct.unpack_from("=I", info.raw, BSDINFO_PPID)[0]
        mib = (ctypes.c_int * 3)(CTL_KERN, KERN_PROCARGS2, pid)
        size = ctypes.c_size_t(os.sysconf("SC_ARG_MAX"))
        buf = ctypes.create_string_buffer(size.value)
        if libc.sysctl(mib, 3, buf, ctypes.byref(size), None, ctypes.c_size_t(0)) != 0:
            # gone, or ended and not reaped yet (EINVAL)
            return (0, "") if ctypes.get_errno() in (errno.ESRCH, errno.EINVAL) else None
        raw = buf.raw[:size.value]
        argc = struct.unpack_from("=i", raw, 0)[0]
        # argc, the executable's path, NUL padding, then the arguments (then the environment, not read)
        rest = raw[4:]
        rest = rest[rest.find(b"\0"):].lstrip(b"\0")
        args = rest.split(b"\0")[:argc]
        return ppid, " ".join(a.decode("utf-8", "replace") for a in args)
    except Exception:  # noqa: BLE001 - ps is the fallback
        return None


def end_current_attach(win: Path = WINDOW) -> None:
    """End the view's `hc attach` so its loop attaches to the new target at once. Only the fast path: view.sh
    also ends its own attach when it sees the counter change, so a pick is never lost when this finds nothing."""
    pid = attach_pid(win)
    if pid:
        try:
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass


def show(address: str, win: Path = WINDOW, title: Optional[str] = None) -> None:
    """Make the view show `address` ("": nothing, the view says to pick a terminal): write target, bump gen, end its
    current attach. Nothing happens when the view is already attached to it (no re-attach, no flash). `title`: the
    window title for it, written to "title" before the target, so view.sh finds it when it attaches."""
    if address and address == current_target(win) and attach_pid(win):
        return
    if title is not None:
        write_title(address, title, win)
    write_atomic(win / "target", address + "\n")
    try:
        write_atomic(win / "gen", f"{time.time_ns()}\n")
    finally:
        # also when the counter could not be written (a full disk): the target names the new terminal by now, and a
        # view left attached to the old one would take what is typed for the new one. The view then says that
        # nothing is shown, and a second pick, which finds no attach, writes both again
        end_current_attach(win)
    leave_copy_mode(win)


def leave_copy_mode(win: Path = WINDOW, pane: str = "") -> None:
    """A view scrolled back (tmux's copy mode, the mouse wheel) would keep showing the old terminal's lines over the
    new one, and take the keys: a pick ends it. `pane`: the tmux pane to end it in instead of the window's view
    (the right pane, whose folder names no panes)."""
    view = pane or pane_id("view", win)
    if view:
        tmux("if-shell", "-F", "-t", view, "#{pane_in_mode}", f"send-keys -X -t {view} cancel")


# ---------------------------------------------------------------------------------------------------------------
# hc
# ---------------------------------------------------------------------------------------------------------------
def run_hc(*args: str, timeout: float = 10.0) -> str:
    return subprocess.run([HC, *args], check=True, capture_output=True, text=True, timeout=timeout,
                          stdin=subprocess.DEVNULL).stdout


def describe_error(exc: BaseException) -> str:
    """Short text for a failure. hc --json reports errors as {"error": {"message", "kind", "hint"}} on stderr."""
    if isinstance(exc, subprocess.CalledProcessError):
        text = (exc.stderr or "").strip()
        try:
            error = json.loads(text.splitlines()[0]).get("error") if text else None
            if isinstance(error, dict):
                text = str(error.get("message") or error.get("kind") or text)
        except (ValueError, AttributeError):
            pass
        lines = text.splitlines()
        return lines[0][:60] if lines else f"hc exit {exc.returncode}"
    if isinstance(exc, subprocess.TimeoutExpired):
        return "hc did not answer"
    if isinstance(exc, FileNotFoundError):
        return "hc not found"
    return str(exc)[:60] or type(exc).__name__


Runner = Optional[Callable[..., str]]  # stands in for run_hc in tests


def new_shell(machine: str, cwd: str, win: Path = WINDOW, space: str = "", runner: Runner = None,
              name: str = "") -> str:
    """Start a shell (`hc run --bg --json`) on `machine` in `cwd`, with the label space=<space> when given, so it
    stays in that space whatever its folder is, and the name `name` when given. Returns its full address and pokes
    the sidebar."""
    runner = runner or run_hc
    args = ["run", "--bg", "--json", "--no-parent"]
    args += [] if machine == LOCAL else ["--on", machine]
    args += ["--name", name] if name else []
    args += ["--cwd", cwd] if cwd else []
    args += ["--label", "space=" + space] if space else []
    return started(runner(*args, timeout=30.0), machine, win)


def new_right_shell(parent: str, cwd: str, win: Path = WINDOW, runner: Runner = None) -> str:
    """The shell of a right pane (RIGHT_PANE): a child of the terminal at `parent`, on its machine, in `cwd`, that
    types no notes into it (--no-notify), ends with it and is removed once it ends (--rm). The parent sees it as
    its own (`hc ls`, `hc read`). Returns its full address and pokes the engine."""
    runner = runner or run_hc
    machine = machine_of(parent)
    args = ["run", "--bg", "--json", "--parent", parent.rsplit("/", 1)[-1], "--no-notify", "--rm",
            "--label", "pane=" + RIGHT_PANE]
    args += [] if machine == LOCAL else ["--on", machine]
    args += ["--cwd", cwd] if cwd else []
    return started(runner(*args, timeout=30.0), machine, win)


def started(raw: str, machine: str, win: Path = WINDOW) -> str:
    """The full address from `hc run --bg --json`'s answer (with the machine in front when hc left it out), after
    poking the engine so the new terminal is listed at once. A poke that cannot be written (a full disk) is no
    error of the start: the terminal runs, and its address is what the caller needs."""
    data = json.loads(raw)
    address = str(data.get("address") or "") if isinstance(data, dict) else ""
    if not address:
        raise ValueError("hc returned no address")
    if "/" not in address and machine != LOCAL:
        address = f"{machine}/{address}"
    try:
        poke_engine(win)
    except OSError:  # the engine lists it at its next round by itself
        pass
    return address


def poke_engine(win: Path = WINDOW, full: bool = False) -> None:
    """Wake the window's engine for a listing now (refresh_forever watches the file "poke"). `full`: it also asks
    `hc get` again for every terminal (a label set by hand, a moved terminal): the file "poke.full", which only
    the engine removes, so a plain poke right after cannot hide it."""
    if full:
        write_atomic(win / "poke.full", f"{time.time_ns()}\n")
    write_atomic(win / "poke", f"{time.time_ns()}\n")


def start_add_rig(target: str, name: str, win: Path = WINDOW, runner: Runner = None) -> str:
    """A new terminal on this Mac that runs `hc machine add` (see add_rig_args); returns its address."""
    runner = runner or run_hc
    return started(runner(*add_rig_args(HC, target, name, str(Path.home())), timeout=30.0), LOCAL, win)


def error_kind(exc: BaseException) -> str:
    """The "kind" of an hc error ({"error": {"kind": ...}} on stderr), "" when there is none."""
    if not isinstance(exc, subprocess.CalledProcessError):
        return ""
    try:
        error = json.loads((exc.stderr or "").strip().splitlines()[0]).get("error")
    except (ValueError, AttributeError, IndexError):
        return ""
    return str(error.get("kind") or "") if isinstance(error, dict) else ""


def end_terminal(address: str, runner: Runner = None) -> None:
    """End a terminal for good and remove it (end_steps). A terminal that has finished already cannot be kept
    ("invalid_params"); one that is gone ("not_found": it ended with its parent, or was started with --rm) is done.
    Any other hc error raises."""
    runner = runner or run_hc
    for step in end_steps(address):
        try:
            runner(*step, timeout=END_WAIT + 10.0)
        except subprocess.CalledProcessError as exc:
            kind = error_kind(exc)
            if kind == "not_found":
                return
            if step[0] == "keep" and kind == "invalid_params":
                continue
            raise


def end_all(addresses: Sequence[str]) -> Tuple[List[str], List[str]]:
    """End each of `addresses` (end_terminal); one that fails leaves the others their try. Returns those that ended
    and, for each of the others, "address: why". Once hc gave no answer for a terminal (its limit passed, or its
    machine is not reached), the further ones of that machine are not tried: each would wait as long again (up to
    END_WAIT + 10 s), and the pane that asks takes no key meanwhile. They count as not ended, for the same reason."""
    gone: List[str] = []
    failed: List[str] = []
    silent: Dict[str, str] = {}  # machine -> why it is not asked again
    for address in addresses:
        machine = machine_of(address)
        if machine in silent:
            failed.append(f"{address}: {silent[machine]}")
            continue
        try:
            end_terminal(address)
            gone.append(address)
        except Exception as exc:  # noqa: BLE001 - the others still end
            failed.append(f"{address}: {describe_error(exc)}")
            if isinstance(exc, subprocess.TimeoutExpired) or error_kind(exc) == "machine_unreachable":
                silent[machine] = describe_error(exc)
    return gone, failed


def forget_rig(machine: str, runner: Runner = None) -> None:
    (runner or run_hc)(*forget_args(machine), timeout=30.0)


def fetch_infos(addresses: Sequence[str], runner: Runner = None) -> Dict[str, Optional[Info]]:
    """`hc get` for each address, side by side. None for one that failed or printed junk: it never raises."""
    runner = runner or run_hc

    def one(address: str) -> Optional[Info]:
        try:
            return parse_info(runner("get", address, "--json", timeout=5.0), address)
        except Exception:  # noqa: BLE001 - one bad terminal must not stop the refresh
            return None

    if not addresses:
        return {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(8, len(addresses))) as pool:
        return dict(zip(addresses, pool.map(one, addresses)))


def fetch_limits(since: Mapping[str, float], runner: Runner = None) -> Dict[str, Optional[float]]:
    """limit_end of each address, from its screen (`hc read`), side by side; `since`: address -> when its last turn
    ended. None for one that failed: it never raises."""
    runner = runner or run_hc

    def one(address: str) -> Optional[float]:
        try:
            return limit_end(runner("read", address, timeout=5.0), since[address])
        except Exception:  # noqa: BLE001 - one bad terminal must not stop the refresh
            return None

    if not since:
        return {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(8, len(since))) as pool:
        return dict(zip(since, pool.map(one, since)))


def ask_terminal(term: Term, runner: Runner = None) -> Tuple[Optional[bool], Term]:
    """(does the terminal still run, the terminal with its status and turn as they are now) from `hc get`. None: no
    answer (its machine is too busy, or away)."""
    try:
        data = json.loads((runner or run_hc)("get", term.address, "--json", timeout=5.0))
        if data.get("state") != "live":
            return False, term
        status, turn = data.get("status"), data.get("turn")
        state = status.get("state") if isinstance(status, dict) else None
        return True, replace(term, status=printable(state) if isinstance(state, str) else "",
                             turn=turn if isinstance(turn, int) and not isinstance(turn, bool) and turn >= 0 else 0)
    except subprocess.CalledProcessError as exc:
        return (False if error_kind(exc) in ("not_found", "machine_unknown") else None), term
    except Exception:  # noqa: BLE001 - no answer, or junk
        return None, term


def ask_roles(address: str, machine: str, start: str, runner: Runner = None) -> Tuple[List[str], bool, Optional[str], str]:
    """For "Role assignment" of the terminal at `address`: (the names of the agent files, does Claude Code there run
    role.sh?, its role now or None, why there is no list or ""). The agents are those of its machine and of the folder
    its program runs in (`hc ls` has the one it was started in, `start`; a `cd` before `claude` is usual), so asked
    each time (ROLES_SCRIPT)."""
    runner = runner or run_hc
    role: Optional[str] = None
    try:
        raw = runner("get", address, "--json", timeout=5.0)
        folder, role = parse_folder(raw) or start, parse_info(raw, address).role
        roles, hook = parse_roles(runner(*exec_args(machine, ROLES_SCRIPT), "roles", folder, timeout=ROLES_TIMEOUT))
        return roles, hook, role, ""
    except Exception as exc:  # noqa: BLE001 - one's own words are still there
        return [], True, role, describe_error(exc)


def probe_folder(machine: str, folder: str, runner: Runner = None) -> Tuple[str, bool]:
    """(home folder of `machine`, does `folder` exist there), asked with `hc exec`. The folder is absolute or
    relative to that home folder; nothing is expanded by a shell on this Mac."""
    runner = runner or run_hc
    on = [] if machine == LOCAL else ["--on", machine]
    return parse_probe(runner("exec", *on, "/bin/sh", "-c", PROBE, "hcGUI", folder, timeout=15.0))


def keychain_enabled() -> bool:
    """Is the keychain check on? Not with HCGUI_KEYCHAIN=0 (read at each call): no check, no red line."""
    return os.environ.get("HCGUI_KEYCHAIN", "1") != "0"


def check_keychain(machine: str, runner: Runner = None) -> str:
    """The home machine's login keychain as its core sees it: "unlocked", "locked" or "failed" (parse_keychain; hc
    could not run it: failed). One `hc exec`, read-only."""
    try:
        return parse_keychain((runner or run_hc)(*exec_args(machine, KEYCHAIN_SCRIPT), timeout=EXEC_TIMEOUT + 10.0))
    except Exception:  # noqa: BLE001 - not known: nothing is drawn
        return "failed"


def fetch_usage(machine: str, runner: Runner = None) -> Optional[List[Usage]]:
    """The 5-hour usage saved on `machine` (parse_usage), from one `hc exec`, read-only; None when it could not be
    asked or its answer not read (nothing is drawn then, and the next check waits longer: usage_due). No files
    there (usage.sh not set up): []. parse_usage is inside the try too: an exception it was not meant to raise
    counts as a failed check, never as a check that left Engine.refresh_extras before it was counted (and so ran
    again every second, the old lines still drawn)."""
    try:
        code, out, _, timed_out = exec_result(
            (runner or run_hc)(*exec_args(machine, USAGE_SCRIPT), timeout=EXEC_TIMEOUT + 10.0))
        return parse_usage(out) if code == 0 and not timed_out else None
    except Exception:  # noqa: BLE001 - not known: nothing is drawn
        return None


def fetch_dev_servers(machine: str, runner: Runner = None) -> Optional[List[DevServer]]:
    """The dev servers of `machine` (parse_dev_servers), from one `hc exec`; None when it could not be asked."""
    try:
        code, out, _, timed_out = exec_result(
            (runner or run_hc)(*exec_args(machine, DEV_SCRIPT), timeout=EXEC_TIMEOUT + 10.0))
    except Exception:  # noqa: BLE001 - the last list stays
        return None
    return parse_dev_servers(out) if code == 0 and not timed_out else None


def browser_enabled() -> bool:
    """May a dev server be opened in this Mac's browser? Not with HCGUI_BROWSER=0 (a Mac without a screen, the
    tests)."""
    return os.environ.get("HCGUI_BROWSER", "1") != "0"


def open_page(url: str) -> bool:
    """Open one of hcGUI's own links (a constant of this file, never text from outside) in this Mac's default browser.
    False when that is switched off (browser_enabled) or `open` could not start."""
    if not browser_enabled():
        return False
    try:
        subprocess.Popen(["/usr/bin/open", url], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
    except OSError:
        return False
    return True


def open_url(host: str, port: int) -> bool:
    """Open http://<host>:<port>/ in this Mac's default browser (open_url_args; raises ValueError for a bad host or
    port). False when that is switched off (browser_enabled) or `open` could not start."""
    args = open_url_args(host, port)
    if not browser_enabled():
        return False
    try:
        subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        return False
    return True


# ---------------------------------------------------------------------------------------------------------------
# tmux: the window's three panes run in a tmux server of the window's own (start.sh, hcgui.tmux.conf), so a click
# reaches the pane under the pointer at once. The panes file names them by tmux pane id. Nothing here raises.
# ---------------------------------------------------------------------------------------------------------------
PANE_ID = re.compile(r"%[0-9]+")
TERM_NAME = "xterm-hcgui"  # the terminal type of hcGUI's own panes (hcgui.terminfo)
TAB_ROWS = 2  # the tab bar: the tabs, then one row (the line about the shown terminal, a tab's menu, or after a
# click the space's name, that line with hc's id, and the key hints); 3 until 24 Nov (owner: more room below)
ZOOM_LOOK = 0.25  # seconds between two looks at a zoomed window by a pane that waits to size itself (a round)
MIN_VIEW = 20  # columns the view keeps at least: a sidebar width dragged in a wide window is capped in a narrow one
_TMUX: List[str] = []  # the tmux program, once found


def tmux_enabled() -> bool:
    """Inside the window's tmux ($TMUX, set by tmux in its panes), unless HCGUI_TMUX=0 (the tests)."""
    return bool(os.environ.get("TMUX")) and os.environ.get("HCGUI_TMUX", "1") != "0"


def tmux_program() -> str:
    """tmux from PATH, else Homebrew's (Apple silicon, then Intel)."""
    if not _TMUX:
        found = shutil.which("tmux") or next(
            (p for p in ("/opt/homebrew/bin/tmux", "/usr/local/bin/tmux") if os.access(p, os.X_OK)), "tmux")
        _TMUX.append(found)
    return _TMUX[0]


def tmux(*args: str, input: Optional[str] = None) -> Optional[str]:
    """Run tmux commands in this window's server (several: joined by a ";" argument); their output, None when tmux
    is off, could not run or failed. `input`: what tmux reads on stdin (load-buffer -: no size limit, where an
    argument over 16 KB is refused). Waits at most 3 s."""
    if not tmux_enabled():
        return None
    try:
        feed = {"input": input} if input is not None else {"stdin": subprocess.DEVNULL}
        done = subprocess.run([tmux_program(), *args], capture_output=True, text=True, timeout=3.0, **feed)
    except Exception:  # noqa: BLE001 - the UI must never die because of tmux
        return None
    return done.stdout if done.returncode == 0 else None


def pane_id(pane: str, win: Path = WINDOW) -> str:
    """The tmux id of one of the window's panes ("side", "tabs", "view"), "" when the panes file has none."""
    value = read_panes(win).get(pane, "")
    return value if PANE_ID.fullmatch(value) else ""


def own_pane() -> str:
    """This program's tmux pane ($TMUX_PANE), "" outside tmux."""
    value = os.environ.get("TMUX_PANE", "")
    return value if PANE_ID.fullmatch(value) else ""


def focus_pane(pane: str, win: Path = WINDOW) -> None:
    """Give the keyboard to one of the window's panes ("side", "tabs", "view")."""
    target = pane_id(pane, win)
    if target:
        tmux("select-pane", "-t", target)


def focus_view(win: Path = WINDOW) -> None:
    """The keyboard to the shown terminal: after a pick, and when a menu or a question has gone."""
    focus_pane("view", win)


def zoom_view(win: Path = WINDOW) -> str:
    """The "z" key: the whole window for the shown terminal (tmux's zoom). A line on top, "‹ back", brings the panes
    back on a click (hcgui.tmux.conf). Returns a notice instead when nothing is shown (no target, or the view is
    not attached to it), "" when done."""
    if not current_target(win) or not attach_pid(win):
        return "z: nothing shown"
    target = pane_id("view", win)
    if target:
        tmux("select-pane", "-t", target, ";", "resize-pane", "-Z", "-t", target)
    return ""


# Keys typed in a pane of hcGUI that go on to the view (send_keys_to_view): bytes as they came (send-keys -H: the
# exact bytes, ";" and control keys included), keys curses decoded by their tmux name.
KEY_NAMES = {curses.KEY_ENTER: "Enter", curses.KEY_BACKSPACE: "BSpace", curses.KEY_UP: "Up", curses.KEY_DOWN: "Down",
             curses.KEY_LEFT: "Left", curses.KEY_RIGHT: "Right", curses.KEY_HOME: "Home", curses.KEY_END: "End",
             curses.KEY_DC: "DC", curses.KEY_IC: "IC", curses.KEY_PPAGE: "PPage", curses.KEY_NPAGE: "NPage",
             curses.KEY_BTAB: "BTab"}
# terminfo names of modified keys (kLFT5: ctrl+left) -> tmux's: the key, then the modifier digit
TERMINFO_KEYS = {"LFT": "Left", "RIT": "Right", "UP": "Up", "DN": "Down", "HOM": "Home", "END": "End", "DC": "DC",
                 "IC": "IC", "PRV": "PPage", "NXT": "NPage"}
MODIFIERS = {"2": "S-", "3": "M-", "4": "S-M-", "5": "C-", "6": "C-S-", "7": "C-M-", "8": "C-S-M-"}
NOT_TYPED = "not typed: {} waits for an answer"  # dictated words, and the shown agent asks something
FORWARD_GRACE = 0.3  # seconds after a key closed a right-click menu in which keys still go on to the view


def key_name(key: int) -> str:
    """tmux's name for a key curses decoded (>= 256), "" when it has none."""
    if key in KEY_NAMES:
        return KEY_NAMES[key]
    if curses.KEY_F0 < key <= curses.KEY_F0 + 24:
        n = key - curses.KEY_F0
        return f"F{n}" if n <= 12 else f"S-F{n - 12}"
    try:
        name = curses.keyname(key).decode("ascii", "replace")
    except (curses.error, ValueError, OverflowError):
        return ""
    found = re.fullmatch(r"k(LFT|RIT|UP|DN|HOM|END|DC|IC|PRV|NXT)([2-8])", name)
    return MODIFIERS[found.group(2)] + TERMINFO_KEYS[found.group(1)] if found else ""


def view_key_args(keys: Sequence[int], view: str) -> List[str]:
    """tmux arguments that type `keys` into the view: bytes as they came (send-keys -H, so ";", esc and control
    keys arrive unchanged), enter (10 or 13: curses reads the return key as 10) by name, keys curses decoded by
    their tmux name (key_name); a key without one is left out."""
    args: List[str] = []
    run: List[str] = []

    def flush() -> None:
        if run:
            args.extend(["send-keys", "-t", view, "-H", *run, ";"])
            run.clear()

    for key in keys:
        name = "Enter" if key in (10, 13) else ("" if 0 <= key < 256 else key_name(key))
        if 0 <= key < 256 and not name:
            run.append(f"{key:02x}")
        elif name:
            flush()
            args.extend(["send-keys", "-t", view, name, ";"])
    flush()
    return args


def drain_keys(scr: "curses.window", limit: int = 4096, quiet: int = 0) -> List[int]:
    """The keys typed ahead and not read yet (mouse events are read and dropped). `quiet`: and those that still come,
    until none did for that many ms."""
    keys: List[int] = []
    scr.nodelay(True)
    if quiet:
        scr.timeout(quiet)
    try:
        while len(keys) < limit:
            key = scr.getch()
            if key == -1:
                break
            if key == curses.KEY_MOUSE:
                read_mouse_event()
                continue
            keys.append(key)
    finally:
        scr.nodelay(False)
        scr.timeout(LOOP_WAIT_MS)
    return keys


def drop_typed(scr: "curses.window", quiet: int = 0) -> None:
    """Throw away all that was pressed, typed or pasted here and not read yet: a pane that waited for hc must not act
    on it afterwards. A paste is dropped whole, to its end marker, also one that is still coming in (read_paste).
    drain_keys alone stops at its limit, or where nothing waits for a moment: in the middle of a long paste, whose
    rest is no paste any more (the start marker went) and would be typed into the shown terminal as words, each
    line with its enter. `quiet`: as drain_keys, for a pane that gets no markers."""
    while True:
        keys = drain_keys(scr, 1, quiet)
        if not keys:
            return
        if keys[0] == 27:
            read_paste(scr)  # an esc of its own: the keys read to tell are back in the queue, and go next


WORDS_QUIET = 80  # ms: a dictation program types a long text in parts, a few ms apart
WORDS_MOST = 65536


def note_words(win: Path = WINDOW) -> None:
    """Dictated words go on to the shown terminal now: for Voice.settle, which else takes them for keys of hcGUI's."""
    try:
        write_atomic(win / "voice.words", f"{time.time()}\n")
    except OSError:
        pass


def rest_of_words(scr: "curses.window", keys: Sequence[int]) -> List[int]:
    """`keys`, typed at once (read_words), and all that follows them, enter perhaps. Passed on in parts they could
    arrive in the wrong order: the terminal gets the keyboard with the first part, and the next ones directly."""
    return [*keys, *drain_keys(scr, WORDS_MOST, WORDS_QUIET)]


def typed_on(scr: "curses.window", key: int) -> List[int]:
    """`key` and the keys typed ahead after it; all of a dictation, when they are the start of one."""
    keys = [key, *drain_keys(scr)]
    return rest_of_words(scr, keys) if len(keys) > 3 else keys


def dictated_now(keys: Sequence[int], data: Optional[Path] = None) -> bool:
    """Did OpenWhisperer type exactly these characters just now? It leaves the note of a dictation, named after the
    SHA-256 of its words, before it types the first of them: a short one ("No.", "OK") is told from keys by that. A
    lower count of characters would not do: keys typed ahead by hand ("ne") also arrive at once."""
    try:
        note = (data or VOICE_DATA) / "voice_turns" / hashlib.sha256(bytes(keys).strip()).hexdigest()
        return abs(time.time() - note.stat().st_mtime) < VOICE_TYPED
    except (OSError, ValueError):
        return False


KEYS_BACK = 100  # keys given back to curses at most at once: it holds about 137, and the next one raises


def read_words(scr: "curses.window", key: int, question: bool = False) -> List[int]:
    """`key` and the characters that came with it at once, when they are words a dictation program typed (it types
    many characters in one go; a hand does not), else []: keys read to tell are given back. Words: 4 characters or
    more, 3 of them different, so never a key held down (jjjj); or fewer that OpenWhisperer has just noted as a
    dictation (dictated_now: "No." was n, a new terminal). `question`: one key would answer a question here; any two
    characters at once are no answer then. Of a key held down while the pane was busy (hundreds of one or two
    characters wait then) only the first KEYS_BACK count, and the key that ended them: the other repeats are
    dropped, as curses has no room to take them back."""
    if not 32 <= key < 256 or key == 127:
        return []
    keys = [key]
    scr.nodelay(True)
    try:
        while True:
            more = scr.getch()
            if 32 <= more < 256 and more != 127:
                keys.append(more)
                continue
            if question and len(keys) > 1 or len(keys) > 3 and len(set(keys)) > 2 or dictated_now(keys):
                back, words = [more] if more != -1 else [], keys
            else:
                back, words = keys[1:KEYS_BACK] + ([more] if more != -1 else []), []
            for one in reversed(back):
                try:
                    (getattr(scr, "unget", None) or curses.ungetch)(one)  # the tests' screen keeps its own queue
                except curses.error:  # no room left (keys given back elsewhere took some): the rest is dropped
                    break
            return words
    finally:
        scr.nodelay(False)
        scr.timeout(LOOP_WAIT_MS)


# Keys typed into the view with one tmux call. tmux refuses a command over 16 KB, and what it refuses is lost: a
# character takes 3 bytes of it, but an enter, or another key sent by its name, is a send-keys of its own of up to
# 33 bytes (view_key_args), so a text of short lines is counted as if every key were one. That limit is for tmux's
# arguments; kept for the line tmux now reads instead (tmux_unlisted): tmux 3.8 took a longer one, older ones were
# not tried.
KEYS_AT_ONCE = 400


def tmux_unlisted(args: Sequence[str]) -> Optional[str]:
    """Run tmux commands as tmux() does, read by tmux on its stdin (source-file -: one line, the words as they would
    be its arguments) instead of given as its arguments. A program's arguments stand in the process list while it
    runs, where every account of this Mac can read them: typed keys, a password among them, must not. Only for words
    that need no quoting (view_key_args, a pane id)."""
    return tmux("source-file", "-", input=" ".join(args) + "\n")


def send_keys_to_view(keys: Sequence[int], win: Path = WINDOW, pane: str = "") -> None:
    """Type `keys` into the view (or `pane`: the right pane, from its header, RightHead) and give it the
    keyboard: keys typed in a pane of hcGUI that were meant for the terminal (after a right click) are not lost. A
    lone esc (no bytes after it) only closed the menu. The keys are no arguments of tmux (tmux_unlisted)."""
    view = pane or pane_id("view", win)
    if not PANE_ID.fullmatch(view):
        return
    keys = [] if list(keys) == [27] else list(keys)
    while len(keys) > KEYS_AT_ONCE:
        tmux_unlisted(view_key_args(keys[:KEYS_AT_ONCE], view)[:-1])  # without the last ";"
        keys = keys[KEYS_AT_ONCE:]
    tmux_unlisted([*view_key_args(keys, view), "select-pane", "-t", view])


PASTE_START = [ord(c) for c in "[200~"]  # after the esc that bracketed paste starts with
PASTE_END = b"\x1b[201~"


# Option+Space where option does not count as alt: macOS types a non-breaking space. The same character comes from a
# plain space typed with option still held after a sign that needs option ("|", "[", "{" and others on many keyboard
# layouts), and must stay a space then: what is typed on would go to another terminal, enter included. So
# hcgui.tmux.conf passes it on to the pane that has the keyboard, where what was typed before it is known: as it is to
# the sidebar and the tab bar (option_space), to a view as OPTION_SPACE (ViewRelay): a paste a program did not ask to
# have marked may hold the character itself.
NBSP = "\u00a0".encode()
OPTION_SPACE = b"\x1b[9160~"  # no key sends it
SLIP = 0.5  # s after such a sign
OPTION_SIGNS = "{}[]|\\~`@#$^&*<>;'"  # need option on one of macOS's layouts for a Latin, Greek or Cyrillic keyboard
KEY_SEQUENCE = re.compile(rb"\x1b(?:\[[0-?]*[ -/]*[@-~]|O.|(?=\x1b|$)|[^\[O])", re.S)


class Typed:
    """The last character typed into a pane, and when: was a non-breaking space Option+Space, or a slip?"""

    def __init__(self) -> None:
        self.tail = b""  # its bytes, with some before them
        self.at = 0.0

    def add(self, data: bytes, now: float) -> None:
        """Typed bytes, one or more. A key that is no character (an arrow, a paste's end marker) counts as an esc."""
        if data:
            self.tail = (self.tail + KEY_SEQUENCE.sub(b"\x1b", data[-64:]))[-4:]
            self.at = now

    def slip(self, now: float) -> bool:
        """Is a non-breaking space typed `now` a plain space, option still held after a sign that needed it? Outside
        ASCII any sign may (– … € «), a letter not (most have a key of their own)."""
        char = self.tail.decode("utf-8", "ignore")[-1:]
        return now - self.at < SLIP and bool(char) and (
            char in OPTION_SIGNS if char.isascii() else not char.isalnum() and char != NBSP.decode())


def option_space(scr: "curses.window", key: int, typed: Typed, win: Path = WINDOW) -> Optional[int]:
    """`key`, read in the sidebar or the tab bar, as they go on with it. A non-breaking space (two bytes) is
    Option+Space: the next agent that needs you is asked for (NEXT_FILE), and None comes back; or a slip
    (Typed.slip): a plain space."""
    now = time.monotonic()
    if key == NBSP[0]:
        scr.nodelay(True)
        try:
            second = scr.getch()
        finally:
            scr.nodelay(False)
            scr.timeout(LOOP_WAIT_MS)
        if second == NBSP[1]:
            slip = typed.slip(now)
            typed.add(b" ", now)
            if slip:
                return ord(" ")
            ask_next(win)
            return None
        if second != -1:
            (getattr(scr, "unget", None) or curses.ungetch)(second)  # the tests' screen keeps its own queue
    typed.add(bytes([key]) if 0 <= key < 256 else b"\x1b", now)
    return key


def read_paste(scr: "curses.window", wait: float = 1.0, limit: int = 64 * 1024 * 1024) -> Optional[str]:
    """After an esc: the text of a bracketed paste (mode 2004, which the sidebar and the tab bar ask for), or None
    when the esc was a key of its own (the keys read to tell are given back). A dropped file arrives as such a
    paste of its path. Read until the end marker; given up only after `wait` seconds without a byte (a long paste
    may come in slowly), or at `limit` bytes."""
    got: List[int] = []
    scr.nodelay(True)
    try:
        for want in PASTE_START:
            key = scr.getch()
            if key != want:
                unget = getattr(scr, "unget", None) or curses.ungetch  # the tests' screen keeps its own queue
                for back in reversed(got + ([key] if key != -1 else [])):
                    unget(back)
                return None
            got.append(key)
        body = bytearray()  # a byte each: a list of ints took ~8x the paste's size
        deadline = time.monotonic() + wait
        while time.monotonic() < deadline and len(body) < limit:
            key = scr.getch()
            if key == -1:
                time.sleep(0.005)
                continue
            deadline = time.monotonic() + wait
            if 0 <= key < 256:
                body.append(key)
            if body[-len(PASTE_END):] == PASTE_END:
                del body[-len(PASTE_END):]
                break
        return body.decode("utf-8", "replace")
    finally:
        scr.nodelay(False)
        scr.timeout(LOOP_WAIT_MS)


def paste_to_view(text: str, win: Path = WINDOW) -> bool:
    """A paste (a dropped file) that reached a pane of hcGUI: into the view, as a paste (bracketed when the
    program there asks for it), and the view gets the keyboard either way. Before tmux each pane got its own drops;
    now a drop goes to the pane with the keyboard. The text goes on tmux's stdin (load-buffer -): an argument over
    16 KB would be refused. False when it could not be passed on (the caller says so)."""
    view = pane_id("view", win)
    if not view:
        return False
    loaded = bool(text) and tmux("load-buffer", "-b", "hcgui-paste", "-", input=text) is not None
    if loaded:
        loaded = tmux("paste-buffer", "-p", "-d", "-b", "hcgui-paste", "-t", view) is not None
    tmux("select-pane", "-t", view)
    return loaded or not text


def role_text(text: str, had: int = 0) -> str:
    """A role in one's own words: one line, in any language, at most ROLE_MAX characters; a longer one set by hand
    (`had`: its length) is not cut."""
    return printable(text.replace("\r", " ").replace("\n", " "))[:max(ROLE_MAX, had)]


def prompt_text(text: str) -> str:
    """A paste typed into a question: one line, printable ASCII only (as the keys a question takes)."""
    return "".join(c for c in text.replace("\r", " ").replace("\n", " ") if 32 <= ord(c) < 127)


BRACKETED_PASTE_ON, BRACKETED_PASTE_OFF = b"\x1b[?2004h", b"\x1b[?2004l"


def bracketed_paste(on: bool, fd: int = 1) -> None:
    """Ask the terminal (tmux) to mark pastes in this pane (mode 2004), or stop: a paste is then told from typing."""
    try:
        os.write(fd, BRACKETED_PASTE_ON if on else BRACKETED_PASTE_OFF)
    except OSError:
        pass


@dataclass(frozen=True)
class WindowLook:
    """What a pane needs to know before it sizes itself: is the view zoomed (a resize would end the zoom), the
    window's size and the pane's own size, as tmux has them now. curses learns a new size later (tmux holds a
    pane's next size signal up to 250 ms), so a pane decides on these, never on getmaxyx. tmux gives a width change
    of the window to the sidebar first (it is the window's first column): the sidebar's own width changing while the
    window kept its width is a dragged divider."""

    zoomed: bool
    width: int
    height: int
    pane_width: int
    pane_height: int


LOOK_FORMAT = "#{window_zoomed_flag} #{window_width} #{window_height} #{pane_width} #{pane_height}"


def parse_window_look(out: Optional[str]) -> Optional[WindowLook]:
    """tmux's answer to LOOK_FORMAT (the last line: size_pane asks after a resize); None for anything else."""
    lines = (out or "").strip().splitlines()
    parts = lines[-1].split() if lines else []
    if len(parts) != 5 or parts[0] not in ("0", "1") or not all(p.isdigit() for p in parts[1:]):
        return None
    return WindowLook(parts[0] == "1", *(int(p) for p in parts[1:]))


def window_look(pane: str) -> Optional[WindowLook]:
    return parse_window_look(tmux("display", "-p", "-t", pane, LOOK_FORMAT))


def pane_active(pane: str) -> Optional[bool]:
    """Has `pane` the keyboard? None when tmux cannot tell."""
    out = (tmux("display", "-p", "-t", pane, "#{pane_active}") or "").strip()
    return {"1": True, "0": False}.get(out)


def size_pane(pane: str, cols: int = 0, rows: int = 0) -> Optional[WindowLook]:
    """Make a pane exactly `cols` columns wide or `rows` rows high (tmux leaves every other pane at least one cell);
    returns the window and the pane as they are right after, in the same tmux call (a window change in between
    cannot be missed), None when unknown."""
    flag, value = ("-x", cols) if cols else ("-y", rows)
    return parse_window_look(tmux("resize-pane", "-t", pane, flag, str(value), ";", "display", "-p", "-t", pane,
                                  LOOK_FORMAT))


def hcgui_env(environ: Mapping[str, str]) -> List[Tuple[str, str]]:
    """This program's HCGUI_* settings, sorted, for a sidebar brought back (HCGUI_WINDOW is passed apart); then its
    TERM and TERMINFO when the terminal type is hcGUI's own (TERM_NAME)."""
    pairs = sorted((k, v) for k, v in environ.items() if ENV_NAME.fullmatch(k) and k != "HCGUI_WINDOW")
    if environ.get("TERM") == TERM_NAME:
        pairs += [(k, environ[k]) for k in ("TERM", "TERMINFO") if environ.get(k)]
    return pairs


def pane_command(mode: str, win: Path, base: Path, env: Sequence[Tuple[str, str]]) -> str:
    """The command of a new pane (tmux runs it with sh -c): `exec` replaces the shell, so the pane closes when the
    program ends. HCGUI_WINDOW first, then the other settings, then this pane's terminal type when it is hcGUI's
    own (TERM xterm-hcgui with its TERMINFO folder, see start.sh): the new pane gets the same mouse codes."""
    pairs = [("HCGUI_WINDOW", str(win))] + [(k, v) for k, v in env if k != "HCGUI_WINDOW" and ENV_NAME.fullmatch(k)]
    pairs += [(k, v) for k, v in env if k in ("TERM", "TERMINFO") and env_get(env, "TERM") == TERM_NAME]
    assigns = " ".join(f"{k}={shlex.quote(v)}" for k, v in pairs)
    return f"exec env {assigns} python3 {shlex.quote(str(base / 'hcgui.py'))} {mode}"


def env_get(env: Sequence[Tuple[str, str]], name: str) -> str:
    return next((v for k, v in env if k == name), "")


def split_sidebar(win: Path, base: Path, env: Sequence[Tuple[str, str]], width: int) -> str:
    """Bring the sidebar back: a new pane on the left of the view and the tab bar, at the window's full height
    (split-window -f), `width` columns wide, running `hcgui.py sidebar`. Its id goes into the panes file. Returns
    the id, "" when nothing was made (no pane to split from, tmux off or failed)."""
    target = pane_id("view", win) or own_pane()  # with -f the target only names the window
    if not target:
        return ""
    out = tmux("split-window", "-f", "-hb", "-d", "-l", str(max(1, width)), "-t", target, "-P", "-F", "#{pane_id}",
               pane_command("sidebar", win, base, [*env, (BACK_ENV, "1")]))
    new = (out or "").strip()
    if not PANE_ID.fullmatch(new):
        return ""
    panes = dict(read_panes(win), side=new)
    write_atomic(win / "panes", "".join(f"{k}={v}\n" for k, v in panes.items()))
    return new


def right_panes(win: Path = WINDOW) -> Tuple[str, str]:
    """The tmux ids of the right pane (@hcgui_role RIGHT_PANE) and of its header (HEAD_ROLE), "" for one that is not
    there (or when tmux cannot tell)."""
    target = pane_id("view", win) or own_pane()
    found: Dict[str, str] = {}
    for line in (tmux("list-panes", "-t", target, "-F", "#{pane_id} #{@hcgui_role}") or "").splitlines() \
            if target else []:
        pane, _, role = line.partition(" ")
        if role.strip() in (RIGHT_PANE, HEAD_ROLE) and PANE_ID.fullmatch(pane):
            found.setdefault(role.strip(), pane)
    return found.get(RIGHT_PANE, ""), found.get(HEAD_ROLE, "")


def right_pane(win: Path = WINDOW) -> str:
    """The tmux id of the right pane (@hcgui_role RIGHT_PANE), "" when there is none (or tmux cannot tell)."""
    return right_panes(win)[0]


def pane_width(pane: str) -> int:
    """A pane's width in columns, 0 when tmux cannot tell."""
    out = (tmux("display", "-p", "-t", pane, "#{pane_width}") or "").strip()
    return int(out) if out.isdigit() else 0


def view_pane_command(view: Path, win: Path, base: Path, env: Sequence[Tuple[str, str]], mode: str = "view") -> str:
    """The command of the right pane: `hcgui.py view` (the relay and view.sh) with HCGUI_VIEW_DIR, its own folder;
    `mode` "head": its header (RightHead), with the same folder. tmux's terminal type, as the view (no TERM of
    hcGUI's own: what it shows is hc attach's output)."""
    pairs = [("HCGUI_WINDOW", str(win)), ("HCGUI_VIEW_DIR", str(view))]
    pairs += [(k, v) for k, v in env if k not in ("HCGUI_WINDOW", "HCGUI_VIEW_DIR") and ENV_NAME.fullmatch(k)]
    assigns = " ".join(f"{k}={shlex.quote(v)}" for k, v in pairs)
    return f"exec env {assigns} python3 {shlex.quote(str(base / 'hcgui.py'))} {mode}"


def open_right_pane(win: Path, base: Path, env: Sequence[Tuple[str, str]], width: int = 0, room: int = 0) -> str:
    """The right pane: split off the view on its right (below the tab bar), showing what the folder RIGHT_DIR's
    target names (show it there first). `width` columns (a width dragged before) while the view, `room` columns
    wide now, keeps RIGHT_ROOM of them, else RIGHT_SHARE of it. Returns its id, "" when nothing was made."""
    view = pane_id("view", win)
    if not view:
        return ""
    size = str(width) if 0 < width <= room - RIGHT_ROOM else RIGHT_SHARE
    out = tmux("split-window", "-h", "-d", "-l", size, "-t", view, "-P", "-F", "#{pane_id}",
               view_pane_command(win / RIGHT_DIR, win, base, env))
    new = (out or "").strip()
    if not PANE_ID.fullmatch(new):
        return ""
    tmux("set", "-p", "-t", new, "@hcgui_role", RIGHT_PANE)  # a right click there: hcgui.tmux.conf
    return new


def open_head_pane(right: str, win: Path, base: Path, env: Sequence[Tuple[str, str]]) -> str:
    """The right pane's header: HEAD_ROWS rows split off the top of the pane `right`. Returns its id, "" when
    nothing was made."""
    out = tmux("split-window", "-v", "-b", "-d", "-l", str(HEAD_ROWS), "-t", right, "-P", "-F", "#{pane_id}",
               view_pane_command(win / RIGHT_DIR, win, base, env, "head"))
    new = (out or "").strip()
    if not PANE_ID.fullmatch(new):
        return ""
    tmux("set", "-p", "-t", new, "@hcgui_role", HEAD_ROLE)
    return new


def share_of(size: int, most: int) -> int:
    """How much of `size` columns or lines a popup gets that needs `most`: at most POPUP_SHARE of them."""
    return min(most, size * POPUP_SHARE // 100)


def popup_size(columns: int, lines: int, look: Optional[WindowLook]) -> Tuple[int, int]:
    """(columns, lines) of a popup that needs that many, in the window as it is now; (0, 0) when that is not known."""
    return (share_of(look.width, columns), share_of(look.height, lines)) if look is not None else (0, 0)


def files_title(folder: str, server: str, width: int) -> str:
    """The files window's title: the folder, then the server's name ("": this Mac). tmux gives it `width` less 4
    columns, a space at both ends included, and would cut its end: the folder loses its start instead."""
    tail = f" · {server}" if server else ""
    return (clip_start(folder, max(8, width - 6 - text_width(tail))) if width else folder) + tail


def open_popup(mode: str, title: str, columns: int, lines: int, win: Path, base: Path,
               env: Sequence[Tuple[str, str]]) -> Optional["subprocess.Popen[bytes]"]:
    """The files window or a team's: a tmux popup over the middle of the window, `columns` wide and `lines` high (0:
    POPUP_SHARE of the window), running `hcgui.py files` or `team`, with `title` on its border. tmux's command runs
    until the popup closes, so it is started and not waited for (TabBar.watch_files, Sidebar.watch_team); its exit code
    is the program's. None when tmux is off or cannot run. BlockingIOError while the other pane's popup is open: tmux
    would only give that one the new title and say that all went well. tmux's command holds a lock on POPUP_LOCK for as
    long as it runs, so however it ends the lock is free."""
    if not tmux_enabled():
        return None
    share = f"{POPUP_SHARE}%"
    try:
        lock = os.open(win / POPUP_LOCK, os.O_RDWR | os.O_CREAT, 0o600)
    except OSError:
        return None
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return subprocess.Popen(
            [tmux_program(), "display-popup", "-E", "-w", str(columns or share), "-h", str(lines or share),
             "-T", f" {tmux_text(title)} ", pane_command(mode, win, base, env)],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, pass_fds=(lock,))
    except BlockingIOError:
        raise
    except OSError:
        return None
    finally:
        os.close(lock)


def popup_open(win: Path = WINDOW) -> bool:
    """Is a popup open over this window (open_popup)? It has the keyboard then, whatever tmux says of the panes."""
    try:
        lock = os.open(win / POPUP_LOCK, os.O_RDWR)
    except OSError:
        return False
    try:
        fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        return False
    except OSError:
        return True
    finally:
        os.close(lock)


class QuestionSign:
    """The window's file "question.side" or "question.tabs": there while a question or a text field is open in that
    pane, so words dictated with the keyboard there are no prompt (Voice.in_front)."""

    def __init__(self, pane: str, win: Path) -> None:
        self.path = win / f"question.{pane}"
        self.shown: Optional[bool] = None

    def show(self, is_open: bool) -> None:
        if is_open == self.shown:
            return
        try:
            if is_open:
                write_atomic(self.path, "\n")
            elif self.path.exists():
                self.path.unlink()
        except OSError:
            return
        self.shown = is_open


def autosize_enabled() -> bool:
    """Do the sidebar and the tab bar size their panes? In tmux, unless HCGUI_AUTOSIZE=0."""
    return os.environ.get("HCGUI_AUTOSIZE", "1") != "0" and tmux_enabled()


# ---------------------------------------------------------------------------------------------------------------
# Curses helpers
# ---------------------------------------------------------------------------------------------------------------
def setup_locale() -> None:
    """Take the user's locale; when it is unusable or not UTF-8 (LANG=xx_YY.UTF-8 does not exist on macOS, LANG=C),
    switch only the character set to UTF-8, which Ghostty always shows. Never raises."""
    try:
        locale.setlocale(locale.LC_ALL, "")
    except locale.Error:
        pass
    for name in ("", "en_US.UTF-8", "UTF-8", "C.UTF-8"):
        if utf8_screen():
            return
        try:
            locale.setlocale(locale.LC_CTYPE, name)
        except locale.Error:
            pass


def utf8_screen() -> bool:
    """Can curses draw non-ASCII? It follows the C locale's character set, not Python's own UTF-8 mode."""
    try:
        return locale.nl_langinfo(locale.CODESET).lower().replace("-", "") == "utf8"
    except (AttributeError, ValueError, locale.Error):
        return False


def glyph(text: str) -> str:
    """Text with non-ASCII glyphs swapped for ASCII when the screen cannot show them."""
    if text.isascii() or utf8_screen():
        return text
    return "".join(ASCII_GLYPHS.get(c, c if ord(c) < 128 else "?") for c in text)


class Screen:
    """Thin wrapper: every draw is cut to the window by screen columns (a wide character takes two) and cannot
    raise. The last column stays empty."""

    def __init__(self, scr: "curses.window") -> None:
        self.scr = scr

    def size(self) -> Tuple[int, int]:
        return self.scr.getmaxyx()

    def put(self, y: int, x: int, text: str, attr: int = 0) -> None:
        height, width = self.scr.getmaxyx()
        if not (0 <= y < height and 0 <= x < width - 1) or not text:
            return
        try:
            shown = fit_columns(glyph(text), width - x - 1)
            if shown:
                self.scr.addnstr(y, x, shown, len(shown), attr)
        except (curses.error, UnicodeError, ValueError):
            pass

    def fill(self, y: int, attr: int) -> None:
        _, width = self.scr.getmaxyx()
        self.put(y, 0, " " * max(0, width - 1), attr)


def setup_curses(scr: "curses.window", right: bool = False, motion: bool = False) -> None:
    """`right`: take the right button too (the menus of the sidebar and of a tab). `motion`: ncurses
    also reports the pointer moving (the sidebar's separator drag; report_drags asks the terminal for it)."""
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    try:
        curses.use_default_colors()
        for pair, color in ((1, curses.COLOR_RED), (2, curses.COLOR_GREEN), (3, curses.COLOR_YELLOW),
                            (4, curses.COLOR_BLUE), (6, curses.COLOR_CYAN),
                            (ASK_PAIR, ORANGE if getattr(curses, "COLORS", 8) >= 256 else curses.COLOR_YELLOW)):
            curses.init_pair(pair, color, -1)
    except curses.error:
        pass
    # ncurses holds a press for mouseinterval (166 ms by default), and after the release as long again, to see
    # whether it becomes a click or a double click. Interval 0 and no CLICKED in the mask: each press is reported
    # the moment it arrives, and acted on; its release is reported apart and ignored (read_mouse).
    try:
        curses.mouseinterval(0)
    except curses.error:
        pass
    try:  # ctrl+C, ctrl+\ and ctrl+Z read as keys: as signals they would end this pane for good
        curses.raw()
    except curses.error:
        pass
    curses.mousemask(mouse_buttons(right) | (curses.REPORT_MOUSE_POSITION if motion else 0))
    scr.timeout(LOOP_WAIT_MS)
    scr.keypad(True)


def mouse_buttons(right: bool) -> int:
    """The mouse events asked for: presses and releases of the left button, and of the right one when `right`. The
    releases are asked for so that ncurses reports and drops each one at once instead of keeping it back."""
    left = curses.BUTTON1_PRESSED | curses.BUTTON1_RELEASED
    return left | (curses.BUTTON3_PRESSED | curses.BUTTON3_RELEASED if right else 0)


# xterm's mode 1002: the terminal (tmux, for its pane) also reports the pointer moving while a button is held, in
# the encoding already asked for. ncurses 6.0 asks only for mode 1000 (X10 codes with the panes' screen-256color;
# SGR with a terminfo that has "1006;1000": XM), never for 1002, but decodes such moves in both encodings as
# REPORT_MOUSE_POSITION (tried in a pseudo terminal). Mode 1003 (every move, no button) is never asked for: ncurses 6.0 reads its SGR
# code 35 as a release.
DRAG_REPORTS_ON, DRAG_REPORTS_OFF = b"\x1b[?1002h", b"\x1b[?1002l"


def forget_press(scr: "curses.window") -> None:
    """For the tab bar, once a tmux popup or menu took the release of a press here: curses believes the button is still
    held and takes the next press for a move, so the next click did nothing (review, 25 Dec). Setting the mask again
    clears that; a release that does come then has no name (read_mouse_event: None)."""
    try:
        curses.mousemask(mouse_buttons(True) | curses.REPORT_MOUSE_POSITION)
    except curses.error:
        return
    report_drags(scr, True)  # the mask turned the moves off


def report_drags(scr: "curses.window", on: bool, fd: int = 1) -> None:
    """Ask the terminal for moves with a button held (mode 1002), or stop them. After the refresh: ncurses sends its
    own mouse mode from its buffer at the first refresh, and a 1000 after the 1002 would turn the moves off again
    (curses.putp is no good: its bytes wait in another buffer until the program ends). Resetting 1000 at the end
    (ncurses' endwin) turns 1002 off as well (tmux and Ghostty: any of 9, 1000, 1002, 1003 reset means no
    tracking); `on` False says it once more first."""
    try:
        scr.refresh()
        os.write(fd, DRAG_REPORTS_ON if on else DRAG_REPORTS_OFF)
    except (OSError, curses.error):
        pass


def wait_key(scr: "curses.window", win: Path, seen: Tuple[int, ...], last_round: float,
             popup: Optional["subprocess.Popen[bytes]"] = None) -> Optional[int]:
    """The next key or click; -1 as soon as a round is due without one (round_due: a pick or the tabs changed, or
    ROUND_SECONDS went by since `last_round`; or the pane's own popup has closed: until the round that sees it, a click
    is lost, forget_press); None when the pane was closed (terminal_gone)."""
    while True:
        key = scr.getch()  # at most LOOP_WAIT_MS
        if key != -1:
            return key
        if terminal_gone():
            return None
        if round_due(pick_stamp(win), seen, time.monotonic(), last_round) or popup is not None and popup.poll() is not None:
            return -1


def terminal_gone() -> bool:
    """True when the pane was closed and this program was not ended by the hangup signal (it can be switched off
    by whoever started us): the loop must end then, not spin on a keyboard that returns at once."""
    try:
        os.write(1, b"")  # nothing is written; on macOS only a write still tells that the terminal is gone
        return False
    except OSError:
        return True


ASK_PAIR = 5  # a question's text: what a key does, what is typed (owner, 26 Nov: "in orange, hard to see")
ORANGE = 208  # the 256-colour palette's orange; yellow where the terminal has 8 colours


def ask_attr() -> int:
    """How a question shows: what its keys do (y closes, enter saves) and the answer being typed, in orange, bold."""
    return curses.color_pair(ASK_PAIR) | curses.A_BOLD


def dot_attr(status: str) -> int:
    pair = STATUS_COLOR.get(status, 0)
    return curses.color_pair(pair) if pair else curses.A_DIM


def usage_attr(percent: int) -> int:
    """A usage line's look (usage_tone): dim, and from USAGE_HIGH dim in the keychain warning's colour."""
    return curses.A_DIM | (curses.color_pair(1) if usage_tone(percent) == "high" else 0)


def read_click() -> Optional[Tuple[int, int]]:
    """(x, y) of a left press, else None (a release, or nothing)."""
    mouse = read_mouse()
    return (mouse[0], mouse[1]) if mouse and mouse[2] == 1 else None


def read_mouse() -> Optional[Tuple[int, int, int]]:
    """(x, y, button) of a left (1) or right (3) press, else None. Only presses act: a release is no new click (it
    must not close the menu or the list of keys that its own press opened), and neither is a move."""
    event = read_mouse_event()
    if event is None or event[2] not in ("press", "right"):
        return None
    return (event[0], event[1], 1 if event[2] == "press" else 3)


def read_mouse_event() -> Optional[Tuple[int, int, str]]:
    """(x, y, what) of the mouse event ncurses has: what is "press" (left), "right" (a right press), "release" (of
    either button) or "motion" (the pointer moved with a button held); None for anything else."""
    try:
        _, x, y, _, buttons = curses.getmouse()
    except curses.error:
        return None
    if buttons & curses.REPORT_MOUSE_POSITION:  # first: a move carries no button bits of its own
        return (x, y, "motion")
    if buttons & curses.BUTTON1_PRESSED:
        return (x, y, "press")
    if buttons & curses.BUTTON3_PRESSED:
        return (x, y, "right")
    if buttons & (curses.BUTTON1_RELEASED | curses.BUTTON3_RELEASED):
        return (x, y, "release")
    return None


def mouse_route(what: str, dragging: bool, quiet: bool = False) -> str:
    """What the sidebar does with a mouse event (read_mouse_event's `what`, "" for none). "press": a press, acted on
    (and a drag that still ran is dropped). While the separator is dragged: "follow" for a move (the line goes
    along), "end" for the release (the line stays there). Else releases and moves are "drop": the press already
    acted, and they keep the notice, the menu and the list of keys.

    `quiet`: the drag got no event for DRAG_IDLE. A move then is "lost": most likely the press of a new click after
    the drag's release got lost (ncurses 6.0, still thinking the button is held, reads that press as a move, in X10
    and SGR alike), so the drag is dropped instead of putting the line where that click went."""
    if what in ("press", "right"):
        return "press"
    if dragging and what == "motion":
        return "lost" if quiet else "follow"
    if dragging and what == "release":
        return "end"
    return "drop"


@dataclass
class Notice:
    """One line about the last action (a failed n, s, m, +, rename or delete). It goes after NOTICE_SECONDS or at the
    next key, and is kept apart from the `hc ls` error, which the background refresh sets and clears."""

    text: str = ""
    bad: bool = True
    until: float = 0.0
    lines: int = 1  # lines it may wrap onto (the keychain warning's whole text); else cut to one

    def say(self, text: str, bad: bool = True, lines: int = 1) -> None:
        self.text, self.bad, self.until, self.lines = text, bad, time.monotonic() + NOTICE_SECONDS, lines

    def clear(self) -> None:
        self.text = ""

    def current(self) -> str:
        if self.text and time.monotonic() > self.until:
            self.text = ""
        return self.text


def unsaved(notice: Notice, exc: OSError, where: str, win: Path, keep: bool = False) -> None:
    """A state file could not be written (a full disk, a folder that cannot be written) in the loop of the pane
    `where`: the pane goes on and says so, where the error would have closed it, and what was not written is tried
    again at the next round or key. The notice is "cannot save: " and the system's words for why, not str(exc): that
    holds the temp file's path, and the reason came after the cut. The error goes to error.log. `keep`: a notice that
    shows stays (a round of the loop fails four times a second, and would hide every other notice)."""
    log_error(where, win)
    if not (keep and notice.current()):
        notice.say("cannot save: " + (exc.strerror or type(exc).__name__), lines=2)


@dataclass
class Prompt:
    """A question above the sidebar's last line. kind: "space" (new space), "move" (an agent to a space), "rename"
    (`key` in names.json, `own` the name that removes the rename; a subscription's: `data`, the usage files' names
    drawn when it was asked), "rig_target" and "rig_name" (add a server; `data` holds the target), "delete" (a
    space, `key` its group key, or a terminal, `address`; `data`: that key or address, then the addresses that end;
    answered with one key, CLOSE_YES), "forget" (`data`: the server's key and machine; `accept`: what may be typed to
    confirm). `ask` is the question's last part (what to type, or the keys), which stays on screen when the rest is
    cut."""

    kind: str
    title: str
    text: str = ""
    address: str = ""
    key: str = ""
    own: str = ""
    ask: str = ""
    accept: Tuple[str, ...] = ()
    data: Tuple[str, ...] = ()
    by_mouse: bool = False  # opened from a right-click menu: a click in another pane cancels it
    # "role" (one's own words; `own`: those it had)
    half: bytes = b""  # "role": the first bytes of a letter outside ASCII, until its last one comes

    def type_role(self, key: int) -> None:
        """A key typed into a role: any letter. curses gives one outside ASCII byte by byte (UTF-8)."""
        self.half += bytes([key])
        try:
            self.text, self.half = role_text(self.text + self.half.decode(), len(self.text)), b""
        except UnicodeDecodeError as exc:
            if exc.reason != "unexpected end of data":
                self.half = b""


@dataclass
class Menu:
    """The open action menu: the row it belongs to, its entries, the selected one. `by_mouse`: opened with a right
    click, so it takes clicks only (keys typed then were meant for the terminal: a key closes it).

    `every`: a list to pick from (role_entries), of which `entries` is the part on screen, from entry `at`
    (menu_page). It takes clicks and keys, and a letter goes to the next entry that starts with it. `back`: opened
    from a right-click menu, so the keyboard goes back to the view once it is gone."""

    item: Item
    title: str
    entries: List[Entry]
    selected: int = 0
    by_mouse: bool = False
    every: List[Entry] = field(default_factory=list)
    at: int = 0
    back: bool = False
    room: int = 0  # the lines the part on screen was cut for (fit)
    role: str = ""  # the role its terminal had when the list opened
    row: int = 0  # the line of its row when last drawn: the list stays there when a "needs you" row goes

    def fit(self, room: int) -> None:
        """Cut the part on screen for `room` lines. Other lines than before (the window's size, a warning below):
        the selected entry stays selected; "More…" too, and once it is gone nothing that sets a role."""
        if self.room and room != self.room:
            more = self.entries[self.selected].action == "role more"
            index = self.at + self.selected
            if len(self.every) <= room:
                self.at, self.selected = 0, 0 if more else index
            elif more:
                self.selected = room - 1
            else:
                self.at = self.at if self.selected < room - 1 else index
                self.selected = index - self.at
        self.room, self.entries = room, menu_page(self.every, self.at, room)
        self.selected = min(self.selected, len(self.entries) - 1)

    def more(self) -> None:
        """The next part of the list; after the last one the first."""
        self.at += len(self.entries) - 1
        self.at, self.selected = self.at if self.at < len(self.every) else 0, 0

    def jump(self, letter: str) -> None:
        """To the next entry that starts with `letter`, after the selected one, on whichever part it is."""
        now = self.at + self.selected
        order = [*range(now + 1, len(self.every)), *range(0, min(now + 1, len(self.every)))]
        hit = next((i for i in order if self.every[i].label.lower().startswith(letter)), None)
        if hit is None:
            return
        if len(self.every) > len(self.entries) or self.at:  # in parts: the one that starts with it
            self.at, self.selected = hit, 0
        else:
            self.selected = hit


@dataclass
class TabMenu:
    """A tab's open menu: the tab's address, its drawn name (with the account mark), the entries. Opened by a right
    click it takes clicks only (a key closes it, and goes on to the terminal); opened by a key (a, Shift+F10) it has
    `selected` (the entry ←→ moves to), enter runs it, an entry's letter runs that one, esc closes. -1: clicks only."""

    address: str
    label: str
    entries: List[Entry]
    selected: int = -1


def autoopen_enabled() -> bool:
    return os.environ.get("HCGUI_AUTOOPEN", "1") != "0"


# ---------------------------------------------------------------------------------------------------------------
# Engine: the data side. The sidebar is built on it; the tab bar runs one itself while its window has no sidebar.
# ---------------------------------------------------------------------------------------------------------------
# ---------------------------------------------------------------------------------------------------------------
# Voice: OpenWhisperer reads the answer to a spoken prompt aloud
# ---------------------------------------------------------------------------------------------------------------
# OpenWhisperer (github.com/PerIPan/OpenWhisperer) hears and speaks on this Mac: it types what is said into the window in
# front, and its server on 127.0.0.1 says a text. Owner, 26 Dec: "keep the voice feature, we are going to use
# openwhisperer"; before that: "everything on the laptop", "so [it] would speak-out only if I spoke-in, right?". One round:
#   1. OpenWhisperer types a dictation while this window is in front, and leaves a note of it (a file named after the
#      SHA-256 of the words): the shown terminal, when Claude Code or Pi runs in it, gets the label "voice" (the time).
#   2. The prompt is sent: role.sh, Claude Code's hook, sees the label, takes it off, notes in
#      ~/.local/state/hcgui/voice/<id> on that machine where the conversation is kept, and asks for a last line that
#      starts with VOICE_MARK. For Pi its extension pi/hcgui-voice.ts does the same, and at the end of the run leaves
#      the answer itself in voice/<id>.pi.
#   3. The turn ends, whichever tab is shown: that line (none: the answer's first sentence) goes to OpenWhisperer.
# A typed prompt has no label, so nothing is said. An answer is said when its turn ends, whichever tab is shown then
# (owner, 26 Dec; until then only the shown terminal's, and another tab stopped the voice): from a terminal that is not
# the shown one with who speaks first (voice_name). Several are said one after the other: OpenWhisperer keeps the order
# it gets them in. One that ends while somebody dictates is said after the dictation (Asked.held).
# An agent on this Mac may be read aloud by OpenWhisperer itself (its own hook for Claude Code, its own extension for
# Pi): a prompt sent as it was dictated is taken by that hook, which removes the note, and hcGUI steps back. By then
# hcGUI's side on the agent has marked the answer as asked for (step 2). So the turn is followed to its end all the
# same, nothing of it is said, and the mark is used up there (Asked.theirs, Voice.not_ours): else the next end in that
# terminal with a dictated prompt waiting gave the answer a second time, or an old one days later.
# It runs in the tab bar's program: the sidebar may be hidden.
# Whose voice (owner, 26 Dec: "on right-click, on an agent, we can 'Select voice', from those available in OW"): "Voice" in an
# agent's menu lists the voices OpenWhisperer has (its tool list_voices). An agent whose role is an agent file speaks in
# that role's voice, the same for every agent of the role (the file "voices.json" on this Mac; ROLE_VOICES until one is
# chosen); any other agent in its own (its label "speaker", which ends with the terminal). None: the one chosen in
# OpenWhisperer. Only an id of VOICE_ID's form is ever sent: OpenWhisperer says a text with an id it does not know in
# the voice chosen there, without a word. English voices only: an English line is said in the English voice.
VOICE_KEY = "l"  # "listen": voice on or off (the sidebar; in the tab bar l is the tab to the right)
SAY_KEY = "p"  # "play": the shown agent's last answer aloud, also with voice off
VOICE_SWITCH = "spoken"  # the shared file; not "voice": that is role.sh's folder in the same place on the home machine
VOICE_LABEL = "voice"
VOICE_MARK = "🔊"
VOICE_MARKS = "🔊🔉🔈\ufe0f"
VOICE_LASTS = 600.0  # a dictated prompt not sent by then is forgotten (role.sh has the same limit)
VOICE_LOOK = 1.0  # seconds between two looks at the terminal whose answer is waited for (`hc get`: 10 ms)
VOICE_SLOW = 3.0  # a look that took longer: its machine does not answer (hc gives up after 10 s); a fetch takes less
VOICE_TRIES = 6  # looks for an answer Claude Code has not written to its file yet
VOICE_LONG = 250  # characters of an answer that are said; of a longer one the first whole sentences
VOICE_MAX = 600  # the most characters said at once
VOICE_READS = 1200  # characters of a line that are looked at: the patterns take seconds for 20,000
VOICE_STALE = 60.0  # an answer older than this is not read by itself any more (the Mac slept, somebody dictated on)
VOICE_FRESH = 5.0  # a note older than this when it is seen is no dictation of now (the Mac slept)
VOICE_QUICK = 1.0  # a label set later than this after the words: the prompt may have gone without it
VOICE_SOON = 0.3  # the same while the agent works: a prompt waits unseen then, so nothing else tells; nobody presses enter sooner
VOICE_TYPED = 3.0  # so long after a dictation all of its words are typed
VOICE_KEPT = 890.0  # OpenWhisperer keeps a note for 900 s; gone before: not typed, or its own hook speaks (Voice.follow)
VOICE_HOOK = 0.5  # so long role.sh may take to get the label off once the note is gone: Claude Code runs it beside
# OpenWhisperer's own hook, which is the faster one. A label still there after it: the words were not typed
VOICE_NOTES = 0.05  # seconds between two looks for a new note, while its folder cannot be watched (Watch)
VOICE_WATCH = 0.25  # and while it is watched: a note wakes the listener at once, a window that closes is seen by then
VOICE_ASKS = 1.0  # and between two questions how OpenWhisperer is
VOICE_AGAIN = 20.0  # the longest wait before a machine that gave no answer is asked again: an answer is said for 60 s
VOICE_DONE = "Finished. The answer is on the screen."
VOICE_FAILED = "It stopped with an error. It is on the screen."  # also: the subscription is used up
VOICE_OTHER = "another agent"  # who speaks, when nothing names the terminal (voice_name)
VOICE_CALLER = "hcGUI"  # sent as User-Agent with every call: OpenWhisperer shows who asks; no version, hcGUI's code has none
VOICE_IDS = 33  # the texts this window had said last, by OpenWhisperer's ids: what `l` and a new dictation end.
# As many as OpenWhisperer holds at once (one spoken, 32 waiting)
VOICE_DATA = Path.home() / "Library/Application Support/OpenWhisperer"  # its settings and notes
VOICE_NONE = "voice needs OpenWhisperer (README)"
VOICE_MUTED = "OpenWhisperer is muted"
VOICE_AWAY = "OpenWhisperer does not run, or is too old for voice (README)"
VOICE_NO_HOOK = "not read aloud: role.sh does not run there (README: Voice, Setup)"
VOICE_LATE = "not read aloud: the prompt was sent before its label"
VOICE_LATE_OR_NONE = "not read aloud: sent before its label, or role.sh does not run there"
VOICE_NO_EXTENSION = "not read aloud: hcGUI's extension is not loaded in Pi there (README: Voice, Setup)"
VOICE_LATE_OR_NO_EXTENSION = "not read aloud: sent before its label, or hcGUI's extension is not loaded in Pi there"
VOICE_NO_AGENT = "nothing to read aloud: neither Claude Code nor Pi is seen there"
VOICE_ID = re.compile(r"pocket:(?:[a-z]{2}:)?[a-z0-9_-]{1,32}")  # OpenWhisperer's ids: pocket:heart, pocket:de:jane
VOICES_FILE = "voices.json"  # in the state folder: {an agent file's name: a voice's id, "" for OpenWhisperer's own}
SPEAKER_LABEL = "speaker"  # a terminal's own voice ("voice" is the mark of a dictated prompt)
# Until a voice is chosen for them, the roles that come with hcGUI (roles/). Owner, 26 Dec: "do tech-lead as Heart".
ROLE_VOICES = {"0tech-lead": "pocket:heart", "0architect": "pocket:vera", "0product-owner": "pocket:jane",
               "0developer": "pocket:alba"}
SPEAKER_OWN = "OpenWhisperer's own"  # the list's first entry: the voice chosen in OpenWhisperer
SPEAKER_NEW = "↓"  # after a voice OpenWhisperer has yet to download

# What the agent in terminal $1 answered last, from Claude Code's own file (role.sh noted where). $2: "take" (the answer
# to a dictated prompt, once), "look" (is one waited for?), "again" (whatever it said last), "drop" (wait for none any
# more: somebody else speaks it, Voice.not_ours). To "take", a text with the marked line goes before a later one
# without: Claude Code may have started a turn of its own since (a task ended); and a text before a tool call is no
# answer. A prompt sent while it worked is an "attachment" there. Exit 3: role.sh noted nothing; 4: the last prompt was
# typed; 5: the file cannot be read; 6: no answer in it yet; 7: no jq.
VOICE_SCRIPT = ('f=${HCGUI_STATE:-$HOME/.local/state/hcgui}/voice/$1; [ -f "$f" ] || exit 3; '
                '{ IFS= read -r p; IFS= read -r a; } <"$f"; [ "$2" = again ] || [ "$a" = asked ] || exit 4; '
                '[ "$2" != look ] || exit 0; [ "$2" != drop ] || { printf "%s\\n\\n" "$p" >"$f"; exit 0; }; '
                '[ -r "$p" ] || exit 5; '
                'for j in /usr/bin/jq "$(command -v jq)" /opt/homebrew/bin/jq /usr/local/bin/jq; do '
                '[ -n "$j" ] && [ -x "$j" ] && break; j=; done; [ -n "$j" ] || exit 7; '
                't=$(/usr/bin/tail -c 2000000 "$p" | "$j" -n -R -r --arg how "$2" '
                "'reduce (inputs | fromjson? | select(type == \"object\" and .isSidechain != true and .isMeta != true)) "
                'as $e ({}; ($e.message.content? // "") as $c '
                '| (if ($c | type) == "string" then $c elif ($c | type) == "array" then '
                '([$c[] | select(type == "object" and .type == "text") | .text] | join("\\n")) else "" end) as $t '
                '| if $e.type == "attachment" and $e.attachment.type? == "queued_command" and '
                '($e.attachment.origin.kind? // "human") == "human" then (if $how == "take" then {} else . end) '
                'elif $t == "" then . elif $e.type == "assistant" then '
                '(if $t | test("(^|\\n)[> *_-]*\\ud83d\\udd0a") then .marked = $t else . end) '
                '| if $how == "take" and $e.message.stop_reason? == "tool_use" then . else .last = $t end '
                'elif $e.type == "user" and ($e.origin.kind? // "human") == "human" then '
                '(if $how == "take" then {} else . end) else . end) '
                '| (if $how == "take" then .marked else null end) // .last // "" | .[-20000:]\'); '
                '[ -n "$t" ] || exit 6; [ "$2" != take ] || printf "%s\\n\\n" "$p" >"$f"; printf "%s" "$t"')
# The same for Pi, from the note its extension leaves (pi/hcgui-voice.ts), with the answer in it: line 1 "asked" while
# the answer to a dictated prompt waits, line 2 "new" when the text below answers the last prompt (else it is the
# answer before, kept for "again"), then the text. No jq. Exit 3: no note (the extension is not loaded
# there, or nobody dictated to this terminal yet); 4: the last prompt was typed; 6: no answer yet. "take" writes the
# note anew without "asked", beside it and then over it, for its owner only: it holds an answer. So does "drop", and
# prints nothing; only once the answer is there (6 before that): the extension writes "asked" at the end of the run
# from what it remembers, whatever the note says until then. The script goes with each call, so an extension of
# any age is read by it.
VOICE_SCRIPT_PI = ('f=${HCGUI_STATE:-$HOME/.local/state/hcgui}/voice/$1.pi; [ -f "$f" ] || exit 3; '
                   '{ IFS= read -r a; IFS= read -r n; } <"$f"; [ "$2" = again ] || [ "$a" = asked ] || exit 4; '
                   '[ "$2" != look ] || exit 0; [ "$2" = again ] || [ "$n" = new ] || exit 6; '
                   't=$(/usr/bin/tail -n +3 "$f"); [ -n "$t" ] || [ "$2" = drop ] || exit 6; '
                   '[ "$2" = again ] || { umask 077; { printf "\\n%s\\n" "$n"; /usr/bin/tail -n +3 "$f"; } >"$f.take" '
                   '&& /bin/mv -f "$f.take" "$f"; } 2>/dev/null; [ "$2" = drop ] || /usr/bin/tail -n +3 "$f"')


def voice_app() -> bool:
    """Is OpenWhisperer on this Mac? It makes its folder when it is started for the first time."""
    return VOICE_DATA.is_dir()


def read_voice_on(state: Path = STATE) -> bool:
    """Is voice on (the shared file "spoken", every window)? Off until switched on."""
    return read_text(state / VOICE_SWITCH) == "on"


def write_voice_on(on: bool, state: Path = STATE) -> None:
    write_atomic(state / VOICE_SWITCH, ("on" if on else "off") + "\n")


def voice_entry(on: bool) -> Entry:
    """Voice's switch, named for what it does now."""
    return Entry("voice", "Voice off" if on else "Voice on", VOICE_KEY)


SAY_ENTRY = Entry("say", "Read aloud", SAY_KEY)
SPEAKER = Entry("speaker", "Voice", "")  # whose voice says this agent's lines (Sidebar.ask_voice)


@dataclass(frozen=True)
class Speaker:
    """One voice of OpenWhisperer: its id, its name, what is said of it in the list ("female, US"; "German"), and is its
    file on this Mac (else OpenWhisperer downloads it when it is first used)."""

    id: str
    name: str
    about: str = ""
    cached: bool = True


def parse_speaker(listed: Any) -> Optional[Speaker]:
    """One entry of OpenWhisperer's list of voices; None for one hcGUI would not send (VOICE_ID) or cannot name, and for
    a voice of another language: the line is asked for in English, and OpenWhisperer says an English line in the English
    voice of that name whatever was picked (review, 26 Dec: only "This is Jane." came in the German one)."""
    if not isinstance(listed, dict) or listed.get("language") not in (None, "", "English"):
        return None
    voice, name = listed.get("id"), listed.get("name")
    if not (isinstance(voice, str) and VOICE_ID.fullmatch(voice) and isinstance(name, str) and name.strip()):
        return None
    region, gender = (printable(str(listed.get(k) or "")).strip()[:12] for k in ("region", "gender"))
    return Speaker(voice, printable(name).strip()[:16], ", ".join(a for a in (gender.lower(), region) if a),
                   listed.get("cached") is not False)


def voice_entries(voices: Sequence[Speaker], now: str) -> List[Entry]:
    """The list "Voice" opens: the voice chosen in OpenWhisperer first, then its voices by name, each with what it is and
    SPEAKER_NEW while it is not downloaded. The one in use says so."""
    wide = max((text_width(v.name) for v in voices), default=0) + 1
    listed = any(v.id == now for v in voices)  # one OpenWhisperer no longer has is said in the voice chosen there
    return ([Entry("speaker none", SPEAKER_OWN, "" if listed else "now")] +
            [Entry("speaker " + v.id, (v.name.ljust(wide) + v.about + ("" if v.cached else " " + SPEAKER_NEW)).rstrip(),
                   "now" if v.id == now else "") for v in voices])


def read_role_voices(state: Path = STATE) -> Dict[str, str]:
    """The voices chosen for roles (VOICES_FILE). {} without the file, or with one that is not what hcGUI wrote."""
    try:
        data = json.loads(read_text(state / VOICES_FILE) or "{}")
    except ValueError:
        return {}
    return {k: v for k, v in data.items() if isinstance(k, str) and isinstance(v, str)} if isinstance(data, dict) else {}


def write_role_voice(name: str, voice: str, state: Path = STATE) -> None:
    """Keep `voice` for the role `name`; "": the voice chosen in OpenWhisperer, also for a role of ROLE_VOICES."""
    write_atomic(state / VOICES_FILE, json.dumps({**read_role_voices(state), name: voice}, indent=1, sort_keys=True) + "\n")


def voice_name(address: str, own: str, group: str, names: Mapping[str, str]) -> str:
    """Who speaks, for an answer from a terminal that is not the shown one: its display name (`names`: names.json),
    else the name hc has for it (`own`), else its space (`group`: the group this window showed it in when it was
    dictated into, Voice.group_of) by its display name or its own. A server only by a display name: its user@host is
    nothing for the ear. The first of them that has a letter or a digit to say, "" when none has (a name that is one
    emoji). Not by the rules for prose (speakable makes "the file" of web/api/v2 and "the commit" of a1b2c3d): what is
    no letter, digit or one of . _ - ' becomes a space."""
    kind, _, space = group.partition(":")
    for name in (names.get("term:" + address), own, names.get(group), space if kind == "space" else ""):
        kept = "".join(c if c.isalnum() or unicodedata.category(c)[0] == "M" or c in "._-'" else " "
                       for c in (name if isinstance(name, str) else ""))
        kept = " ".join(kept.split())[:NAME_MAX].strip()
        if any(c.isalnum() for c in kept):
            return kept
    return ""


def voice_of(role: str, own: str, state: Path = STATE) -> str:
    """The voice an agent's lines are said in: its role's when the role is an agent file (chosen in the list, else
    ROLE_VOICES), else its own (`own`: its label "speaker"). "": the voice chosen in OpenWhisperer. Never an id that
    is not of VOICE_ID's form: a label is set by whoever reaches hc."""
    name = role_agent(role)
    voice = read_role_voices(state).get(name, ROLE_VOICES.get(name, "")) if name else own
    return voice if VOICE_ID.fullmatch(voice) else ""
# Voice in the "?" list: last, below the status dots, apart from the keys (owner, 26 Dec: "it is a feature")
VOICE_HELP = ((VOICE_KEY, "on/off"), (SAY_KEY, "read answer aloud"))
VOICE_TITLE = "voice"
VOICE_GAP = 3  # empty lines above it
# The voice part's last line (owner, 26 Dec: "the 'link' at the bottom of the voice section in (i), with the GitHub
# repo", then: "link should be only the word link, underlined"): a left click on the word opens OpenWhisperer's page.
VOICE_LINK = "https://github.com/PerIPan/OpenWhisperer"
VOICE_LINK_TEXT = "link"

LINK_RE = re.compile(r"!?\[([^\]]*)\]\([^)\s]*\)")


# Before a thing with a noun of its own ("in commit a1b2c3d") "the" is missing after these, and after no other word ("a
# new file src/a.ts"); a thing without a noun gets none after OWNED ("your ~/.zshrc": your file)
LINKING = frozenset("in of to from at on with by and or as for is are was into via under after before since until than "
                    "see between that because if when while but not near inside per".split())
OWNED = frozenset("a an my your our its their this each every another any no new old first second other same "
                  "whose".split())


def named(noun: str) -> Callable[["re.Match[str]"], str]:
    """The words for a thing that is not read out: "the" and its own noun when the text has one before it ("the file
    src/x.py", "Commit a1b2c3d"), else `noun`; "the" only where it belongs."""
    def said(m: "re.Match[str]") -> str:
        own = m["noun"] or ""
        word = own.strip().lower() or noun
        if noun == "commit" and len(re.findall(A_COMMIT, m[0])) > 1:
            word = "commits"
        before = re.search(r"([\w'’]+)\s+$", m.string[:m.start()])
        word_before = before[1] if before and not m["the"] else ""
        last = word_before.lower()
        # "Pushed commit a1b2c3d"
        goes_on = last in LINKING or word_before[:1].isupper() and last.endswith("ed")
        if last and (last in OWNED or own and not goes_on):
            return word
        return ("The " if (m["the"] or own).strip()[:1].isupper() else "the ") + word
    return said


BEFORE = r"(?P<the>\b[Tt]he )?(?P<noun>\b(?:%s) )?"  # with `named`
A_COMMIT = r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b"
PATH_PARTS = frozenset("app apps assets bin build components dev dist docs etc hooks include lib libs node_modules opt "
                       "packages scripts src test tests tmp usr utils var".split())
PATH_BEFORE = re.compile(r"\b(?:in|under|inside|from|at|file|files|folder|folders|path|directory|module|package|branch|"
                         r"route|repo|see|open|delete|remove)\s+$", re.I)


def choice(m: "re.Match[str]") -> str:
    """"yes/no/later" with commas; a path of plain words ("src/app/api", "in one/two/three") stays, for the next rule."""
    path = PATH_PARTS.intersection(m[0].lower().split("/")) or PATH_BEFORE.search(m.string[:m.start()])
    return m[0] if path else m[0].replace("/", ", ")


# What is no word: said by what it is, in this order (an address before a path, a command of Claude Code before both)
SPOKEN_FOR: Tuple[Tuple["re.Pattern[str]", Union[str, Callable[["re.Match[str]"], str]]], ...] = (
    (re.compile(BEFORE % "[Ll]ink|[Pp]age|[Aa]ddress" + r"<?\b(?:https?://|www\.)[^\s<>)]+>?"), named("link")),
    (re.compile(BEFORE % "[Ii]d|[Ss]ession" + r"\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b"), named("id")),
    (re.compile(r"(?<![\w/.~])/([a-z][a-z-]+)(?![\w/.])"), r"slash \1"),
    (re.compile(r"(?<![\w./~-])[A-Za-z]+(?:/[A-Za-z]+){2,}(?![\w/-]|\.\w)"), choice),
    # a path: from ~ . or /, or with a file's ending, or of three parts ("I/O", "and/or", "3/4" and a date are none)
    (re.compile(BEFORE % "[Ff]ile|[Ff]older|[Pp]ath|[Ss]cript" +
                r"(?<![\w/])(?:(?:~|\.{1,2})(?:/[\w.@+-]+)+|(?:/[\w.@+-]+){2,}|(?:[\w.@+-]+/)+[\w@+-]+(?:\.[\w-]+)*"
                r"\.[A-Za-z]\w{0,9}|(?=[\w.@+/-]*[A-Za-z])[\w.@+-]+(?:/[\w@+-][\w.@+-]*){2,})\b/?(?::\d+)*"), named("file")),
    (re.compile(BEFORE % "[Cc]ommits?" + A_COMMIT + f"(?:(?:, and |, | and ){A_COMMIT})*"), named("commit")),
    (re.compile(r"\s*(?:→|->|=>)\s*"), " to "),
    (re.compile(r"(?:>=|≥)\s?(?=\$?\d)"), "at least "),
    (re.compile(r"(?:<=|≤)\s?(?=\$?\d)"), "at most "),
    (re.compile(r"(?<![\w<])<\s?(?=\$?\d)"), "under "),
    (re.compile(r"(?<![\w>])>\s?(?=\$?\d)"), "over "),
    (re.compile(r"\b([CF])#(?!\w)"), r"\1 sharp"),
    (re.compile(r"(?<![\w.-])(\d+(?:\.\d+)?)\s?[–-]\s?(?=\d+(?:\.\d+)?(?![\w-]|\.\d))"), r"\1 to "),
    (re.compile(r"\s+[–—-]{1,2}\s+"), ", "),
    (re.compile(r"(?<=\w)\s*&\s*(?=\w)"), " and "),
    (re.compile(r"[~≈]\s?(?=\d)"), "about "),
    (re.compile(r"(?<!\w)#(?=\d)"), "number "),
    (re.compile(r"(?<=\d)\s?%"), " percent"),
    (re.compile(r"(?<=\d)\s?ms\b"), " milliseconds"),
    (re.compile(r"(?<=\d)\s?KB\b", re.I), " kilobytes"),
    (re.compile(r"(?<=\d)\s?MB\b"), " megabytes"),
    (re.compile(r"(?<=\d)\s?GB\b"), " gigabytes"),
)
# "approx. 40", "No. 7" and "the U.S. site" go on
SENTENCE_END = re.compile(r"(?<!\be\.g)(?<!\bi\.e)(?<!\betc)(?<!\bvs)(?<!\bDr)(?<!\bapprox)(?<!\bU\.S)"
                          r"(?!(?<=\bNo)\.\s+\d)[.!?…][\"')\]]*(?=\s|$)")
# A first sentence that says nothing about the result (Voice speaks VOICE_DONE then)
NO_RESULT = re.compile(r"(?:let me|i'll|i’ll|i will|i'm going to|here(?:'s|’s| is| are)|now\b|first\b|sure\b|looking)", re.I)


def speakable(text: str) -> str:
    """`text` as a voice can say it, on one line: no marks of Markdown, links by their words, an address, a path or a
    commit by what it is, no pictures. "" when no letter or digit is left."""
    text = LINK_RE.sub(r"\1", unicodedata.normalize("NFC", " ".join(text[:VOICE_READS].split())))
    text = re.sub(r"(?<=\d)\s?\*\s?(?=\d)", " times ", re.sub(r"~~.*?~~", "", text))
    text = re.sub(r"[`*]+|(?<!\w)_+|_+(?!\w)", "", text)
    for what, said in SPOKEN_FOR:
        text = what.sub(said, text)
    text = "".join(c if unicodedata.category(c) not in ("Cc", "Cf", "Cn", "Co", "Cs", "Mn", "Sk", "So") or c == "°"
                   else " " for c in text)
    text = " ".join(re.sub(r"[#|<>{}\\^]+|\(\s*\)|\[\s*\]", " ", text).split())
    text = re.sub(r"\s+([,.;:!?])", r"\1", text).strip(" ,;:-")
    return text if any(c.isalnum() for c in text) else ""


def whole(text: str) -> str:
    """`text` as sentences: a full stop when it has none; over VOICE_LONG characters its first whole ones, and where
    the rest is."""
    if text and text[-1] not in ".!?…":
        text += "."
    if len(text) <= VOICE_LONG:
        return text
    ends = [m.end() for m in SENTENCE_END.finditer(text) if m.end() <= VOICE_LONG]
    if not ends and len(text) <= VOICE_MAX:
        return text  # one long sentence
    return (text[:ends[-1]] if ends else text[:VOICE_LONG].rsplit(" ", 1)[0] + ".") + " The rest is on the screen."


def spoken_line(answer: str) -> str:
    """What is said of an answer: its last line that starts with VOICE_MARK. Without one its first sentence, when that
    tells something by itself (no heading, code, table or list, no "Let me…", nothing that ends in a colon), else
    VOICE_DONE. "" for an empty answer. Every line is cleaned here, whatever the prompt asked for; and a first sentence
    alone may promise what the rest takes back."""
    lines = [line.strip() for line in answer.splitlines() if line.strip()]
    marked = [line.lstrip("> *_-") for line in lines]
    for line in reversed([line.lstrip(VOICE_MARKS + ": *_") for line in marked if line[:1] and line[0] in VOICE_MARKS]):
        said = speakable(line)
        if said:
            return whole(said)
    if not lines:
        return ""
    end = SENTENCE_END.search(lines[0])
    first = lines[0][:end.end()] if end else ""
    said = speakable(first)
    if not said or len(said) > VOICE_LONG or re.match(r"[#|>~`]|[-*+•]\s|\d+[.)]\s", lines[0]) or "`" in first \
            or NO_RESULT.match(said):
        return VOICE_DONE
    return said


def has_line(answer: str) -> bool:
    """Does `answer` hold a line that starts with VOICE_MARK: the line asked for?"""
    lines = (line.strip().lstrip("> *_-") for line in answer.splitlines())
    return any(line[0] in VOICE_MARKS for line in lines if line)


def not_spoken(message: Any) -> str:
    """Why OpenWhisperer did not say a text, for a person: its message is written for an agent ("Not spoken: the German
    voice is still downloading (12 of 227 MB). Do not retry; reply in text only.")."""
    text = printable(message).strip() if isinstance(message, str) else ""
    text = re.sub(r"\s*Do not retry; reply in text only\.$", "", re.sub(r"^Not spoken:\s*", "", text))
    return text[:200] or "OpenWhisperer could not say it"


@dataclass(frozen=True)
class VoiceState:
    """How OpenWhisperer is (its GET /v1/state). `recording`: from the key pressed until the words are typed or dropped;
    `submits`: it presses enter itself; `focus`: the app chosen there as App Focus, "": none; `target`: the app its
    newest dictation is typed into (App Focus, else the one in front when the key was pressed), None: it does not tell."""

    recording: bool = False
    speaking: bool = False
    muted: bool = False
    submits: bool = False
    focus: str = ""
    target: Optional[str] = None


class OpenWhisperer:
    """What hcGUI uses of OpenWhisperer: its notes of what was dictated, and three calls to its server on this Mac.
    OSError with words for a person when it cannot do what is asked."""

    def __init__(self, data: Optional[Path] = None) -> None:
        self.data = data or VOICE_DATA
        self.notes = self.data / "voice_turns"

    def ask(self, method: str, path: str, body: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """One request to 127.0.0.1; the JSON object it answers with."""
        import http.client  # only here: it takes 15 ms to load

        try:
            port = int(read_text(self.data / "tts_port"))
        except ValueError:
            port = 0
        line = http.client.HTTPConnection("127.0.0.1", port if 1024 <= port <= 65535 else 8000, timeout=3.0)
        try:
            line.request(method, path, None if body is None else json.dumps(body),
                         {"Content-Type": "application/json", "User-Agent": VOICE_CALLER})
            answer = line.getresponse()
            data = json.loads(answer.read(65536))
        except (OSError, http.client.HTTPException, ValueError):
            raise OSError(VOICE_AWAY) from None
        finally:
            line.close()
        if answer.status not in (200, 202) or not isinstance(data, dict):
            raise OSError(VOICE_AWAY)
        return data

    def state(self) -> VoiceState:
        """Asked before any text is sent: another program may have the port."""
        data = self.ask("GET", "/v1/state")
        if data.get("app") != "OpenWhisperer":
            raise OSError(VOICE_AWAY)
        focus, target = data.get("focus"), data.get("target")
        return VoiceState(data.get("recording") is True, data.get("speaking") is True, data.get("muted") is True,
                          data.get("submits") is True, focus if isinstance(focus, str) else "",
                          target if isinstance(target, str) and target else None)

    def play(self, text: str, voice: str = "", who: str = "") -> str:
        """Say `text` in `voice` ("": the one chosen in OpenWhisperer); its id, for `stop`. `who`: the name of who
        speaks, for OpenWhisperer's window (its field "from"); it never says it, `text` holds what is said. 2.3.0
        shows it; 2.2.0 and 2.2.1 read only the text and the voice."""
        data = self.ask("POST", "/v1/audio/play", {"input": text, **({"voice": voice} if voice else {}),
                                                   **({"from": who} if who else {})})
        if data.get("status") != "accepted":
            raise OSError(VOICE_MUTED if data.get("status") == "muted" else not_spoken(data.get("message")))
        return str(data.get("id") or "")

    def voices(self) -> List[Speaker]:
        """Its voices, in the order of its own settings (its tool list_voices, which agents on this Mac use too)."""
        data = self.ask("POST", "/mcp", {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                        "params": {"name": "list_voices", "arguments": {}}})
        try:
            listed = json.loads(data["result"]["content"][0]["text"])["voices"]
        except (KeyError, IndexError, TypeError, ValueError):
            raise OSError(VOICE_AWAY) from None
        return [v for v in map(parse_speaker, listed if isinstance(listed, list) else []) if v is not None]

    def stop(self, spoken: str) -> None:
        """End the text `play` gave this id, and no other: an agent on this Mac may speak too."""
        self.ask("POST", "/v1/audio/stop", {"id": spoken})

    def newest(self) -> Tuple[float, str]:
        """The last dictation: when its note was written, just before the words were typed, and the note's name (the
        SHA-256 of the words). (0, "") without one."""
        last = 0.0, ""
        try:
            for name in os.listdir(self.notes):
                if re.fullmatch("[0-9a-f]{64}", name) and self.noted(name):
                    last = max(last, ((self.notes / name).stat().st_mtime, name))
        except OSError:  # nothing was dictated yet; or a note was taken away just now: the next look has the rest
            pass
        return last

    def noted(self, words: str) -> bool:
        return (self.notes / words).exists()


class Watch:
    """Waits until something is made, renamed or deleted in one of some folders, without looking at them: kqueue
    (macOS; measured: 0.1 ms from a new file to the wake, 26 Dec). OpenWhisperer writes each
    note as a new file renamed into its folder, also for words dictated before, and hcGUI its switch the same way
    (write_atomic): each is a change of the folder itself. All folders or none. For one thread."""

    CHANGES = (getattr(select, "KQ_NOTE_WRITE", 0) | getattr(select, "KQ_NOTE_DELETE", 0)
               | getattr(select, "KQ_NOTE_RENAME", 0))

    def __init__(self, *folders: Path) -> None:
        self.folders = folders
        self.fds: List[int] = []
        self.queue: Any = None  # select.kqueue; None: not watching

    def open(self) -> bool:
        """Watch the folders from now on. False when one of them is not there (nothing was dictated on this Mac yet),
        or without kqueue."""
        make = getattr(select, "kqueue", None)
        if make is None:
            return False
        try:
            self.queue = make()
            for folder in self.folders:
                # O_EVTONLY (Python 3.10): the folder's disk can still be taken out. Before it: an ordinary read
                self.fds.append(os.open(folder, getattr(os, "O_EVTONLY", os.O_RDONLY) | os.O_DIRECTORY))
                self.queue.control([select.kevent(self.fds[-1], select.KQ_FILTER_VNODE,
                                                  select.KQ_EV_ADD | select.KQ_EV_CLEAR, self.CHANGES)], 0)
        except OSError:
            self.close()
            return False
        return True

    def same(self) -> bool:
        """Are the watched folders still the ones at their paths: none removed, none replaced by another?"""
        try:
            return all(os.path.samestat(os.fstat(fd), os.stat(folder)) for fd, folder in zip(self.fds, self.folders))
        except OSError:
            return False

    def wait(self, seconds: float) -> Optional[bool]:
        """Until one of the folders changes: True; `seconds` at most: False. True too right after the watch began or
        ended (a folder went): what changed before it began was not seen, so the caller looks once. None while the
        folders cannot be watched: the caller waits its own way and asks again. A change between two waits is kept
        for the next one."""
        if self.queue is None:
            return True if self.open() else None
        try:
            changed = bool(self.queue.control(None, len(self.fds), max(seconds, 0.0)))
        except OSError:
            changed = True
        if not self.same():
            self.close()
            return True
        return changed

    def close(self) -> None:
        for fd in self.fds:
            try:
                os.close(fd)
            except OSError:
                pass
        self.fds = []
        if self.queue is not None:
            try:
                self.queue.close()
            except OSError:
                pass
        self.queue = None


@dataclass(frozen=True)
class TurnLook:
    """One terminal as `hc get` has it now: its status, hc's count of ended turns, what the status says, the agent
    voice works with that runs there (one of VOICE_AGENTS; "": none of them), does it still carry the label "voice" (no
    prompt was sent since), and since when it has the status."""

    status: str
    turn: int
    message: str
    app: str
    marked: bool
    at: float = 0.0  # seconds since 1970; 0: not known
    role: str = ""  # its label "role"
    speaker: str = ""  # its label "speaker": its own voice (voice_of)
    name: str = ""  # the name hc has for it ("": none)


def parse_turn(raw: str) -> TurnLook:
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("unexpected hc get output")
    found = data.get("status"), data.get("labels")
    status, labels = (d if isinstance(d, dict) else {} for d in found)
    turn, at = data.get("turn"), data.get("status_ms")
    role, speaker, name = (v if isinstance(v, str) else ""
                           for v in (labels.get("role"), labels.get(SPEAKER_LABEL), data.get("name")))
    app, front = status.get("app"), data.get("foreground")
    if not isinstance(app, str) or app not in VOICE_AGENTS:
        app = parse_foreground(front) or (PI_AGENT if pi_in_front(front) else "")
    if app == PI_AGENT:
        role = ""  # role.sh hands a role to Claude Code only: one left on the terminal is not Pi's, nor is its voice
    return TurnLook(str(status.get("state") or ""), turn if isinstance(turn, int) else 0,
                    str(status.get("msg") or ""), app,
                    bool(labels.get(VOICE_LABEL)), at / 1000 if isinstance(at, int) else 0.0, role, speaker, name)


def unknown(look: TurnLook, asked: "Asked") -> bool:
    """Pi, dictated to, is in front and reports no status: its editor for a prompt is open, and what it does is not
    known until that is closed."""
    return not look.status and look.app == asked.app == PI_AGENT


@dataclass
class Asked:
    """A terminal dictated into, whose answer is waited for: hc's turn count then, and since when."""

    address: str
    turn: int
    busy: bool  # it worked then: the turn that ends first may be the one before
    since: float
    words: str = ""  # the dictation: its note's name
    at: float = 0.0  # when it was typed, seconds since 1970
    pane: str = ""  # the sidebar or the tab bar, when it had the keyboard: do the words go on to the terminal? "": yes
    before: Optional["Asked"] = None  # what was waited for there until then; and before that one, while its own
    # prompt was not sent (sent_last)
    submits: bool = False  # OpenWhisperer pressed enter itself: the prompt may have been faster than the label
    look_at: float = 0.0  # when to look again
    ended: bool = False  # its turn ended: the answer is being fetched, or waits for the end of a dictation
    ended_at: float = 0.0  # when, as hc has it (seconds since 1970): what waited is said in this order
    held: Optional[str] = None  # the answer, fetched and not said: somebody dictated by then. Said after that
    seen: float = 0.0  # the last look its machine answered, with a status (time.monotonic); 0: none yet
    going: float = 0.0  # the last look that did not show the end of its turn: when, by this Mac's clock (seconds since
    # 1970; 0: none yet). The end came after it, whatever the clock of the terminal's machine says (Voice.answer)
    tries: int = 0
    silent: bool = False  # its machine gave no answer at the last look or fetch
    group: str = ""  # the group this window showed it in then ("space:dev"): to say who speaks (Voice.group_of)
    told: bool = False  # that role.sh does not run there (Pi: its extension)
    exact: bool = False  # the label names the words: it may have come after the prompt
    app: str = CLAUDE_AGENT  # what ran there then (one of VOICE_AGENTS): its script reads the answer (Voice.read)
    sent: bool = False  # a look showed its label gone: its prompt was sent, and the mark on the agent's side is its own
    theirs: bool = False  # somebody else speaks its answer: OpenWhisperer's own hook, on this Mac, took the prompt when
    # hcGUI's side on the agent had marked it. Waited for to the end of its turn, never said (Voice.not_ours)


def sent_last(asked: Optional[Asked]) -> Optional[Asked]:
    """Whose answer hcGUI's side on the agent has marked as asked for, as far as this window saw: the newest of `asked`
    and of what was waited for before it whose prompt was sent. None: none of them was."""
    while asked is not None and not asked.sent:
        asked = asked.before
    return asked


class Voice:
    """See the section's comment. Two threads: `listen` waits for a dictation, `follow` for the answer. What it has to
    tell a person goes to `notices`, drawn by the tab bar."""

    def __init__(self, win: Path = WINDOW, state: Path = STATE, hc: Runner = None,
                 app: Optional[OpenWhisperer] = None) -> None:
        self.win, self.state = win, state
        self.hc = hc or run_hc
        self.app = app or OpenWhisperer()
        self.now: Optional[VoiceState] = None  # None: OpenWhisperer does not run (or voice is off)
        self.ask_at = 0.0  # when to ask it again
        self.heard = 0.0  # the note seen last, or when voice was switched on; 0: voice is off
        self.marking = threading.Lock()  # held while a new label is set and its entry made (dictated)
        self.taking = False  # `listen` takes a new dictation in: until its entry is made, somebody dictates (recording)
        self.asked: Dict[str, Asked] = {}  # by address. `listen` puts a new one in while `follow` works on the last:
        # taken out by `forget` and `not_dictated`, and all at once when voice is switched off
        self.spoken: Deque[str] = deque(maxlen=VOICE_IDS)  # what this window had said last: OpenWhisperer's ids
        self.read_out: Dict[str, str] = {}  # by address: the answer p read aloud, as VOICE_SCRIPT gave it. The end of
        # its turn does not say it a second time (an agent with work in the background: p comes first, by minutes)
        self.notices: Deque[Tuple[str, bool]] = deque(maxlen=3)  # (text, is it an error)
        self.stopped = threading.Event()
        self.watch: Optional[Watch] = None  # the listener's, from start() on (wait_note)
        self.sign: Optional[str] = None  # last written to the window's file "voice"
        self.sign_at = 0.0  # when to write it again: it could not be written (show_sign)
        self.was_on = False  # voice at the last look (follow)
        self.away_told = False  # said once that OpenWhisperer does not run
        self.mute_told = False  # said once that it could not speak

    def start(self) -> None:
        self.watch = Watch(self.app.notes, self.state)
        threading.Thread(target=self.listen_forever, daemon=True).start()
        threading.Thread(target=self.forever, args=(self.follow,), daemon=True).start()

    def listen_forever(self) -> None:
        """The listener's thread: `listen` until stop(), woken by its watch (wait_note), which it closes at its end."""
        try:
            self.forever(self.listen, self.wait_note)
        finally:
            if self.watch is not None:
                self.watch.close()

    def forever(self, step: Callable[[], float], wait: Optional[Callable[[float], object]] = None) -> None:
        """`step` until stop(), as many seconds apart as it returns, or as `wait` makes of them. It never ends on an
        error."""
        while not self.stopped.is_set():
            try:
                pause = step()
            except Exception:  # noqa: BLE001 - this thread must never end
                log_error("voice", self.win)
                self.stopped.wait(1.0)  # by the clock, not `wait`: what failed may have changed a watched folder
                continue  # itself, and the step came again at once, without end (review, 26 Dec)
            (wait or self.stopped.wait)(pause)

    def wait_note(self, pause: float) -> None:
        """The listener's wait between two looks. While the folders of OpenWhisperer's notes and of hcGUI's switch are
        watched (Watch): until a dictation is noted or voice is switched in any window, and VOICE_WATCH at most (with
        voice off: `pause`), so a window that closes is seen by then. While they cannot be watched: `pause`.
        The label of a dictation is so set a twentieth of a second sooner at best: enter may follow the words
        at once (Auto-Submit)."""
        if self.watch is None or self.watch.wait(max(pause, VOICE_WATCH)) is None:
            self.stopped.wait(pause)

    def stop(self) -> None:
        self.stopped.set()

    def on(self) -> bool:
        return read_voice_on(self.state) and voice_app()

    def ask(self) -> Optional[VoiceState]:
        """How OpenWhisperer is now; None when it cannot be used."""
        try:
            return self.app.state()
        except OSError:
            return None

    def show_sign(self) -> None:
        """How voice stands, for the sidebar (the window's file "voice"); written when it changed. A write that fails
        (a full disk) does not end the listener's look: the next one came a second later by the clock then, not with
        the next note, whose label was late. Tried again a second later, not at every look: where the window's folder
        is the shared one, what failed there wakes the listener (wait_note), and it came again at once, without end."""
        now = self.now
        sign = ("" if not self.on() else "no voice" if now is None else "listening" if now.recording
                else "muted" if now.muted else "speaking" if now.speaking else "voice")
        if sign != self.sign and time.monotonic() >= self.sign_at:
            try:
                write_atomic(self.win / "voice", sign + "\n")
            except OSError:
                self.sign_at = time.monotonic() + 1.0
                return
            self.sign = sign

    # hearing ---------------------------------------------------------------------------------------------------
    def listen(self) -> float:
        """One look for a new note, once a second also at how OpenWhisperer is. A new dictation marks the
        shown terminal."""
        if not self.on():
            was_on = bool(self.heard)
            self.now, self.heard, self.ask_at, self.away_told = None, 0.0, 0.0, False
            self.let_go()
            # l, off. Here too: `follow` may be held up by a machine that does not answer. Not once it has heard the
            # switch itself: this thread may come late (a label on a slow machine), after p read something (26 Dec)
            if was_on and self.was_on:
                self.hush()
            self.show_sign()
            return 1.0
        at, words = self.app.newest()
        new = 0 < self.heard < at
        self.heard = max(self.heard, at) or time.time()
        if not new and time.monotonic() < self.ask_at:
            return VOICE_NOTES
        self.ask_at = time.monotonic() + VOICE_ASKS
        # Before OpenWhisperer is asked: it may have typed the words already and say that nobody dictates, and the
        # follower would say the answer before over the new prompt while the label is set (review, 26 Dec)
        self.taking = new
        try:
            now = self.now = self.ask()
            if now is not None:
                self.away_told = False
                if new and time.time() - at < VOICE_FRESH:
                    before = self.said_ids()  # what was held back while somebody dictated is an old answer by now.
                    self.dictated(words, at, now)  # Ended after the label is set: enter may follow at once
                    self.hush(before)
            elif not self.away_told:
                self.notices.append((VOICE_AWAY, True))
                self.away_told = True
        finally:
            self.taking = False
        self.show_sign()
        return VOICE_NOTES

    def keyboard(self) -> str:
        """The pane with the keyboard, "" when another window or program is in front, or a popup is open."""
        for line in (tmux("list-clients", "-F", "#{client_flags} #{pane_id}") or "").splitlines():
            flags, _, pane = line.partition(" ")
            if "focused" in flags.split(","):
                return "" if popup_open(self.win) else pane
        return ""

    def here(self) -> bool:
        """Has this window the keyboard at all: in any of its panes, a popup or a question too?"""
        return any("focused" in line.partition(" ")[0].split(",")
                   for line in (tmux("list-clients", "-F", "#{client_flags} #{pane_id}") or "").splitlines())

    def in_front(self) -> Optional[str]:
        """Do words dictated now go to the shown terminal? "" when they are typed there, the sidebar's or the tab bar's
        pane when it is to pass them on, None when not: another window, a popup, the right pane or its header, or an
        open question or text field of hcGUI's own."""
        pane = self.keyboard()
        if not pane:
            return None
        if pane == pane_id("view", self.win):
            return ""
        for name in ("side", "tabs"):
            if pane == pane_id(name, self.win):
                return None if (self.win / f"question.{name}").exists() else pane
        return None

    def typed_into(self, now: VoiceState) -> Tuple[Optional[str], bool]:
        """in_front, for words that are typed now, and whether it was waited for. OpenWhisperer types into the app the key was pressed in, or the one
        chosen as App Focus, and brings it to the front first (it takes 0.25 s): Ghostty, or the words go elsewhere, also
        while this window is the one in front (dictated into Notes, then a click here while it was transcribed: the next
        typed prompt would be answered aloud). It does not tell (`target`): App Focus, else what is in front now.
        Waited for only while this window has no keyboard at all and OpenWhisperer still types (`recording`): with the
        keyboard in the right pane, a popup or another window of Ghostty the words went there, and a click on the view
        within the second gave it the label (review, 26 Dec). A pane that came only after a wait gets a label that names
        the words (dictated): whatever went wrong here, no typed prompt meets it."""
        app = now.focus if now.target is None else now.target
        if app and "ghostty" not in app.lower():
            return None, False
        here, pane, waited = self.here(), self.in_front(), False
        for _ in range(20 if app else 0):
            if pane is not None or here or self.stopped.wait(0.05):
                break
            state = self.ask()
            if state is not None and not state.recording:  # typed by now: the keyboard that comes here did not get them
                break
            here, pane, waited = self.here(), self.in_front(), True
        return pane, waited

    def look(self, address: str) -> Optional[TurnLook]:
        """The terminal as hc has it now. None when it could not be asked; with the status "gone" when hc says that
        the terminal, or its machine, is no more."""
        try:
            return parse_turn(self.hc("get", address, "--json"))
        except subprocess.CalledProcessError as exc:
            return TurnLook("gone", 0, "", "", False) if error_kind(exc) in ("not_found", "machine_unknown") else None
        except (OSError, ValueError, subprocess.SubprocessError):
            return None

    def group_of(self, address: str) -> str:
        """The group this window shows the terminal at `address` in ("space:dev"), to say who speaks (voice_name): from
        the window's own snapshot. Not the file "group": all windows share it, and it holds what was picked last in any
        of them. A terminal that is in none of this window's tabs (opened from "needs you", under its server, or no
        snapshot yet): its machine's."""
        snap = read_snapshot(self.win) or {}
        if any(tab.get("address") == address for tab in [*snap.get("tabs", []), *snap.get("panes", [])]):
            return str(snap.get("group") or "")
        return "rig:" + machine_of(address)

    def recording(self) -> bool:
        """Does somebody dictate? As `listen` saw it last: until that changes, it has the new dictation in `asked`.
        Also while it takes one in (`taking`). Or as OpenWhisperer says now: what `listen` knows is up to a second old,
        and an answer taken in that second was dropped without a word (review, 26 Dec)."""
        if self.taking or self.now is not None and self.now.recording:
            return True
        now = self.ask()
        return now is not None and now.recording

    def dictated(self, words: str, at: float, now: VoiceState) -> None:
        """`words` (their note's name) are typed since `at`: the shown terminal, when Claude Code or Pi runs in it, gets
        the label for role.sh, or for Pi's extension. First of all, because enter follows at once when OpenWhisperer
        presses it. The time alone
        marks the next prompt, whatever the person changes in it; with the words' SHA-256 only that prompt counts: when
        it may be gone already, the label must never meet a later, typed one."""
        shown, (pane, waited) = current_target(self.win), self.typed_into(now)
        if not shown or pane is None:
            return
        when = str(int(time.time()))
        exact = f"{when}-{words}"
        first = now.submits or waited  # the words are named from the start
        with self.marking:  # until it is in `asked`: `answer` takes a late label off only when no newer one is there
            if not self.label(shown, exact if first else when):
                return
            look = self.look(shown)
            if look is None or not look.app or look.status == "blocked":  # an answer to its question is no new
                self.label(shown, "")  # prompt: role.sh would not run, and the label would wait for a typed one
                before = self.asked.get(shown)
                kept = sent_last(before)
                if kept is not None and kept is not before:
                    # What waited there with a label has none any more, and no prompt took it: a look would take its
                    # prompt for sent. The one before it whose prompt was sent is waited for again
                    self.asked[shown] = kept
                return
            sent = look.status == "working" and look.at >= at
            late = time.time() - at > (VOICE_SOON if look.status == "working" else VOICE_QUICK)
            # Not when the label is gone already: a prompt took it, and a new one would wait for the same words, typed
            named = first or look.marked and (late or sent)
            if named and not first:
                self.label(shown, exact)
            before = self.asked.get(shown)
            if before is not None and before.sent:
                before.before = None  # its prompt was sent after all that was waited for before it
            self.read_out.pop(shown, None)  # the answer to this prompt is a new one, also when it reads the same
            # Pi in front without a status (its editor for a prompt is open): it may work. herdr-core counted that
            # run's turn when the editor opened: when Pi reports its end on the way back, no other one comes
            hidden = look.app == PI_AGENT and not look.status
            busy = look.status == "working" and not sent or hidden
            # A turn somebody else speaks for ended while these words were dictated, and nothing is fetched then: its
            # end counts as one still to come, where the mark on the agent's side is used up (not_ours)
            kept = sent_last(before)
            missed = kept is not None and kept.theirs and look.turn != kept.turn
            self.asked[shown] = Asked(shown, look.turn - (hidden or missed), busy, time.monotonic(), words, at, pane,
                                      before, now.submits, group=self.group_of(shown), exact=named, app=look.app,
                                      sent=not look.marked)  # the label is gone already: a prompt took it

    def label(self, address: str, value: str) -> bool:
        try:
            self.hc("label", address, f"{VOICE_LABEL}={value}")
        except (OSError, subprocess.SubprocessError):
            return False
        return True

    def forget(self, asked: Asked) -> None:
        """Wait no more for `asked`, unless a new dictation has taken its place."""
        if self.asked.get(asked.address) is asked:
            self.asked.pop(asked.address, None)

    def back(self, asked: Asked) -> None:
        """The label `asked` waited with is off the terminal, and no prompt took it: the one that comes is a typed one.
        While `asked` is the one waited for there: the newest before it whose prompt was sent is waited for again
        (sent_last); when none is known to be, the one just before it, whose prompt may have been sent since the last
        look. Under the lock `marking`."""
        if self.asked.get(asked.address) is asked:
            kept = sent_last(asked.before) or asked.before
            if kept is None:
                self.asked.pop(asked.address, None)
            else:
                self.asked[asked.address] = kept

    def taken(self, asked: Asked) -> bool:
        """Is OpenWhisperer's note of the words gone before it removes it itself? It could not type them, or its own
        hook, on this Mac, has the prompt (not_dictated tells which). Not asked again of an entry that is theirs."""
        return bool(asked.words) and not asked.theirs and time.time() - asked.at < VOICE_KEPT \
            and not self.app.noted(asked.words)

    def not_dictated(self, asked: Asked, gone: bool = False) -> None:
        """Nothing of the words is in a prompt of the terminal: all as before them, and the label comes off.
        Unless the next dictation to the same terminal has taken its place meanwhile: the label there is that one's,
        set by `listen` while this thread asked hc, and stays. So the terminal is asked first, and the entry and the
        label are changed under the lock `listen` sets a label and puts its entry in with.
        Or the label is gone: the prompt was sent, hcGUI's side on the agent has marked its answer as asked for, and
        somebody else speaks it (`gone`: OpenWhisperer's note of the words is gone, its own hook has the prompt). Then
        the entry stays, as theirs: its turn is followed to the end, and nothing of it is said (not_ours). Claude
        Code runs role.sh beside that hook: the label may come off a moment after the note, so it is looked for
        until VOICE_HOOK is over: by the clock, and once more at least. A machine that answers slowly is not asked five
        more times: this thread says every other answer too. What was waited for before it is waited for no more: the
        end that comes is the end of this prompt's turn too."""
        look = self.look(asked.address)
        until = time.monotonic() + VOICE_HOOK
        for _ in range(round(VOICE_HOOK / 0.1) if gone and asked.app == CLAUDE_AGENT else 0):
            if look is None or not look.marked or self.asked.get(asked.address) is not asked \
                    or time.monotonic() >= until or self.stopped.wait(0.1):
                break
            look = self.look(asked.address)
        with self.marking:
            now = self.asked.get(asked.address)
            if now is not None and now is not asked:
                return
            if now is asked and (asked.sent or look is not None and not look.marked):
                asked.sent, asked.theirs, asked.before, asked.held = True, True, None, None
                return
            self.back(asked)
            if look is None or look.marked:
                self.label(asked.address, "")

    def let_go(self) -> None:
        """Voice is off: no answer is waited for any more. But for the turns somebody else speaks for: they are followed
        to their end, where the mark on the agent's side is used up (not_ours), or the answer were read aloud at some
        later end, with voice on again."""
        with self.marking:
            for address, asked in list(self.asked.items()):
                kept = sent_last(asked)
                if kept is None or not kept.theirs:
                    self.asked.pop(address, None)
                elif kept is not asked:
                    self.asked[address] = kept

    def settle(self, asked: Asked) -> None:
        """Dictated with the keyboard in the sidebar or the tab bar: once the words went on to the terminal
        (note_words) all is well. When they did not (a short one, such as "OK", counts as keys) and the terminal gets
        the keyboard, or VOICE_TYPED later, the label comes off: what is typed there next is no dictation."""
        try:
            passed = float(read_text(self.win / "voice.words") or 0) >= asked.at
        except ValueError:
            passed = False
        if passed:
            asked.pane = ""
        elif time.monotonic() - asked.since > VOICE_TYPED or self.keyboard() == pane_id("view", self.win):
            asked.pane = ""
            look = self.look(asked.address)
            if look is None or look.marked:  # else its prompt was sent
                self.not_dictated(asked)

    # speaking --------------------------------------------------------------------------------------------------
    def follow(self) -> float:
        """One look at each terminal whose answer is waited for, shown or not."""
        on, was_on = read_voice_on(self.state), self.was_on
        self.was_on = on
        if was_on and not on:  # l; `listen` hears it too
            self.let_go()
        if was_on != on:  # on: what p read while voice was off ends. Here, before p is looked for: `listen` hears the
            self.hush()  # switch up to a second later, and ended what p read after it (review, 26 Dec)
        for one in list(self.asked.values()):
            if one.pane:
                self.settle(one)
            elif self.taken(one):
                self.not_dictated(one, True)  # OpenWhisperer could not type it, or its own hook has the prompt
        wanted = self.win / "voice.say"
        if wanted.exists():  # say_again
            address = read_text(wanted) or current_target(self.win)
            wanted.unlink()
            self.again(address)
        entries = list(self.asked.values())
        # Somebody dictates: what has ended waits, with no look at its machine, and comes when the dictation is over.
        # Those first, in the order they ended; then who was looked at longest ago.
        recording = any(asked.ended for asked in entries) and self.recording()
        for asked in sorted(entries, key=lambda one: (not one.ended, one.ended_at, one.look_at)):
            if self.asked.get(asked.address) is not asked:  # one a step above took out
                continue
            if asked.ended and recording:
                asked.look_at = 0.0  # at once then
                continue
            now = time.monotonic()
            if now < asked.look_at:
                continue
            self.follow_one(asked, now)
            took = time.monotonic() - now
            asked.look_at = now + took + VOICE_LOOK
            if took > VOICE_LOOK:  # long enough for one step: p, l and the others come first again
                if took > VOICE_SLOW and asked.silent:
                    # Its machine does not answer: not the same wait for each terminal there, in this step and in the
                    # next. All of them later, and soon enough to say an answer that is there by then (VOICE_STALE).
                    # A machine that answers slowly is asked as any other: its answers would only come later still
                    for other in entries:
                        if machine_of(other.address) == machine_of(asked.address):
                            other.look_at = now + took + min(2 * took, VOICE_AGAIN)
                break
        return 0.25

    def follow_one(self, asked: Asked, now: float) -> None:
        """One look at the terminal of `asked`: has the turn of its dictated prompt ended?"""
        began = time.time()
        look = self.look(asked.address)
        asked.silent = look is None
        if look is not None and look.status == "gone":  # ended before its answer
            self.forget(asked)
            return
        if look is None or not look.status and not asked.ended and (look.turn == asked.turn or unknown(look, asked)):
            # Its machine does not answer; or the terminal ended and is still listed, without a status; or Pi's editor
            # for a prompt is open (ctrl+g): Pi takes its status back, and what herdr-core counts then is no end of
            # its run. Pi says what it does when the editor is closed. Not for ever
            if now - max(asked.seen, asked.since) > VOICE_LASTS:
                self.forget(asked)
            return
        if look.app != asked.app and (look.status == "working" or not asked.ended):
            # Another program runs there now, or the shell again: what ends there is no answer to that prompt, and the
            # note still names the one that has gone (Claude Code quit, Pi ended a turn there: Claude Code's line was
            # read as Pi's; quit while it worked: half an answer). An answer that had ended, and waits for a dictation
            # to end, is still said. A label nobody took comes off: the next program's first typed prompt would be
            # answered aloud. Not the label of a dictation that `listen` is setting right now.
            with self.marking:
                if self.asked.get(asked.address) is asked:
                    self.asked.pop(asked.address, None)
                    if look.marked:
                        self.label(asked.address, "")
            return
        asked.seen = now
        asked.sent = asked.sent or not look.marked  # only a prompt takes the label of the one that is waited for
        if look.status == "working":  # also when its last answer was not said yet: too late for that one
            asked.turn, asked.ended, asked.tries, asked.held = look.turn if asked.ended else asked.turn, False, 0, None
            asked.going = began
            return
        if not asked.ended and look.turn == asked.turn:
            asked.going = began
            if look.marked and now - asked.since > VOICE_LASTS:
                self.forget(asked)  # never sent: dictated into nothing, or deleted
            return
        if not asked.ended:
            asked.ended, asked.ended_at = True, look.at or time.time()
        if not self.recording():  # somebody dictates: it would be said after the new prompt. After the dictation (follow)
            self.answer(asked, look)

    def read(self, address: str, how: str, app: str = CLAUDE_AGENT) -> Tuple[Optional[int], str]:
        """VOICE_SCRIPT on the terminal's machine, for Pi (`app`) VOICE_SCRIPT_PI: (exit code, the answer); None when
        the machine did not answer."""
        script = VOICE_SCRIPT_PI if app == PI_AGENT else VOICE_SCRIPT
        args = [*exec_args(machine_of(address), script), "voice", address.rsplit("/", 1)[-1], how]
        try:
            code, out, _, timed_out = exec_result(self.hc(*args, timeout=15.0))
        except (OSError, ValueError, subprocess.SubprocessError):
            return None, ""
        return (None if timed_out else code), out

    def not_ours(self, asked: Asked, look: TurnLook) -> None:
        """A turn ended, or waits, whose answer somebody else speaks: nothing of it is said, a question neither, and
        nothing told. At its end the mark hcGUI's side on the agent set for it is used up ("drop"). Else it waited
        there for the next end with a dictated prompt not sent yet: its own, when the next prompt was dictated while
        the agent worked, or that of a turn nobody sent, days later (another agent's message, a task that ended), and
        the answer was said a second time. A question is no end; and Pi's extension writes its note when the run is
        over (6: not yet). Then on to the next end, as theirs."""
        code: Optional[int] = 6
        if look.status != "blocked":
            code, _ = self.read(asked.address, "drop", asked.app)
            asked.silent = code is None
            asked.tries += 1
            if code is None and asked.tries < VOICE_TRIES:
                return  # its machine was slow: once more
        if code not in (None, 6):
            if asked.theirs:
                self.forget(asked)
                return
            asked.before = None  # the prompt that is waited for now: dictated meanwhile, and not sent yet
        asked.turn, asked.busy, asked.ended, asked.tries = look.turn, asked.busy and look.status == "blocked", False, 0

    def answer(self, asked: Asked, look: TurnLook) -> None:
        """The turn of the terminal dictated into ended: say its answer, or what it waits for. Not when the prompt
        sent last there is one somebody else speaks for (sent_last, not_ours)."""
        waits = look.status == "blocked"
        if not asked.pane and self.taken(asked):
            # Its note went since `follow` looked for it, while the terminal was asked (a machine that answers slowly,
            # other terminals looked at first). With its label gone too, its own hook has the prompt after all: the
            # end comes once more, as theirs
            self.not_dictated(asked, True)
            return
        mine = sent_last(asked)
        if mine is not None and mine.theirs:
            self.not_ours(asked, look)
            return
        code: Optional[int]
        if asked.held is not None and not waits:
            code, text = 0, asked.held  # fetched before, and kept while somebody dictated
        else:
            code, text = self.read(asked.address, "look" if waits else "take", asked.app)
            asked.silent = code is None
        asked.tries += 1
        if not waits and code in (0, 3, 4):
            # The mark on the agent's side is used up, or there is none: nothing before counts. Also when the answer is
            # kept: with the next words not typed, the one that keeps it is waited for again, not one before it (back)
            asked.before = None
        if code == 0 and (self.recording() or self.asked.get(asked.address) is not asked):
            # The key went down while it was fetched, or the next prompt to this agent is dictated already: not said
            # now. Kept: "take" gives it only once, and that prompt may come to nothing (not_dictated)
            asked.held = None if waits else text
            return
        asked.held = None
        none, late_or_none = ((VOICE_NO_EXTENSION, VOICE_LATE_OR_NO_EXTENSION) if asked.app == PI_AGENT
                              else (VOICE_NO_HOOK, VOICE_LATE_OR_NONE))
        # Not said: old. Since when it has its status is the time of the terminal's machine, whose clock may be
        # behind this Mac's: every answer from there would count as old. So it is old only when this Mac's own clock
        # says so too: by the last look that did not show the end, or by when the words were typed.
        skip = bool(look.at) and time.time() - max(look.at, asked.going or asked.at) > VOICE_STALE
        voice = voice_of(look.role, look.speaker, self.state)
        if code == 0 and waits and not skip:
            said = ("It waits for you. " + whole(speakable(look.message))).strip()
            if self.say(self.named(asked, look, said), voice=voice, bare=said, who=self.name_of(asked, look)) is None:
                return  # the key went down after the look above: once more after the dictation
        elif code == 0 and not waits:
            read = self.read_out.pop(asked.address, None) == text  # p read it aloud already: not a second time. But
            # that it failed since then is news. Pi's note holds the error's own words when the answer to that prompt
            # failed: with the line asked for it had its answer, and what failed came after it in the same run (another
            # agent's message, a prompt sent before it)
            failed = look.status == "error" and not (asked.app == PI_AGENT and has_line(text))
            if not skip and (not read or failed):
                said = VOICE_FAILED if failed else spoken_line(text)
                if self.say(self.named(asked, look, said), voice=voice, bare=said,
                            who=self.name_of(asked, look)) is None:
                    asked.held = text  # the key went down after the look above: "take" gives the text only once
                    return
            if not look.marked:
                self.forget(asked)
                return  # else: the next prompt is dictated already, and not sent yet
        elif code == 6 and asked.app == PI_AGENT:
            # Pi's extension leaves the answer before Pi reports the end of a run: what ended was not the dictated
            # prompt's run (the prompt came too late for it, and starts the next). On to the next end
            pass
        elif code in (None, 6) and asked.tries < VOICE_TRIES:
            return  # not written yet, or the machine was slow: once more
        elif code != 0 and not look.marked:  # sent, and not to be read aloud: typed after all, or nothing to read
            self.forget(asked)
            return
        elif code in (3, 4) and asked.submits and not asked.busy:
            # role.sh ran before the label was there (3: it leaves no note for a terminal's first prompt; or it does not
            # run there), and the label waits: off, or the same words typed later would count
            self.tell(asked, look, VOICE_LATE if code == 4 else late_or_none)
            with self.marking:  # not the label of a dictation that `listen` is setting right now
                if self.asked.get(asked.address) is asked:
                    self.label(asked.address, "")
            self.forget(asked)
            return
        elif code == 3 and not asked.busy and not asked.told:
            # No note of role.sh: it does not run there. Or, for a terminal's first dictation, it saw no label: only a
            # label that names the words can have come after the prompt.
            asked.told = True
            self.tell(asked, look, late_or_none if asked.exact else none)
        # What ended was another turn, or a part of this one: on to the next end. The turn before goes on after a question.
        asked.turn, asked.busy, asked.ended, asked.tries = look.turn, asked.busy and waits, False, 0
        # A question counts for each one waited for before it too. One of them is waited for again when these words are
        # not typed, or when the answer to the question is dictated (back, dictated): with its turn count from before
        # the question it said the question a second time. After an end they keep their count: the one that is back
        # fetches again what could not be fetched here
        earlier = asked.before if waits else None
        while earlier is not None:
            earlier.turn, earlier.ended, earlier.tries, earlier.held = look.turn, False, 0, None
            earlier = earlier.before

    def name_of(self, asked: Asked, look: TurnLook) -> str:
        """What the voice calls the terminal of `asked`: voice_name, else VOICE_OTHER. It goes with each of its texts
        (OpenWhisperer.play's `who`), also when it is not said."""
        return voice_name(asked.address, look.name, asked.group, read_names(self.state)) or VOICE_OTHER

    def who(self, asked: Asked, look: TurnLook) -> str:
        """What to call the terminal of `asked` when it is not the shown one; "" when it is."""
        return "" if current_target(self.win) == asked.address else self.name_of(asked, look)

    def named(self, asked: Asked, look: TurnLook, text: str) -> str:
        """`text` as it is said: from a terminal that is not the shown one, with who speaks first. As a sentence of
        its own, on its own line: OpenWhisperer judges the language of each sentence again and leaves out one it has no
        voice for, so a name it takes for another language took the answer's first sentence with it (review, 26 Dec)."""
        who = self.who(asked, look) if text else ""
        return f"From {who}.\n{text}" if who else text

    def tell(self, asked: Asked, look: TurnLook, text: str) -> None:
        """A notice about the terminal of `asked`, with its name when it is not the shown one: "there" would read as
        the shown one's machine."""
        who = self.who(asked, look)
        self.notices.append((f"{who}: {text}" if who else text, True))

    def again(self, address: str) -> None:
        """p, "Read aloud": what the agent at `address` answered last, to a typed or a dictated prompt, in place of
        what this window had said. First what runs there now: the note of an agent that has gone is not this one's
        answer (Claude Code quit, Pi or the shell in its terminal: Claude Code's old answer was read). When the machine
        does not say, by what this window's list has there."""
        if not address:
            self.notices.append(("nothing shown", False))
            return
        look = self.look(address)
        if look is not None and not look.app:
            self.notices.append((VOICE_NO_AGENT, False))
            return
        listed = (tab_of(read_snapshot(self.win), address) or {}).get("agent")
        code, text = self.read(address, "again", look.app if look else PI_AGENT if listed == PI_AGENT else CLAUDE_AGENT)
        said = spoken_line(text) if code == 0 else ""
        if not said:
            self.notices.append(("nothing to read aloud: with voice on, dictate a prompt there first" if code in (3, 5)
                                 else "its last answer could not be read", False))
            return
        name = voice_name(address, look.name if look else "", self.group_of(address), read_names(self.state))
        if self.say(said, wanted=True, voice=voice_of(look.role, look.speaker, self.state) if look else "",
                    who=name or VOICE_OTHER):
            self.read_out[address] = text

    def say(self, text: str, wanted: bool = False, voice: str = "", bare: str = "",
            who: str = "") -> Optional[bool]:
        """Have `text` said in `voice` (voice_of), after what is still to be said: OpenWhisperer keeps the order, also
        between its windows and other programs. `wanted`: a person asked for it (p): in place of what this window had
        said, and what of it still waited, and told why when nothing is heard. `bare`: the same without who speaks,
        said when OpenWhisperer refuses `text`: it judges the language of the whole text, and a name in a language it
        has no voice for can tip a short line. `who`: the name that goes with it, said or not (OpenWhisperer.play).
        True when OpenWhisperer took it, None when somebody dictates: to be said after that."""
        if not text:
            return False
        if wanted:
            self.hush()
        now = self.ask()  # also: is it OpenWhisperer that answers there?
        if now is not None and now.recording and not wanted:
            return None  # OpenWhisperer would hold the text and start it when the key is let go
        if now is not None and now.muted and not wanted:
            return False
        if now is not None and not now.speaking:
            self.said_ids()  # it says nothing and nothing waits there: nothing of this window's is left to end
        try:
            if now is None:
                raise OSError(VOICE_AWAY)
            try:
                spoken = self.app.play(text[:VOICE_MAX], voice, who)
            except OSError as exc:
                if bare in ("", text) or str(exc) in (VOICE_AWAY, VOICE_MUTED):
                    raise
                spoken = self.app.play(bare[:VOICE_MAX], voice, who)
        except OSError as exc:
            if wanted or not self.mute_told:
                self.notices.append((str(exc), True))
            self.mute_told = self.mute_told or not wanted
            return False
        self.mute_told = False
        if spoken:
            self.spoken.append(spoken)
        return True

    def said_ids(self) -> List[str]:
        """What this window had said, by OpenWhisperer's ids, taken out of `spoken`: by `listen` or by `follow`, each id
        by one of them."""
        ids: List[str] = []
        while True:
            try:
                ids.append(self.spoken.popleft())
            except IndexError:
                return ids

    def hush(self, ids: Optional[List[str]] = None) -> None:
        """End what this window had said (`ids`: these, taken out before), where it still sounds or waits (one that is
        over costs a call that changes nothing); never another program's words. The last first: when the text that
        sounds is ended, OpenWhisperer starts the next one. A stop that fails is the last: it does not answer, and each
        further one would wait for it again. What was not ended is kept for the next time."""
        ids = self.said_ids() if ids is None else ids
        if ids and self.ask() is None:  # OpenWhisperer may have gone, and another program has its port: no stop
            self.spoken.extendleft(reversed(ids))  # goes there. Or it was slow to answer, once: kept
            return
        for at in range(len(ids) - 1, -1, -1):
            try:
                self.app.stop(ids[at])
            except OSError:
                self.spoken.extendleft(reversed(ids[:at + 1]))  # before what was said since, in their order
                return


def say_again(win: Path = WINDOW, address: str = "") -> str:
    """Ask the window's Voice (the tab bar's program) to read the last answer of the agent at `address` aloud ("": the
    shown one); what to tell instead, "" when asked."""
    if not voice_app():
        return VOICE_NONE
    write_atomic(win / "voice.say", address + "\n")
    return ""


class Engine:
    """Polls `hc ls` / `hc get` and keeps the current group, last.json and the tab snapshot (tabs.json) in step
    with the data and the shown target. Nothing here draws."""

    def __init__(self, state: Path = STATE, win: Path = WINDOW) -> None:
        self.state = state
        self.win = win
        self.terms: List[Term] = []
        self.gone_since: Dict[str, float] = {}  # a server left out of `hc ls`: when it last answered (left_out)
        self.machines: List[Machine] = []  # from `hc machine ls`: servers without terminals show too
        self.infos: Dict[str, Info] = {}  # per address, from `hc get`
        self.info_time = 0.0  # when all of them were last fetched
        self.error = ""  # the last `hc ls` failure
        self.version = 0
        self.lock = threading.Lock()  # terms, infos, error, version
        self.refreshing = threading.Lock()  # one refresh at a time, so an older answer never replaces a newer one
        self.listed_from = float("-inf")  # when the listing that `terms` came from began (time.monotonic)
        self.loaded = threading.Event()
        self.wake = threading.Event()
        self.stopped = threading.Event()  # stop(): the tab bar's engine when a sidebar has come (back)
        self.full_due = False
        self.cache: Tuple[Tuple[int, int, bool], List[Group], List[Group]] = ((-1, -1, False), [], [])
        self.cur = read_text(state / "group")  # current group key
        self.started = time.monotonic()
        self.home_seen = False  # was a terminal of the home server listed since the start (home_awaited)?
        self.cur_listed = False  # was the current group listed since the start (home_awaited)?
        self.open_due = False  # begin had to show a terminal and could not yet: sync does, once
        self.last = read_last(state)
        self.written: Tuple[object, ...] = ()  # what the last snapshot was written for (sync)
        self.written_at = 0.0
        self.seen: Tuple[str, str] = ("", "")  # (shown address, key of its group) at the last sync
        self.unlisted = ""  # the shown address when the last sync found it in no listing ("": listed, or none shown)
        self.names: Dict[str, str] = {}  # names.json as groups() last read it
        self.title = NO_TITLE  # the window title for the shown terminal, at the last sync
        self.title_written: Tuple[str, str] = ("", "")  # (address, title) last written to the file "title"
        self.rigs_all: List[Group] = []  # every server, also while the section is hidden ("needs you" lists them)
        self.seen_turns: Dict[str, int] = {}  # seen.json (needs_you), read again when the file changed
        self.seen_stamp = -1
        self.shown_since: Tuple[Optional[str], float] = (None, 0.0)  # the shown terminal, since when (look)
        # The extras (the sidebar only, extras_forever): the keychain check, the dev servers and the 5-hour usage,
        # with when they were last asked (None: not yet), and r asking for all of them at once.
        # They belong to one home machine (extras_home): when another machine becomes home, all start over. Not run
        # before a listing came back (listed): a failed first `hc ls` says nothing about which machine is home.
        self.keychain = "unknown"
        self.keychain_at: Optional[float] = None
        self.keychain_fails = 0  # failed checks in a row (keychain_due waits longer after each)
        self.devs: List[DevServer] = []
        self.devs_at: Optional[float] = None
        self.limits: Dict[str, float] = {}  # agents that say their usage is up: address -> until when (limit_end)
        self.limits_read: Dict[str, Tuple[str, int]] = {}  # address -> its status and turn when it was read last
        self.usage: List[Usage] = []  # empty: nothing drawn (not set up, not asked yet, or the check failed)
        self.usage_at: Optional[float] = None
        self.usage_fails = 0  # failed checks in a row (usage_due waits longer after each)
        self.extras_home: Optional[str] = None
        self.listed = False
        self.keychain_asked = False  # r
        self.devs_asked = False  # r, or the dev servers shown again
        self.usage_asked = False  # r
        self.extras_wake = threading.Event()

    def refresh_once(self, full: bool = False, also: Sequence[str] = ()) -> None:
        """`hc ls`, `hc machine ls`, then `hc get` for the terminals that are new (all of them when `full` or every
        INFO_SECONDS, plus `also`), on every machine and whatever they run: a child that ends with its parent is
        named before the parent is ended (ending), also on another server. The shown terminal and the shell right
        of it are asked every time: the line below the tabs follows a `cd` there (active_folder). A failed get
        keeps what was known; a new terminal then stays on the folder rules until the next full round. A failed
        machine list keeps the last one, without a word: the terminals are what matters. A failed `hc ls` keeps
        the terminals and asks for none of them: a `full` round is then due again (full_due), or the label just set
        (m, a role) would not be read until INFO_SECONDS were over."""
        with self.refreshing:
            began = time.monotonic()
            try:
                terms: Optional[List[Term]] = parse(run_hc("ls", "--json"))
                error = ""
            except Exception as exc:  # noqa: BLE001 - shown as one red line
                terms, error = None, describe_error(exc)
            try:
                machines: Optional[List[Machine]] = parse_machines(run_hc("machine", "ls", "--json"))
            except Exception:  # noqa: BLE001
                machines = None
            with self.lock:
                infos = dict(self.infos)
            if terms is not None:
                kept, silent = self.left_out(terms, machines)
                terms = terms + kept
                home = home_machine(terms, self.first(machines))
                # every terminal, whatever it runs: its parent (what ends with a terminal: ending), its account,
                # the program in front and, on the home machine, its space
                shown = current_target(self.win)
                in_view = {shown} | {a for a, i in infos.items()
                                     if shown and i.pane == RIGHT_PANE and i.parent == shown}
                wanted = [t.address for t in terms]
                now = time.monotonic()
                full = full or now - self.info_time >= INFO_SECONDS
                fetch = [a for a in wanted if (full or a not in infos or a in also or a in in_view)
                         and machine_of(a) not in silent]
                for address, info in fetch_infos(fetch).items():
                    old = infos.get(address, Info())
                    info = old if info is None else info if info.folder else replace(info, folder=old.folder)
                    # off the home machine no space (the spaces are the home machine's), and the start only of a
                    # shell of the right pane; the parent is kept there too: its end ends this terminal (ending)
                    infos[address] = info if machine_of(address) == home else Info(
                        account=info.account, foreground=info.foreground, pane=info.pane,
                        parent=info.parent, dies=info.dies,
                        created=info.created if info.pane else 0, role=info.role, folder=info.folder,
                        since=info.since)
                infos = {a: infos[a] for a in wanted if a in infos}
                self.read_limits(terms, infos, silent, full)
                if full:
                    self.info_time = now
                self.home_seen = self.home_seen or home != LOCAL
            with self.lock:
                if terms is not None:
                    self.terms, self.infos, self.listed, self.listed_from = terms, infos, True, began
                elif full:
                    self.full_due = True  # nothing was listed, so no label was read: the next round that works does
                if machines is not None:
                    self.machines = machines
                self.error = error
                self.version += 1
        self.loaded.set()

    def read_limits(self, terms: Sequence[Term], infos: Mapping[str, Info], silent: Collection[str],
                    full: bool) -> None:
        """What each Claude Code says of its limit (fetch_limits), to self.limits: when its status changed, and on every
        full round, as the notice can come a moment later and goes at the reset. A failed read keeps what was known, until
        the next full round. So does a screen without the notice, before the reset and while the agent has done nothing
        since: a menu or a dialog covers it. Not for a working one, which may have got usage meanwhile."""
        agents = {t.address: (t.status, t.turn) for t in with_foreground(terms, infos) if t.agent == CLAUDE_AGENT}
        now = time.time()
        found = fetch_limits({a: infos.get(a, Info()).since / 1000 or now for a, stamp in agents.items()
                              if (full or self.limits_read.get(a) != stamp) and machine_of(a) not in silent})
        limits = {a: end for a, end in self.limits.items() if a in agents}
        for a, end in found.items():
            same = self.limits_read.get(a) == agents[a]
            if end is None and not same:
                limits.pop(a, None)  # it has worked since: not known now
            elif end or end == 0 and not (same and agents[a][0] != "working" and limits.get(a, 0) > now):
                limits[a] = end
        with self.lock:
            self.limits = {a: end for a, end in limits.items() if end}
        self.limits_read = {a: stamp for a, stamp in agents.items() if a in found or self.limits_read.get(a) == stamp}

    def left_out(self, terms: Sequence[Term],
                 machines: Optional[Sequence[Machine]]) -> Tuple[List[Term], Set[str]]:
        """The terminals `hc ls` left out, and the servers among theirs that do not answer at all now. hc gives each
        machine 3 seconds and lists nothing of one that needs longer, without an error (herdr-core issue 698): its
        spaces would go, and with the home machine's the home itself would move to this Mac. So when a server had
        terminals and now has none, each is asked for (ask_terminal): one that runs stays, one that ended goes at
        once, one without an answer stays until GONE_SECONDS after the server's last answer. One terminal of each
        server first, the others only when that one got an answer: a silent server costs one wait of 5 seconds, not
        one per terminal. Nothing is kept of a server that `hc machine ls` no longer knows."""
        now = time.monotonic()
        with self.lock:
            last = list(self.terms)
            known = {m.name for m in (self.machines if machines is None else machines)}
        listed = {t.machine for t in terms}
        missing = [t for t in last if t.machine in known and t.machine != LOCAL and t.machine not in listed]
        self.gone_since = {t.machine: self.gone_since.get(t.machine, now) for t in missing}
        if not missing:
            return [], set()
        probes = {t.machine: t for t in reversed(missing)}
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(8, len(missing))) as pool:
            asked = dict(zip((t.address for t in probes.values()), pool.map(ask_terminal, probes.values())))
            silent = {t.machine for t in probes.values() if asked[t.address][0] is None}
            rest = [t for t in missing if t.address not in asked and t.machine not in silent]
            asked.update(zip((t.address for t in rest), pool.map(ask_terminal, rest)))
        answers = [asked.get(t.address, (None, t)) for t in missing]
        answered = time.monotonic()  # not `now`: a busy server's answers take their time
        self.gone_since.update({t.machine: answered for runs, t in answers if runs})
        return [t for runs, t in answers
                if runs or (runs is None and now - self.gone_since[t.machine] < GONE_SECONDS)], silent

    def refresh_forever(self) -> None:
        poke = self.win / "poke"
        while not self.stopped.is_set():
            seen = mtime(poke)  # read before the listing: a poke that arrives during it starts the next one
            with self.lock:
                full, self.full_due = self.full_due, False
            try:
                self.refresh_once(full)
            except Exception as exc:  # noqa: BLE001 - this thread must never end
                with self.lock:
                    self.error = describe_error(exc)
                    self.version += 1
                self.loaded.set()
            end = time.monotonic() + REFRESH_SECONDS
            while time.monotonic() < end and mtime(poke) == seen and not self.wake.is_set():
                self.wake.wait(0.2)
            self.wake.clear()
            if (self.win / "poke.full").exists():  # poke_engine(full=True)
                try:
                    (self.win / "poke.full").unlink()
                except OSError:
                    pass
                with self.lock:
                    self.full_due = True

    def list_soon(self, full: bool = False) -> None:
        """A listing now, by the refresh thread (`full`: it asks `hc get` again for every terminal), and no wait for
        it here. The thread that draws and reads the keys never lists by itself: a server that is listed and gives no
        answer holds a listing for many seconds, and a second one had to wait for the first."""
        if full:
            with self.lock:
                self.full_due = True
        self.wake.set()

    def servers_shown(self) -> bool:
        """Is the servers section shown (the shared file "servers", read each time: a few bytes, and another
        window may switch it)?"""
        return read_servers_shown(self.state)

    def groups(self) -> Tuple[List[Group], List[Group]]:
        """(spaces, servers), built again when the data, names.json or the servers switch changed (also in another
        window). While the servers section is hidden there are no servers: no row, no tab bar and no current group
        of one, and no agent of one in the list; a current group that was a server falls back (sync). Here what `hc
        get` knows meets what `hc ls` lists: a shell with Claude Code in front counts as Claude Code from here on
        (with_foreground), in every group, the snapshot and "needs you"; and one that cannot go on until its
        subscription's reset is marked so (at_limit)."""
        with self.lock:
            version, terms, infos, machines = self.version, self.terms, self.infos, self.machines
            now = time.time()
            used_up = subscriptions_up(self.usage, self.limits, infos, now)
            stopped = frozenset(a for a, end in self.limits.items() if end > now)
        shown = self.servers_shown()
        stamp = (version, mtime(self.state / "names.json"), mtime(self.state / "order.json"), shown, used_up, stopped)
        if self.cache[0] != stamp:
            self.names = read_names(self.state)
            terms = at_limit(with_foreground(terms, infos), infos, used_up, stopped)
            marks = account_marks(terms, infos, machines)
            spaces, rigs = build_groups(terms, first_machine(machines), infos, machines, self.names, marks,
                                        read_order(self.state))
            self.cache, self.rigs_all = (stamp, spaces, rigs if shown else []), rigs
        return self.cache[1], self.cache[2]

    def title_for(self, address: str) -> str:
        """The window title for `address` (shown_title), from every machine and terminal, so a hidden servers
        section changes nothing. names.json as groups() last read it."""
        with self.lock:
            terms, machines = self.terms, self.machines
        return shown_title(address, terms, machines, self.names)

    def server_names(self, group: Optional[Group]) -> Dict[str, str]:
        """machine -> server_name for the machines of `group` (for the snapshot)."""
        if group is None:
            return {}
        with self.lock:
            machines = self.machines
        return {m: server_name(m, machines, self.names) for m in {group.machine} | {t.machine for t in group.terms}}

    def all_terms(self) -> List[Term]:
        """Every listed terminal once (a home machine's terminal is in its space and in the home server's row)."""
        return list({t.address: t for g in self.everything() for t in g.terms}.values())

    def everything(self) -> List[Group]:
        spaces, rigs = self.groups()
        return spaces + rigs

    def find_group(self, key: str) -> Optional[Group]:
        return next((g for g in self.everything() if g.key == key), None)

    def group_of(self, address: str) -> Optional[Group]:
        return next((g for g in self.everything() if any(t.address == address for t in g.terms)), None)

    def set_current(self, key: str) -> None:
        if key != self.cur or read_text(self.state / "group") != key:
            self.cur = key
            write_atomic(self.state / "group", key + "\n")

    def home_awaited(self) -> bool:
        """A start (a new window, the sidebar brought back) while `hc ls` leaves the home server out: left_out knows
        none of its terminals yet, so its saved space looks gone. It keeps its place until GONE_SECONDS after the
        start, or until the server or that space was listed once."""
        first = self.first()
        with self.lock:
            waits = not self.home_seen and not self.cur_listed and any(m.name == first for m in self.machines)
        return waits and bool(self.cur) and time.monotonic() - self.started < GONE_SECONDS

    def holds(self, key: str, address: str) -> bool:
        """Does the group `key` (as drawn now) hold the terminal at `address`?"""
        group = self.find_group(key)
        return group is not None and any(t.address == address for t in group.terms)

    def listed_now(self, address: str) -> bool:
        """Is `address` in the listing groups() last built from (every terminal is in its machine's server row,
        also while the servers section is hidden)?"""
        return any(t.address == address for g in self.rigs_all for t in g.terms)

    def sync(self) -> None:
        """Keep the current group, last.json and the tab snapshot in step with the data and the shown target (the
        tab bar changes the target too).

        The current group is judged only against a listing: until `hc ls` has answered once, the one saved stays
        (with no terminal listed every space looks gone, and the fall-back took the first server, whose tabs then
        stayed above the shown terminal). A shown terminal that a listing left out (no answer yet, its machine away
        for a moment) takes the tabs back to its group once, when it is listed again; one that has ended never
        comes back, and the fall-back stands."""
        with self.lock:
            listed = self.listed  # before groups(): a listing that comes in meanwhile waits for the next sync
        spaces, rigs = self.groups()
        everything = spaces + rigs
        shown = current_target(self.win)
        holder = self.group_of(shown) if shown else None
        if holder:
            if self.seen == (shown, self.cur) and holder.key != self.cur:
                self.set_current(holder.key)  # the shown terminal changed space (label, folder): the tabs follow it
            elif self.unlisted == shown and holder.key != self.cur and not self.holds(self.cur, shown):
                self.set_current(holder.key)  # listed again after a listing without it: the tabs come back to it
            if self.last.get(holder.key) != shown:
                self.last = remember(holder.key, shown, self.state)
            # a home machine's terminal is in its space and in the home server's row: that row remembers it too
            current = self.find_group(self.cur) if holder.key != self.cur else None
            if current is not None and self.last.get(current.key) != shown and any(
                    t.address == shown for t in current.terms):
                self.last = remember(current.key, shown, self.state)
        self.seen = (shown, holder.key if holder else "")
        self.unlisted = shown if shown and not self.listed_now(shown) else ""
        self.look(shown)
        self.cur_listed = self.cur_listed or (listed and self.cur in [g.key for g in everything])
        if listed and everything and self.cur not in [g.key for g in everything] and not self.home_awaited():
            self.set_current(fallback_group(spaces, rigs, holder.key if holder else ""))
        self.title = self.title_for(shown)
        if (shown, self.title) != self.title_written:  # only on a change: view.sh reads it before each attach
            write_title(shown, self.title, self.win)
            self.title_written = (shown, self.title)
        # the data and names.json as groups() last built them (a rename counts), the shown terminal and its title
        stamp = (self.cache[0], self.cur, shown, self.title)
        now = time.time()
        if stamp != self.written or abs(now - self.written_at) > SNAPSHOT_BEAT:
            group = self.find_group(self.cur)
            with self.lock:
                infos = dict(self.infos)
            write_snapshot(group, self.win, servers=self.server_names(group), shown=shown, shown_title=self.title,
                           everything=self.all_terms(), infos=infos, names=self.names)
            self.written, self.written_at = stamp, now
        if self.open_due and (shown or self.find_group(self.cur)):
            self.open_due = False
            if not shown:
                self.show_group(self.cur)

    def seen_now(self) -> Dict[str, int]:
        """seen.json (shared by all windows: one person uses them all, a look in any window counts), read again only
        when the file changed."""
        stamp = mtime(self.state / "seen.json")
        if stamp != self.seen_stamp:
            self.seen_stamp, self.seen_turns = stamp, read_seen(self.state)
        return self.seen_turns

    def look(self, shown: str) -> None:
        """The shown terminal counts as looked at (mark_seen) once it was shown for LOOK_AFTER: Option+Space held
        down, or an arrow key in the tab bar, passes agents nobody can read. seen.json is written only when that
        changed it."""
        now = time.monotonic()
        if shown != self.shown_since[0]:
            self.shown_since = (shown, now)
        if now - self.shown_since[1] < LOOK_AFTER:
            return
        with self.lock:
            terms = self.terms
        seen = self.seen_now()
        after = mark_seen(seen, terms, shown) if terms else seen
        if after != seen:
            try:
                write_seen(after, self.state)
            except OSError:
                return
            self.seen_turns, self.seen_stamp = after, mtime(self.state / "seen.json")

    def needs(self, shown: str) -> List[Term]:
        """The "needs you" rows (needs_you) from every terminal, also of a hidden server, as the groups draw them
        (display name, account mark)."""
        return needs_you(self.known_terms(), self.seen_now(), shown)

    def known_terms(self) -> List[Term]:
        """Every terminal once, also of a hidden server, as the groups draw them."""
        self.groups()
        return list({t.address: t for g in self.cache[1] + self.rigs_all for t in g.terms}.values())

    def first(self, machines: Optional[Sequence[Machine]] = None) -> str:
        """The home machine's hc name (first_machine) from `machines`, else the last machine list."""
        if machines is None:
            with self.lock:
                machines = self.machines
        return first_machine(machines)

    def home(self) -> str:
        with self.lock:
            return home_machine(self.terms, first_machine(self.machines))

    def refresh_extras(self, now: float, runner: Runner = None) -> None:
        """The keychain check, the dev servers and the 5-hour usage, each when due (keychain_due, dev_due,
        usage_due) or asked for (r; the dev servers also when shown again), on the home machine (its core: `hc
        exec`). Not before a listing came back: only that says which machine is home. When another machine has
        become home (a server listed after a start without it), all are dropped and asked again at once: an answer
        of this Mac is never kept for a server. The dev servers only while their section is not hidden; the usage
        not with HCGUI_USAGE=0, and a failed usage check drops the lines (nothing drawn) until one works. Nor while
        the usage lines are hidden (u, the shared file "usagelines"): then no `hc exec` runs and the last lines are
        dropped, so lines shown again (in any window) are asked at once and nothing old is drawn meanwhile."""
        usage_on = usage_enabled() and read_usage_shown(self.state)
        with self.lock:
            if not self.listed:
                return
            home = home_machine(self.terms, first_machine(self.machines))
            if home != self.extras_home or not usage_on:
                self.usage, self.usage_at, self.usage_fails = [], None, 0
            if home != self.extras_home:
                self.extras_home = home
                self.keychain, self.keychain_at, self.keychain_fails = "unknown", None, 0
                self.devs, self.devs_at = [], None
            keychain_asked, self.keychain_asked = self.keychain_asked, False
            devs_asked, self.devs_asked = self.devs_asked, False
            usage_asked, self.usage_asked = self.usage_asked, False
            keychain, keychain_at, fails, devs_at = self.keychain, self.keychain_at, self.keychain_fails, self.devs_at
            usage_at, usage_fails = self.usage_at, self.usage_fails
        if keychain_enabled() and (keychain_asked or keychain_due(keychain_at, keychain, now, fails)):
            state = check_keychain(home, runner)
            with self.lock:  # home changed meanwhile: the next call drops this answer
                self.keychain, self.keychain_at = state, now
                self.keychain_fails = fails + 1 if state == "failed" else 0
        if read_devs_shown(self.state) and (devs_asked or dev_due(devs_at, now)):
            devs = fetch_dev_servers(home, runner)
            with self.lock:
                self.devs_at = now
                if devs is not None:
                    self.devs = devs
        if usage_on and (usage_asked or usage_due(usage_at, now, usage_fails)):
            usage = fetch_usage(home, runner)
            with self.lock:
                self.usage, self.usage_at = usage or [], now
                self.usage_fails = usage_fails + 1 if usage is None else 0

    def extras_forever(self) -> None:
        """The sidebar's thread for refresh_extras: apart from the listing, so a slow machine never holds it up."""
        while not self.stopped.is_set():
            try:
                self.refresh_extras(time.clock_gettime(STEADY_CLOCK))
            except Exception:  # noqa: BLE001 - this thread must never end
                log_error("extras", self.win)
            self.extras_wake.wait(1.0)
            self.extras_wake.clear()

    def show_group(self, key: str, address: str = "") -> bool:
        """Make `key` the current group and show `address`, else its remembered terminal, else its first tab (not
        the shell of a right pane). False when the group is gone or empty (nothing changes then)."""
        group = self.find_group(key)
        if not group or not group.terms:
            return False
        addresses = [t.address for t in group.terms]
        if address not in addresses:
            address = self.last.get(key, "")
        if address not in addresses:
            with self.lock:
                in_pane = right_children(group.terms, self.infos).values()
            address = next((a for a in addresses if a not in in_pane), addresses[0])
        self.set_current(key)
        show(address, self.win, self.title_for(address))
        self.sync()
        return True

    def show_needed(self, address: str) -> bool:
        """Show an agent in its group, or alone when no drawn group holds it (a server of a hidden section), and give
        it the keyboard. False when it has ended."""
        holder = self.group_of(address)
        if holder is not None:
            self.open_group(holder.key, address)
        elif any(t.address == address for g in self.rigs_all for t in g.terms):
            self.show_alone(address)
        else:
            return False
        return True

    def open_group(self, key: str, address: str = "", focus: bool = True) -> None:
        """show_group, then the keyboard to the view."""
        if self.show_group(key, address) and focus:
            focus_view(self.win)

    def show_alone(self, address: str) -> None:
        """Show a terminal that no drawn group holds (a server of a hidden section): the view shows it, the tab bar
        keeps its group."""
        show(address, self.win, self.title_for(address))
        self.sync()
        focus_view(self.win)

    def check_next(self) -> None:
        """Option+Space was pressed (the window's file "next", hcgui.tmux.conf): show the next agent that needs you
        (next_needed); when there is none, the tab bar says so, and tmux's line on top while the view is zoomed. The
        shown agent may be the only one that waits for an answer: it gets the keyboard."""
        try:
            (self.win / NEXT_FILE).unlink()
        except OSError:
            return
        with self.lock:
            listed = self.listed
        address = next_needed(self.known_terms(), self.seen_now(), current_target(self.win))
        if address and self.show_needed(address):
            return
        text = "no agent needs you" if listed else "the agents are not listed yet"
        shown = current_target(self.win)
        if any(t.address == shown and t.is_agent and t.status in NEEDS_ALWAYS for t in self.known_terms()):
            text = "no other agent needs you"
            focus_view(self.win)
        ask_notice(text, self.win, bad=False)
        tmux("if-shell", "-F", "#{window_zoomed_flag}", f"display-message -d 2000 '{text}'")

    def begin(self, autoopen: bool) -> None:
        """A start, once the first listing is in (at most 8 s): pick the current group and show its terminal. A view
        that already shows a terminal (the sidebar came back, the tab bar took over) keeps it, and that terminal's
        group becomes the current one; also when the listing left it out (`hc ls` failed, its machine away for a
        moment): sync gives the tabs its group once it is listed. The saved group is given up only for a listing
        (sync). With HCGUI_AUTOOPEN=0 nothing is shown, and a target an earlier run left behind (not on screen) is
        cleared, so nothing carries the marker."""
        self.loaded.wait(timeout=8.0)
        if self.stopped.is_set():
            return
        attached = bool(current_target(self.win)) and bool(attach_pid(self.win))
        if not autoopen and current_target(self.win) and not attached:
            write_atomic(self.win / "target", "\n")
        with self.lock:
            listed = self.listed
        spaces, rigs = self.groups()
        shown = current_target(self.win)
        holder = self.group_of(shown) if shown else None
        if attached and holder is not None:
            self.set_current(holder.key)
        elif listed and (spaces or rigs) and self.cur not in [g.key for g in spaces + rigs] \
                and not self.home_awaited():  # none saved, or gone
            self.set_current(fallback_group(spaces, rigs, holder.key if holder else ""))
        self.sync()
        if autoopen and self.cur and not attached:
            # show only: the keyboard stays where it is. Not there yet (the server away): once it is, or another is
            self.open_due = not self.show_group(self.cur) and (not listed or self.home_awaited())

    def drive(self, autoopen: bool, beat: float = ENGINE_BEAT) -> None:
        """The tab bar's engine thread: a start (begin), then a sync every `beat` seconds until stop(). It never
        ends on an error: the tab bar would then wait for a snapshot that never comes."""
        try:
            self.begin(autoopen)
        except Exception:  # noqa: BLE001
            log_error("tab engine", self.win)
        while not self.stopped.is_set():
            try:
                self.check_next()
                self.sync()
            except Exception:  # noqa: BLE001
                log_error("tab engine", self.win)
            self.stopped.wait(beat)

    def stop(self) -> None:
        self.stopped.set()
        self.wake.set()


# ---------------------------------------------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------------------------------------------
@dataclass
class Sections:
    """What the sidebar draws now: the groups, the switches of the servers and agents sections, the "needs you"
    rows and the dev servers (empty while hidden or none). items() and plan() keep the two in one order."""

    spaces: List[Group]
    rigs: List[Group]
    servers: bool = False
    needs: List[Term] = field(default_factory=list)
    devs: List[DevServer] = field(default_factory=list)
    agents: bool = True

    def items(self) -> List[Item]:
        return selectable_items(self.spaces, self.rigs, self.servers, self.needs, self.devs, self.agents)

    def plan(self, height: int, cursor: int = 0, compact: bool = False,
             rule: Optional[int] = None) -> List[Tuple[int, Row]]:
        return plan_sidebar(self.spaces, self.rigs, height, cursor, compact, self.servers, rule, self.needs, self.devs,
                            self.agents)


class Sidebar(Engine):
    def __init__(self, stdscr: "curses.window", state: Path = STATE, win: Path = WINDOW) -> None:
        super().__init__(state, win)
        self.s = Screen(stdscr)
        self.cursor: Optional[Item] = None
        self.cursor_pos = 0
        self.body_height = 0
        self.rows: Dict[int, Item] = {}  # screen line -> the item drawn there, for clicks
        self.pane_title = PaneTitle()  # this pane's window title (the engine's self.title)
        self.prompt: Optional[Prompt] = None
        self.yes_cut = False  # d's question did not all fit when last drawn: CLOSE_YES does nothing then
        # when d's question was last asked (by d, or again at y: changed_question), and how long CLOSE_YES is not
        # taken from then (yes_waits: DELETE_HOLD, CLOSE_AGAIN); -inf, not 0: time.monotonic() may start near 0
        self.asked_at = float("-inf")
        self.yes_hold = CLOSE_AGAIN
        self.notice = Notice()
        self.sized_at = -1  # the width the pane had after its last sizing (refit); -1: not sized yet
        self.window_width = -1  # the window's width at refit's last look (-1: none yet)
        self.sized_h = -1  # the pane's height at refit's last look (a zoom's end changes it)
        self.zoom_look: Optional[float] = None  # when refit last found the view zoomed (None: it was not)
        # "open" or "strip"; "hidden" never runs a sidebar (main ends it before it draws), so it counts as open
        self.mode = "strip" if read_sidebar_state(state) == "strip" else "open"
        self.open_width = read_open_width(state)  # the open width: the last dragged one, else HCGUI_WIDTH
        self.strip_width = 0  # a width the strip was dragged to, kept until the next state change (0 = none)
        self.aimed = -1  # the width the last sizing aimed at (-1: none yet)
        self.arrow_y = -1  # the line of "‹" (fold, or hide in the strip), for clicks
        self.open_y = -1  # the strip's line of "›" (open), for clicks
        self.menu: Optional[Menu] = None  # the open action menu
        self.role_hook = True  # does Claude Code run role.sh where the last list of roles came from (ask_role)?
        self.speakers: List[Speaker] = []  # OpenWhisperer's voices when "Voice" was last opened (ask_voice)
        self.menu_at: Optional[MenuBox] = None  # where it was drawn, for clicks
        # Presses are dropped until then (MOUSE_QUIET): the second press of a double click never acts on the row
        # under a menu that the first one closed.
        self.back_until = time.monotonic() + BACK_QUIET if os.environ.get(BACK_ENV) == "1" else 0.0
        self.mouse_quiet = self.back_until
        self.forward_until = 0.0  # until then keys go on to the view (FORWARD_GRACE after a key closed a menu)
        self.typed = Typed()  # for Option+Space (option_space)
        self.help = False  # the list of keys ("?") is drawn over the sidebar
        self.help_x = -1  # the column of the dim HELP_SIGN on the "‹" line, for clicks (-1: not drawn)
        # in the list of keys as it is drawn: line -> its link's first column, the column after its last, its page
        self.help_links: Dict[int, Tuple[int, int, str]] = {}
        self.voice_at = (-1, -1)  # the columns voice's sign has before it: first, end
        # The separator between the upper part and the agents: where it was drawn (-1: not drawn), the line asked of
        # plan_sidebar at the last draw (None: automatic), and the moved one from the shared file "split" (read
        # again only when the file changed).
        self.rule_y = -1
        self.rule_plan: Optional[int] = None
        self.split: Optional[Tuple[int, int]] = None
        self.split_stamp = -1
        # A drag of the separator: the line it is held on (None: no drag) and the line it started from. A press on
        # it that moved nothing (rule_pressed, a time; None: none) and a second one within MOUSE_QUIET: the automatic
        # layout. None, not 0: time.monotonic() may start near 0 when the program starts.
        self.drag_y: Optional[int] = None
        self.drag_from = -1
        self.drag_seen = 0.0  # the drag's last mouse event (mouse_route's `quiet`)
        self.rule_pressed: Optional[float] = None
        self.rule_at = 0  # the separator's line for [ and ], also where the automatic layout dropped it (rule_line)
        self.keychain_y = -1  # the line of the keychain warning, for clicks (-1: not drawn)
        # the lines of the 5-hour usage (none: not drawn) and the subscription drawn on each (its usage file's name);
        # a right click on one opens that subscription's menu (usage_item), a left click does nothing
        self.usage_ys: List[int] = []
        self.usage_names: List[str] = []
        self.team: Optional["subprocess.Popen[bytes]"] = None  # the team window while it is open (open_popup)
        self.team_key, self.team_at = "", ""  # its space (group key), and the agent selected when it opened
        self.team_written: Dict[str, Any] = {}  # what TEAM_FILE holds
        self.pid_kept = False  # sidebar.pid holds this program's pid (keep_pid)
        # A terminal started here and shown before a listing held it (show_started): its address, the group it was
        # started from, the row the cursor goes to ("group", "row" or "": none), and the row the cursor was on then.
        self.new_shown: Optional[Tuple[str, str, str, Optional[Item]]] = None
        self.unlock_new: Tuple[str, float] = ("", 0.0)  # the shell show_unlock started, and when (time.monotonic)

    # cursor ----------------------------------------------------------------------------------------------------
    def sections(self) -> Sections:
        """The sections as they are drawn now (the shared switches, the shown terminal, the extras)."""
        spaces, rigs = self.groups()
        with self.lock:
            devs = list(self.devs)
        return Sections(spaces, rigs, self.servers_shown(), self.needs(current_target(self.win)),
                        devs if read_devs_shown(self.state) else [], read_agents_shown(self.state))

    def items(self) -> List[Item]:
        return self.sections().items()

    def cursor_index(self, items: Optional[Sequence[Item]] = None) -> int:
        """Where the cursor is now: its row; for an agent that changed space, or went from "agents" to "needs you" or
        back, that agent's row (agent_row); else the same position."""
        items = self.items() if items is None else items
        cursor = self.cursor
        if cursor is None:
            cursor = Item("group", self.cur, "")
        if cursor in items:
            return list(items).index(cursor)
        moved_to = agent_row(cursor, items)
        return max(0, min(len(items) - 1, self.cursor_pos)) if moved_to is None else moved_to

    def placed(self, index: int) -> bool:
        plan = self.sections().plan(self.body_height, index, self.mode == "strip", self.rule_plan)
        return any(row.item == index for _, row in plan)

    def move(self, step: int) -> None:
        """Move the cursor, but never onto a row the screen has no line for."""
        items = self.items()
        if items:
            index = max(0, min(len(items) - 1, self.cursor_index(items) + step))
            if self.placed(index):
                self.cursor, self.cursor_pos = items[index], index

    def cursor_item(self) -> Optional[Item]:
        items = self.items()
        return items[self.cursor_index(items)] if items else None

    # actions ---------------------------------------------------------------------------------------------------
    def activate(self, item: Item) -> None:
        """Enter or a click on a row. An agent is looked up again: it may have changed space or ended meanwhile. A
        "+" row asks its question; a server without terminals only says so."""
        if item.kind in ("agent", "needs"):
            if not self.show_needed(item.address):
                self.notice.say("that terminal has ended")
        elif item.kind == "dev":
            self.browse(item.address)
        elif item.kind == "new_space":
            self.ask_new_space()
        elif item.kind == "add_rig":
            self.ask_add_rig()
        else:
            group = self.find_group(item.group)
            if group is not None and not group.terms:
                self.notice.say(f"no terminals on {group.shown}: n starts one", bad=False)
                return
            self.open_group(item.group)

    def browse(self, port: str) -> None:
        """Enter or a click on a dev server: open it in this Mac's browser, at the home machine's host. When that is
        this Mac: at the page's own port (Tailscale's does not answer at localhost)."""
        with self.lock:
            machines, devs = self.machines, self.devs
        home = self.home()
        host = home_host(machines, home)
        if home == LOCAL:
            port = next((str(d.local_port or d.port) for d in devs if str(d.port) == port), port)
        try:
            opened = open_url(host, int(port))
        except ValueError as exc:
            self.notice.say(f"open: {exc}")
            return
        url = f"http://{host}:{port}/"
        self.notice.say(("opened " if opened else "not opened here: ") + url, bad=False, lines=NOTICE_LINES)

    def show_unlock(self) -> None:
        """A click on the keychain warning: the whole warning in the notice, and the view shows the home machine's
        terminal "unlock", or a new shell of that name there. Nothing is typed into it: the unlock is done there
        (security unlock-keychain asks for the password itself). The shell a click started is shown again, not made
        a second time, until a listing that began after it holds it or shows that it has gone. Typed while hc
        started it: as start_shell."""
        self.notice.say(KEYCHAIN_NOTICE, lines=NOTICE_LINES)
        home = self.home()
        with self.lock:
            terms = self.terms
        found = next((t for t in terms if t.machine == home and t.name == UNLOCK_NAME), None)
        if found is not None:
            holder = self.group_of(found.address)
            if holder is not None:
                self.open_group(holder.key, found.address)
            else:
                self.show_alone(found.address)
            return
        with self.lock:
            listed_from = self.listed_from
        if self.unlock_new[0] and listed_from <= self.unlock_new[1]:
            self.show_started(self.unlock_new[0])
            return
        was = current_target(self.win)
        try:
            address = new_shell(home, "", self.win, name=UNLOCK_NAME)
        except Exception as exc:  # noqa: BLE001
            self.notice.say("unlock: " + describe_error(exc))
            drop_typed(self.s.scr)
            return
        self.unlock_new = (address, time.monotonic())
        if self.picked_since(was, address):
            return
        self.show_started(address)

    def busy(self, text: str) -> None:
        self.notice.say(text, bad=False)
        self.draw()

    def picked_since(self, was: str, address: str) -> bool:
        """Was another terminal picked while hc started the one at `address` (a tab: the tab bar is another program,
        and `hc run` with the listing after it takes a while)? `was`: the one shown when it was asked for. The pick
        wins: what is typed now is meant for the picked terminal, so the new one is not shown and gets no keyboard;
        a notice names it. What was typed or pasted here before the pick was for the new one: dropped (drop_typed),
        as words typed at once, or a paste, would go on to the terminal that is shown."""
        if current_target(self.win) == was:
            return False
        drop_typed(self.s.scr)
        self.notice.say(f"started {address}, not shown", bad=False)
        return True

    def start_shell(self, machine: str, cwd: str, space: str, to_cursor: bool = False, here: str = "",
                    was: Optional[str] = None) -> None:
        """A new shell, then show it (show_started), unless another terminal was picked meanwhile (picked_since;
        `was`: the one shown when it was asked for, when the wait began before this). `here`: the group it was
        started from; that group shows it when it holds it (the home server's row holds every terminal of its
        spaces), else the group it landed in. `to_cursor`: the cursor goes to that group's row. What was typed while
        hc was asked was meant for the new shell (typed_meanwhile); without one it is dropped: words typed at once
        would go to the terminal shown before, and each n would ask a server that gives no answer once more."""
        self.busy("starting a shell…")
        was = current_target(self.win) if was is None else was
        try:
            address = new_shell(machine, cwd, self.win, space)
        except Exception as exc:  # noqa: BLE001
            self.notice.say("new: " + describe_error(exc))
            drop_typed(self.s.scr)
            return
        self.notice.clear()
        if self.picked_since(was, address):
            return
        self.show_started(address, here, "group" if to_cursor else "")

    def show_started(self, address: str, here: str = "", cursor: str = "") -> None:
        """Show the terminal hc has just started, with the keyboard, before a listing holds it: the listing is the
        refresh thread's (new_shell poked it), never made or waited for here (list_soon). `here`: the group it was
        started from, whose tabs are drawn meanwhile. Its own group's tabs, and the cursor (`cursor`: "group", its
        group's row; "row", its own when it is an agent's, else its group's), follow once it is listed
        (place_started). What was pressed and typed here while hc started it is read now (typed_meanwhile), and a
        press counts again only MOUSE_QUIET from now: hc may take longer than a double click, whose second press
        would act on the row that was under the menu. When it cannot be shown (a full disk: the group, the pick or
        the tabs cannot be saved) all of that is dropped, and the loop says why: words typed at once would go to the
        terminal shown before, and each n that waited would start one more shell."""
        try:
            if here and self.find_group(here) is not None:
                self.set_current(here)
            self.new_shown = (address, here, cursor, self.cursor_item())
            self.show_alone(address)
        except OSError:
            drop_typed(self.s.scr)
            raise
        self.mouse_quiet = time.monotonic() + MOUSE_QUIET
        self.typed_meanwhile()

    def typed_meanwhile(self) -> None:
        """What waits in the queue once a new shell is shown: pressed and typed while hc started it, none of it for
        the sidebar, which would act on all of it at once (a second n starts a second shell; "cd" and enter fold
        the sidebar and ask to delete a space; q hides it). Single keys and presses are dropped. A paste, and words
        typed at once (read_words: four characters or more, with all that follows them), were meant for the new
        shell and go on to it, as they do from the loop; a shorter command (ls) is lost, as in the tab bar."""
        while True:
            keys = drain_keys(self.s.scr, 1)
            if not keys:
                return
            if keys[0] == 27:
                pasted = read_paste(self.s.scr)  # None: an esc of its own, dropped; the keys read to tell go next
                if pasted is not None:
                    self.pasted(pasted)
                continue
            words = read_words(self.s.scr, keys[0])
            if words:
                self.dictated(words, False)
                return

    def place_started(self) -> None:
        """The terminal show_started showed is listed now: its group becomes the current one (the group it was
        started from when that holds it), and the cursor goes to the row asked for, unless it was moved to another
        row since (a listing may come many seconds later). Once another terminal is shown nothing follows: that pick
        wins. Called before every sync."""
        if self.new_shown is None:
            return
        address, here, cursor, was = self.new_shown
        if current_target(self.win) != address:
            self.new_shown = None
            return
        holder = self.group_of(address)  # builds the groups listed_now looks at
        if holder is None and not self.listed_now(address):
            return
        self.new_shown = None
        started_in = self.find_group(here) if here else None
        if started_in is not None and any(t.address == address for t in started_in.terms):
            holder = started_in
        if holder is None:
            return  # on a server whose section is hidden: it stays shown alone
        self.set_current(holder.key)
        items = self.items()
        if cursor and (was not in items or self.cursor_item() == was):  # not moved to another row since
            own = cursor == "row" and any(t.address == address and t.is_agent for t in holder.terms)
            self.cursor = Item("agent", holder.key, address) if own else Item("group", holder.key, "")

    def sync(self) -> None:
        """Engine.sync, once a terminal started here has its place (place_started)."""
        self.place_started()
        super().sync()

    def row_group(self, item: Optional[Item]) -> Optional[Group]:
        """The space or server of a row: a group's own, an agent's; for a "needs you" row, which names none, the one
        that holds its terminal, also a server whose section is hidden (its agents still show under "needs you": n
        there starts a shell on that server, shown alone as the agent itself is). None for any other row."""
        if item is None:
            return None
        if item.kind != "needs":
            return self.find_group(item.group)
        holder = self.group_of(item.address)  # builds rigs_all too
        if holder is None:
            holder = next((g for g in self.rigs_all if any(t.address == item.address for t in g.terms)), None)
        return holder

    def new_in_cursor_group(self) -> None:
        """n: a new shell in the space or server under the cursor, or of the agent under it. On a "+" row: that
        row's own question. A row without a space or server (a dev server) says where the cursor has to be."""
        item = self.cursor_item()
        if item is not None and item.kind in ("new_space", "add_rig"):
            self.activate(item)
            return
        group = self.row_group(item)
        if group:
            self.start_shell(group.machine, group.cwd, group.name if group.kind == "space" else "", here=group.key)
        else:
            self.expand()
            self.notice.say("n: cursor on a space, server or agent first")

    def ask_new_space(self) -> None:
        self.expand()
        self.prompt = Prompt("space", "new space: name or folder")

    def ask_add_rig(self) -> None:
        self.expand()
        self.prompt = Prompt("rig_target", "add server: ssh target (me@host, or a Host of ~/.ssh/config)")

    def rig_target_given(self, text: str) -> None:
        """The first question of "+ add server": checked here, so a bad target never gets as far as hc."""
        target = text.strip()
        if not target:
            return
        if not valid_rig_target(target):
            self.notice.say("not a usable ssh target")
            return
        self.prompt = Prompt("rig_name", f"name for {target} (empty = host)", data=(target,))

    def add_rig(self, target: str, text: str) -> None:
        """The second question: start the terminal that adds the server, show it, and give it the keyboard."""
        name = text.strip()
        if name and not valid_rig_name(name):
            self.notice.say("name: a-z 0-9 _ -, a letter first, 32 at most")
            return
        self.busy("starting add-server…")
        was = current_target(self.win)
        try:
            address = start_add_rig(target, name, self.win)
        except Exception as exc:  # noqa: BLE001
            self.notice.say("add server: " + describe_error(exc))
            drop_typed(self.s.scr)
            return
        self.notice.clear()
        if self.picked_since(was, address):
            return
        self.show_started(address, cursor="row")

    # rename ----------------------------------------------------------------------------------------------------
    def term_of(self, address: str) -> Optional[Term]:
        """The terminal at `address` as drawn, also on a server whose section is hidden (a "needs you" row)."""
        self.groups()
        return next((t for g in self.cache[1] + self.rigs_all for t in g.terms if t.address == address), None)

    def ask_rename(self, item: Optional[Item]) -> None:
        """e: rename the space, server or agent under the cursor; "Rename" in a usage line's menu: that
        subscription (its display name, names.json "account:<its usage file's name>"). The current shown name is
        filled in; enter keeps what is there, an empty line or the own name removes the rename, esc cancels. A
        subscription's question keeps the usage lines drawn now (`data`): a failed check, or the lines hidden in
        another window, empties them before the answer, and their names must still be refused then (rename)."""
        self.expand()
        group = self.find_group(item.group) if item else None
        if item is not None and item.kind == USAGE_KIND:
            shown = usage_shown(item.address, self.names)  # names.json as groups() (find_group) just read it
            with self.lock:
                drawn = tuple(u.name for u in self.usage)
            self.prompt = Prompt("rename", f"rename {shown} to:", shown, key=usage_key(item.address),
                                 own=item.address, data=drawn)
        elif item is not None and item.kind in ("agent", "needs"):
            term = self.term_of(item.address)
            if term is None:
                self.notice.say("that terminal has ended")
                return
            self.prompt = Prompt("rename", f"rename {term.shown} to:", term.shown, key="term:" + term.address,
                                 own=term.label)
        elif item is not None and item.kind == "group" and group is not None:
            self.prompt = Prompt("rename", f"rename {group.shown} to:", group.shown, key=group.key, own=group.own)
        else:
            self.notice.say("e: cursor on a space, server or agent first")

    def rename(self, prompt: Prompt) -> None:
        """Keep the new display name in names.json (see plan_rename). Nothing of hc changes. A subscription's name
        is refused when another usage line shows it or goes back to it (usage_taken): one drawn when it was asked
        (prompt.data) or now, and every HCGUI_MARKS label, with a line or not yet (the "?" list names it, and its
        line may come later); also "other" and HCGUI_SHARED_USER, the "?" list's other names (mark_legend). A row's
        name is refused when another row of its kind shows it."""
        if prompt.key.startswith(ACCOUNT_KEY):
            self.groups()  # names.json as it is now: a rename in another window counts
            with self.lock:
                drawn = prompt.data + tuple(u.name for u in self.usage)
            taken = (usage_taken(prompt.own, drawn + tuple(ACCOUNT_MARKS), self.names)
                     + (["other"] if ACCOUNT_MARKS else []) + ([SHARED_USER] if SHARED_USER else []))
        elif prompt.key.startswith("term:"):
            taken = [t.shown for t in self.all_terms() if "term:" + t.address != prompt.key]
        else:
            taken = [g.shown for g in self.everything() if g.key != prompt.key]
        what, value = plan_rename(prompt.text, prompt.own, taken)
        if what == "bad":
            self.notice.say("rename: " + value)
            return
        try:
            change_names({prompt.key: value}, self.state)
        except OSError as exc:
            self.notice.say("rename: " + describe_error(exc))

    # delete ----------------------------------------------------------------------------------------------------
    def ask_delete(self, item: Optional[Item]) -> None:
        """d: delete the space, end the agent (each: y after the list of what ends), or forget the server (its name
        typed) under the cursor (delete_question). The terminals listed in the question are the ones that end,
        nothing else."""
        self.expand()
        question = self.delete_question(item)
        if isinstance(question, str):
            self.notice.say(question)
            return
        self.prompt = question
        self.asked_at, self.yes_hold = time.monotonic(), DELETE_HOLD  # a y typed with the d is not taken

    def delete_question(self, item: Optional[Item]) -> Union[Prompt, str]:
        """d's question for `item` from what is listed now, or why there is none. A space or an agent: what ends (it,
        then the children that end with it: ending), answered with CLOSE_YES (answer_delete builds it again then,
        to see whether that changed); the owner's choice of 24 Nov, as the tab bar's Close. A server: forgotten
        after its name was typed (accept: its shown name, its alias, its hc name)."""
        group = self.find_group(item.group) if item else None
        with self.lock:
            infos = dict(self.infos)
        everything = self.all_terms()
        if item is not None and item.kind in ("agent", "needs"):
            term = self.term_of(item.address)
            if term is None:
                return "that terminal has ended"
            ends = ending([term], everything, infos)
            return Prompt("delete", f"end {term.shown}? {ends_text(ends)}.", ask=DELETE_ASK["end"],
                          address=term.address, data=(term.address,) + tuple(t.address for t in ends))
        if item is not None and item.kind == "group" and group is not None and group.kind == "space":
            ends = ending(group.terms, everything, infos)
            return Prompt("delete", f"delete space {group.shown}? {ends_text(ends)}.", ask=DELETE_ASK["space"],
                          key=group.key, data=(group.key,) + tuple(t.address for t in ends))
        if item is not None and item.kind == "group" and group is not None:
            if group.machine in (LOCAL, self.first()) or group.home:
                return f"d: {group.shown} cannot be removed"
            return Prompt("forget", f"forget server {group.shown}? its terminals keep running there.",
                          ask=f"type {group.shown} to confirm:",
                          accept=tuple(dict.fromkeys(a for a in (group.shown, group.alias, group.name) if a)),
                          data=(group.key, group.machine))
        if item is not None and item.kind == "group" and item.group.startswith("space:"):
            return "that space has gone"  # its terminals all ended meanwhile (y at its question)
        return "d: cursor on a space, server or agent first"

    def answer_delete(self, prompt: Prompt, key: int) -> None:
        """A key while d's question on a space or an agent is open, as at the tab bar's Close (TabBar.handle_prompt):
        CLOSE_YES deletes, any other key cancels (DELETE_NO). A press cancels in on_key already; one that reaches
        this is the second press of the double click that opened the question, and is dropped. CLOSE_YES does
        nothing while the question is cut (yes_lines), within DELETE_HOLD of d asking (a y typed with the d, in a
        word), or within CLOSE_AGAIN of being asked again. Else what ends is looked up again: gone, nothing ends;
        changed (a terminal started or ended meanwhile, a child that now ends with it), the new list is asked
        ("changed: …"); the same, it ends (confirmed)."""
        if key == curses.KEY_MOUSE:
            return
        if not is_yes(key):
            self.cancel_prompt()
            return
        if yes_waits(self.yes_cut, self.asked_at, time.monotonic(), self.yes_hold):
            return  # the list is not all on screen, or it was asked a moment ago: y does nothing yet
        current = self.delete_question(Item("group", prompt.key, "") if prompt.key else
                                       Item("agent", "", prompt.address))
        if isinstance(current, str):  # gone meanwhile
            self.prompt = None
            self.notice.say(current)
            return
        again = changed_question(prompt, current)
        if again is not None:  # what ends changed since the question: ask again
            self.prompt = again
            self.asked_at, self.yes_hold = time.monotonic(), CLOSE_AGAIN
            return
        self.prompt = None
        self.confirmed(prompt)

    def cancel_prompt(self) -> None:
        """The open question goes unanswered (another key at d's question, a press elsewhere, the keyboard in another
        pane, a paste into d's question): it says so, d's question that nothing ended."""
        if self.prompt is not None:
            self.notice.say(DELETE_NO if self.prompt.kind == "delete" else "cancelled", bad=False)
            self.prompt = None

    def confirmed(self, prompt: Prompt) -> None:
        """y at an unchanged list (delete), or the typed name matched (forget): do it, then move the cursor (and, when
        what was shown has gone, the view) to a neighbour (after_delete)."""
        before = self.items()
        index = self.cursor_index(before)
        problem = ""
        if prompt.kind == "forget":
            key, machine = prompt.data
            self.busy(f"forgetting {self.find_group(key).shown if self.find_group(key) else machine}…")
            try:
                forget_rig(machine)
            except Exception as exc:  # noqa: BLE001
                self.notice.say("forget: " + describe_error(exc))
                drop_typed(self.s.scr)  # typed during the wait: as below
                return
            gone = [t.address for t in self.all_terms() if t.machine == machine]
            names = {key: ""}
        else:
            what, addresses = prompt.data[0], prompt.data[1:]
            self.busy(f"ending {len(addresses)} terminal{'s' if len(addresses) != 1 else ''}…")
            # those that ended: one that could not be ended still runs, and keeps its name and the view
            gone, failed = end_all(addresses)
            names = {"term:" + a: "" for a in gone}
            if what.startswith("space:") and not failed:
                names[what] = ""
            if failed:
                problem = f"end: {len(failed)} of {len(addresses)} failed, " + failed[0]
        try:
            if names:
                change_names(names, self.state)  # an address or a space may come back later: it starts unnamed
        except OSError:
            pass
        # What ended, or the server that was forgotten, goes from the lists here: the rows and the tabs are right at
        # once, and the listing that confirms it is the refresh thread's (list_soon). One that was running while
        # they ended may show them once more, until the next.
        forgot = prompt.data[1] if prompt.kind == "forget" else ""
        with self.lock:
            self.terms = [t for t in self.terms if t.address not in gone and not (forgot and t.machine == forgot)]
            self.machines = [m for m in self.machines if not (forgot and m.name == forgot)]
            self.version += 1
        self.list_soon(full=True)
        # typed during the wait, for rows that have moved since: dropped. Four letters at once would also count as
        # dictated words and go to the shown agent, as a prompt (ask_voice); a paste would go there as it is
        drop_typed(self.s.scr)
        self.notice.clear()
        if problem:
            self.notice.say(problem)
        # what is shown now, not when it was asked: the ends take a while, and a tab picked meanwhile wins
        self.after_delete(before, index, current_target(self.win), gone)

    def after_delete(self, before: Sequence[Item], index: int, shown: str, gone: Sequence[str]) -> None:
        """The cursor goes to the neighbour of the row that went (see neighbour); without one the existing fall-back
        rule (fallback_group) picks the group. A row that is still there (it could not be ended, or not all of it)
        keeps the cursor: d again asks for the same row. So does an agent that still runs and whose row moved while
        it was being ended (agent_row: it stopped working meanwhile and is under "needs you" now). When the current
        group has gone, the neighbour group becomes the current one; when the shown terminal has gone, the view
        shows that group's terminal, or nothing."""
        after = self.items()
        spaces, rigs = self.groups()
        row = before[index] if 0 <= index < len(before) else None
        at = None if row is None else after.index(row) if row in after else agent_row(row, after)
        target = neighbour(before, index, after) if at is None else after[at]
        if target is None:
            key = fallback_group(spaces, rigs)
            target = Item("group", key, "") if key else None
        self.cursor = target
        if target is not None:
            self.cursor_pos = after.index(target) if target in after else 0
        keys = [g.key for g in spaces + rigs]
        if self.cur not in keys and target is not None and target.group:
            self.set_current(target.group)
        if shown and shown in gone and not (self.cur in keys and self.show_group(self.cur)):
            show("", self.win, NO_TITLE)
        self.sync()

    def new_space(self, text: str) -> None:
        """The "s" prompt: a folder or a space name on the home machine (see plan_new_space). The home server is
        asked also while no terminal of it is listed (its first space; no answer from it for a while), where the
        groups go by this Mac (home_machine): the space would start in this Mac's folder of that name. When it then
        gives no answer, that is said and nothing is started. Typed while it was asked, with nothing started:
        dropped, as in start_shell."""
        kind, value = classify_space_input(text)
        if kind == "empty":
            return
        if kind == "bad":
            self.notice.say(value)
            return
        with self.lock:
            terms, machines = self.terms, self.machines
        first = first_machine(machines)
        home = first if any(m.name == first for m in machines) else home_machine(terms, first)
        was = current_target(self.win)  # before the look there: a tab picked during it wins too (start_shell)
        self.busy("looking on " + home + "…")
        exists: Optional[bool]
        try:
            home_dir, exists = probe_folder(home, probe_arg(kind, value))
        except Exception as exc:  # noqa: BLE001 - go on without the answer
            if home != LOCAL and not any(t.machine == home for t in terms):
                # no terminal there whose folder tells its home folder, and the shell would be asked of the same
                # server: the reason, with the server's name when hc's words do not hold it
                error = describe_error(exc)
                self.notice.say("new space: " + (error if home in error else f"{home}: {error}"), lines=2)
                drop_typed(self.s.scr)
                return
            guess = home_dir_from_cwds(t.cwd for t in terms if t.machine == home)
            home_dir, exists = (str(Path.home()) if home == LOCAL else guess), None
        cwd, label, problem = plan_new_space(kind, value, home_dir, exists)
        if problem:
            self.notice.say(problem)
            drop_typed(self.s.scr)
            return
        self.start_shell(home, cwd, label, to_cursor=True, was=was)

    def ask_move(self) -> None:
        """m: the question for the agent under the cursor, on its row under "agents" or under "needs you". Only an
        agent in a space can be moved: one on a server has none."""
        item = self.cursor_item()
        term = self.term_of(item.address) if item and item.kind in ("agent", "needs") else None
        group = self.row_group(item)
        if not item or term is None:
            self.notice.say("m: cursor on an agent first")
        elif group is None or group.kind != "space":
            self.notice.say("m: servers have no spaces")
        else:
            self.prompt = Prompt("move", f"move {term.label} to space:", address=item.address)

    def move_agent(self, address: str, text: str) -> None:
        """The "m" prompt: set the terminal's "space" label; the next listing then shows it in its new space
        (list_soon). Keys typed while hc is asked are dropped (confirmed)."""
        name = text.strip()
        if not name:
            return
        if not valid_space_name(name):
            self.notice.say("not a usable space name")
            return
        self.busy("moving…")
        try:
            run_hc("label", address, "space=" + name)
            self.list_soon(full=True)
            self.notice.clear()
        except Exception as exc:  # noqa: BLE001
            self.notice.say("move: " + describe_error(exc))
        finally:
            drop_typed(self.s.scr)

    def ask_role(self, item: Item, back: bool = False) -> None:
        """"Role assignment": the list to pick from (role_entries), and its role as it is now (ask_roles). Without an
        answer one's own words are still there."""
        term = self.term_of(item.address)
        if term is None:
            self.notice.say("that terminal has ended")
            return
        self.busy("looking for agents…")
        with self.lock:
            known = self.infos.get(item.address, Info()).role
        roles, self.role_hook, now, error = ask_roles(item.address, term.machine, term.cwd)
        role = known if now is None else now
        if error:
            self.notice.say("agents: " + error)
        else:
            self.notice.clear()
        every = role_entries(roles, role)
        drop_typed(self.s.scr)  # typed while the roles were looked for: not to the agent, as a prompt (ask_voice)
        self.menu = Menu(item, "role of " + term.shown, every, every=every, back=back, role=role)

    def pick_role(self, what: str, menu: Menu) -> None:
        """An entry of that list: `what` is "write", "none", "more" or the role itself ("agent:<name>")."""
        address = menu.item.address
        if what == "more":
            menu.more()
            self.menu = menu
        elif what == "write":
            words = "" if role_agent(menu.role) else menu.role
            self.prompt = Prompt("role", menu.title + ":", words, address=address, own=words, by_mouse=menu.back)
        else:
            self.set_role(address, "" if what == "none" else what)

    def set_role(self, address: str, role: str) -> str:
        """Set the terminal's label "role" ("" removes it). Nothing is typed into the terminal: Claude Code gets it
        from role.sh, with its next prompt. The error when it could not be saved, else "". Keys typed while hc is
        asked are dropped (confirmed): after a failure they would also go into the question that opens again."""
        role = role.strip()
        self.busy("saving the role…")
        try:
            run_hc("label", address, "role=" + role)
        except Exception as exc:  # noqa: BLE001
            self.notice.say("role: " + describe_error(exc))
            return describe_error(exc)
        finally:
            drop_typed(self.s.scr)
        with self.lock:  # known here at once (its menu, its tab, the team window); the listing asks for it again
            self.infos = {**self.infos, address: replace(self.infos.get(address, Info()), role=printable(role))}
            self.version += 1
        self.list_soon(full=True)
        if not self.role_hook:
            self.notice.say("saved, but Claude Code there does not run role.sh yet (README: Role assignment)",
                            lines=NOTICE_LINES)
        else:
            self.notice.say("role set for its next prompt" if role else "role removed", bad=False)
        return ""

    # the team window -------------------------------------------------------------------------------------------
    def team_of(self, item: Optional[Item]) -> Optional[Group]:
        """The space whose team a row's menu shows: a space itself, or the one an agent is in. None for any other row:
        a server has no team."""
        if item is None or item.kind not in ("group", "agent", "needs"):
            return None
        group = self.group_of(item.address) if item.address else self.find_group(item.group)
        return group if group is not None and group.kind == "space" else None

    def open_team(self, item: Optional[Item]) -> None:
        """t, or "Show team" in the menu of a space or of an agent in one: its agents in a window over hcGUI
        (TeamWindow), the agent selected. One at a time."""
        self.watch_team()  # one that closed just now
        group = self.team_of(item)
        if item is None or group is None:
            self.expand()
            self.notice.say("t: cursor on a space first")
            return
        if self.team is not None:
            return
        self.team_key, self.team_at = group.key, item.address or current_target(self.win)
        self.take_team_pick()  # left by a window that ended badly
        try:
            self.write_team()
        except OSError as exc:
            self.notice.say("team: " + describe_error(exc))
            return
        members = [Member(m["address"], m["name"], start=m["start"], folder=m["folder"], status=m["status"])
                   for m in self.team_written["members"]]
        # the border, the count and the keys, a reason under each problem, and two lines for an agent that comes
        lines = 7 + len(team_rows(members)) + sum(m.problem for m in members)
        pane = own_pane()
        columns, lines = popup_size(TEAM_COLUMNS, max(TEAM_LINES, lines), window_look(pane) if pane else None)
        server = self.server_names(group).get(group.machine, group.machine) if group.machine != LOCAL else ""
        error = "could not open the window"
        try:
            self.team = open_popup("team", f"Team: {group.shown}" + (f" · {server}" if server else ""), columns, lines,
                                   self.win, BASE, hcgui_env(os.environ))
        except BlockingIOError:
            error = POPUP_BUSY
        if self.team is None:
            self.expand()
            self.notice.say("team: " + error, lines=2)

    def write_team(self) -> None:
        """Who is in the space the team window shows, to TEAM_FILE; written only when that changed."""
        group = self.find_group(self.team_key)
        with self.lock:
            infos = self.infos
        members = []
        for t in group.terms if group is not None else []:
            if t.is_agent:
                info = infos.get(t.address, Info())
                members.append({"address": t.address, "name": t.shown, "agent": t.agent, "mark": t.mark, "start": t.cwd,
                                "status": t.status, "role": info.role, "folder": info.folder,
                                "limit": "yes" if t.limited else ""})
        team = {"machine": group.machine if group is not None else LOCAL, "at": self.team_at, "members": members}
        if team != self.team_written:
            write_atomic(self.win / TEAM_FILE, json.dumps(team) + "\n")
            self.team_written = team

    def take_team_pick(self) -> str:
        """The address the team window wrote for the sidebar to show, "" for none; taken once."""
        address = read_text(self.win / TEAM_PICK)
        if address:
            try:
                (self.win / TEAM_PICK).unlink()
            except OSError:
                pass
        return address

    def watch_team(self) -> None:
        """While the team window is open: its members kept up to date, and the agent picked there shown at once (after
        a click the window itself stays MOUSE_QUIET longer). Once it has closed another may open."""
        if self.team is None:
            return
        code = self.team.poll()  # before the pick is read: one written just before the end is not missed
        picked = self.take_team_pick()
        if picked:
            self.activate(Item("agent", self.team_key, picked))
        if code is None:
            try:
                self.write_team()
            except OSError:
                pass  # tried again in the next round
            return
        self.team = None
        forget_press(self.s.scr)  # the click that opened it was let go over it
        if code != 0:
            self.expand()
            self.notice.say("team: could not open the window")

    def submit(self, prompt: Prompt) -> None:
        if prompt.kind == "space":
            self.new_space(prompt.text)
        elif prompt.kind == "move":
            self.move_agent(prompt.address, prompt.text)
        elif prompt.kind == "rename":
            self.rename(prompt)
        elif prompt.kind == "role":
            if prompt.text.strip() or prompt.own:  # an emptied line removes the words it held, an empty one nothing
                error = self.set_role(prompt.address, prompt.text)
                if error:  # the words stay, to try again
                    self.prompt = replace(prompt, title=f"not saved: {error}. Enter tries again:")
        elif prompt.kind == "rig_target":
            self.rig_target_given(prompt.text)
            if self.prompt is not None:  # its second question: from a right-click menu too, when this one was
                self.prompt.by_mouse = prompt.by_mouse
        elif prompt.kind == "rig_name":
            self.add_rig(prompt.data[0], prompt.text)
        elif prompt.kind == "forget":
            if confirm_matches(prompt.text, prompt.accept):
                self.confirmed(prompt)
            else:
                self.notice.say("cancelled: the name did not match", bad=False)

    # the action menu -------------------------------------------------------------------------------------------
    def usage_item_at(self, y: int) -> Optional[Item]:
        """The menu item of the usage line drawn on line `y` (usage_item of its subscription), None for no line."""
        return next((usage_item(name) for at, name in zip(self.usage_ys, self.usage_names) if at == y), None)

    def open_menu(self, item: Optional[Item], by_mouse: bool = False) -> None:
        """a, or a right click on a row (`by_mouse`): the menu of that row. The strip opens first (the menu needs the
        room). A right click on a usage line (usage_item): that subscription's menu, titled with its shown name,
        "Rename" and "Hide usage" first; the cursor stays where it is (a usage line is no row)."""
        if item is None:
            return
        self.expand()
        if item.kind == USAGE_KIND:
            self.groups()  # names.json as it is now (renamed in another window, perhaps)
            entries = menu_entries(item, None, self.first(), self.servers_shown(), read_agents_shown(self.state),
                                   read_devs_shown(self.state))
            self.menu = Menu(item, usage_shown(item.address, self.names), entries, by_mouse=by_mouse)
            return
        group = self.find_group(item.group) if item.group else None
        term = self.term_of(item.address) if item.kind in ("agent", "needs") else None
        if item.kind in ("agent", "needs"):
            title = term.shown if term else item.address
        elif item.kind in PLUS_TEXT:
            title = PLUS_TEXT[item.kind]
        elif item.kind == "dev":
            title = ":" + item.address
        else:
            title = group.shown if group else item.group
        self.cursor = item
        # "Show usage" only while they are hidden (menu_entries); with HCGUI_USAGE=0 there is nothing to show
        usage = read_usage_shown(self.state) or not usage_enabled()
        self.menu = Menu(item, title, menu_entries(item, group, self.first(), self.servers_shown(),
                                                   read_agents_shown(self.state), read_devs_shown(self.state), usage,
                                                   term is not None and term.agent == CLAUDE_AGENT,
                                                   self.team_of(item) is not None,
                                                   read_voice_on(self.state) if term is not None
                                                   and term.agent in VOICE_AGENTS and voice_app() else None),
                         by_mouse=by_mouse)

    def run_entry(self, entry: Entry, item: Item) -> None:
        """What a menu entry does: the same as its direct key."""
        menu, self.menu = self.menu, None
        if item.kind != USAGE_KIND:  # a usage line is no row: the cursor stays
            self.cursor = item
        if entry.action == "open":
            self.activate(item)
        elif entry.action == "new":
            self.new_in_cursor_group()
        elif entry.action == "rename":
            self.ask_rename(item)
        elif entry.action == "move":
            self.ask_move()
        elif entry.action in ("delete", "forget", "end"):
            self.ask_delete(item)
        elif entry.action == "new_space":
            self.ask_new_space()
        elif entry.action == "add_rig":
            self.ask_add_rig()
        elif entry.action == "servers":
            self.toggle_servers()
        elif entry.action == "agents":
            self.toggle_agents()
        elif entry.action == "devs":
            self.toggle_devs()
        elif entry.action == "voice":
            self.toggle_voice()
        elif entry.action == "say":
            self.read_aloud(item.address)
        elif entry.action == "speaker":
            self.ask_voice(item, back=menu is not None and menu.by_mouse)
        elif entry.action.startswith("speaker ") and menu is not None:
            self.pick_voice(entry.action[len("speaker "):], menu)
        elif entry.action == "usage":
            self.toggle_usage()
        elif entry.action == "refresh":
            self.refresh_now()
        elif entry.action == "team":
            self.open_team(item)
        elif entry.action == "role":
            self.ask_role(item, back=menu is not None and menu.by_mouse)
        elif entry.action.startswith("role ") and menu is not None:
            self.pick_role(entry.action[len("role "):], menu)
        elif entry.action == "browse":
            self.activate(item)

    def refresh_now(self) -> None:
        """r, or "Refresh" in a usage line's menu: every label, the keychain, the dev servers and the usage now."""
        with self.lock:
            self.full_due = self.keychain_asked = self.devs_asked = self.usage_asked = True
        self.wake.set()
        self.extras_wake.set()

    def toggle_servers(self) -> None:
        """v, or "Show servers" / "Hide servers" in a menu: the servers section comes or goes, for every window (the
        shared file "servers"). Hidden, nothing of it is drawn; a current group that was a server falls back with
        the usual rule (fallback_group), and the view then shows that group's terminal, as nothing on screen could
        reach the one it showed. Shown, the cursor goes to the first server."""
        shown = not self.servers_shown()
        try:
            write_servers_shown(shown, self.state)
        except OSError as exc:
            self.notice.say("servers: " + describe_error(exc))
            return
        spaces, rigs = self.groups()
        if shown:
            self.cursor = Item("group", rigs[0].key, "") if rigs else ADD_RIG
            self.notice.say(f"servers shown ({SERVERS_KEY} hides them)", bad=False)
            return
        self.notice.say(f"servers hidden ({SERVERS_KEY} shows them)", bad=False)
        if self.cursor is not None and (self.cursor.kind == "add_rig" or self.cursor.group.startswith("rig:")):
            self.cursor = None  # back to the current group's row
        if self.cur not in [g.key for g in spaces]:
            target = current_target(self.win)
            holder = self.group_of(target) if target else None
            key = fallback_group(spaces, [], holder.key if holder else "")
            if holder is not None and holder.key == key:
                self.set_current(key)  # the shown terminal is in a space: that space, the view stays
            elif key and not self.show_group(key):
                self.set_current(key)
        self.sync()

    def toggle_agents(self) -> None:
        """g, or "Show agents" / "Hide agents" in a menu: the agents section comes or goes, for every window (the
        shared file "agents"). Hidden, its heading, rows and the separator are not drawn, and the upper part gets the
        lines; a cursor on an agent goes back to the current group's row, a drag of the separator is dropped. A moved
        separator is kept for when they come back."""
        shown = not read_agents_shown(self.state)
        try:
            write_agents_shown(shown, self.state)
        except OSError as exc:
            self.notice.say("agents: " + describe_error(exc))
            return
        if not shown:
            self.drag_y = None
            if self.cursor is not None and self.cursor.kind == "agent":
                self.cursor = None
        self.notice.say(f"agents {'shown' if shown else 'hidden'} ({AGENTS_KEY} {'hides' if shown else 'shows'} them)",
                        bad=False)

    def toggle_devs(self) -> None:
        """w, or "Show dev servers" / "Hide dev servers" in a menu: the dev servers come or go, for every window (the
        shared file "devservers"). Shown, they are asked for at once; a section without one is not drawn."""
        shown = not read_devs_shown(self.state)
        try:
            write_devs_shown(shown, self.state)
        except OSError as exc:
            self.notice.say("dev servers: " + describe_error(exc))
            return
        if shown:
            with self.lock:
                self.devs_asked = True  # only the dev servers: the keychain keeps its own schedule
            self.extras_wake.set()
            with self.lock:
                none = not self.devs
            self.notice.say(f"dev servers shown ({DEVS_KEY} hides them)" + (": none found yet" if none else ""),
                            bad=False)
            return
        if self.cursor is not None and self.cursor.kind == "dev":
            self.cursor = None
        self.notice.say(f"dev servers hidden ({DEVS_KEY} shows them)", bad=False)

    def toggle_usage(self) -> None:
        """u, "Hide usage" in the usage lines' menu (a right click on one) or "Show usage" in any row's menu: the
        5-hour usage lines come or go, for every window (the shared file "usagelines", USAGE_SWITCH). Hidden, they
        are not drawn and the check does not run (refresh_extras drops them); shown, they are asked for at once. With
        HCGUI_USAGE=0 there is nothing to show: the file stays as it is."""
        if not usage_enabled():
            self.notice.say("usage is off (HCGUI_USAGE=0)", bad=False)
            return
        shown = not read_usage_shown(self.state)
        try:
            write_usage_shown(shown, self.state)
        except OSError as exc:
            self.notice.say("usage: " + describe_error(exc))
            return
        if shown:
            with self.lock:
                self.usage_asked = True  # only the usage: the keychain and the dev servers keep their schedules
            self.extras_wake.set()
        self.notice.say(f"usage {'shown' if shown else 'hidden'} ({USAGE_KEY} {'hides' if shown else 'shows'} it)",
                        bad=False)

    def toggle_voice(self) -> None:
        """l, a click on its sign, "Voice on" in an agent's menu: the answers to dictated prompts are read aloud, or
        not, in every window (the shared file "spoken"; Voice)."""
        if not voice_app():
            self.notice.say(VOICE_NONE, bad=False, lines=3)
            return
        on = not read_voice_on(self.state)
        try:
            write_voice_on(on, self.state)
        except OSError as exc:
            self.notice.say("voice: " + describe_error(exc))
            return
        self.notice.say("voice on: dictate a prompt and its answer is read aloud" if on else "voice off", bad=False,
                        lines=3)

    def read_aloud(self, address: str) -> None:
        """p, "Read aloud" (say_again)."""
        text = say_again(self.win, address)
        if text:
            self.notice.say(text, bad=False, lines=3)

    def ask_voice(self, item: Item, back: bool = False) -> None:
        """"Voice": the voices OpenWhisperer has now, to pick the one this agent's lines are said in (voice_entries). For
        an agent whose role is an agent file the list is the role's: every agent of that role speaks so (voice_of)."""
        term = self.term_of(item.address)
        if term is None:
            self.notice.say("that terminal has ended")
            return
        self.busy("asking OpenWhisperer…")
        try:
            app = OpenWhisperer()
            app.state()  # is it OpenWhisperer that answers there?
            self.speakers = app.voices()
            look = parse_turn(run_hc("get", item.address, "--json", timeout=5.0))
        except Exception as exc:  # noqa: BLE001
            self.notice.say(str(exc) if type(exc) is OSError else "voice: " + describe_error(exc), lines=NOTICE_LINES)
            return
        self.notice.clear()
        every = voice_entries(self.speakers, voice_of(look.role, look.speaker, self.state))
        title = "voice of " + (role_agent(look.role) or term.shown)
        # It opens on the voice in use: enter right after it opened took the voice away, for a role in every window
        # (review, 26 Dec). room: the whole list, so the first cut keeps that entry (Menu.fit).
        now = next((i for i, e in enumerate(every) if e.key == "now"), 0)
        drop_typed(self.s.scr)  # typed while it was asked for: four letters at once would go to the agent, as a prompt
        self.menu = Menu(item, title, every, now, every=every, back=back, room=len(every), role=look.role)

    def pick_voice(self, what: str, menu: Menu) -> None:
        """An entry of that list: `what` is a voice's id, or "none" for the voice chosen in OpenWhisperer. Kept for the
        role the list opened for (VOICES_FILE, this Mac), else on the terminal (its label "speaker"); then one line in
        that voice, so the pick is heard."""
        address, voice, role = menu.item.address, "" if what == "none" else what, role_agent(menu.role)
        term = self.term_of(address)
        who = role or (term.shown if term else address)
        picked = next((v for v in self.speakers if v.id == voice), None)
        try:
            if role:
                write_role_voice(role, voice, self.state)
            else:
                self.busy("setting the voice…")  # the list is gone: a second enter acted on the row that was below it
                try:
                    run_hc("label", address, SPEAKER_LABEL + "=" + voice, timeout=5.0)
                finally:
                    drop_typed(self.s.scr)
        except Exception as exc:  # noqa: BLE001
            self.notice.say("voice: " + describe_error(exc))
            return
        told = f"{who} speaks as {picked.name}" if picked else f"{who} speaks in the voice chosen in OpenWhisperer"
        try:
            app = OpenWhisperer()
            app.state()
            app.play(f"This is {picked.name}." if picked else "This is the voice chosen in OpenWhisperer.", voice)
            if picked and not picked.cached:
                told += ", downloaded first: heard late"  # short: three lines of the sidebar cut the reason off
        except OSError as exc:
            told += f" ({exc})"
        self.notice.say(told, bad=False, lines=NOTICE_LINES)

    def handle_menu(self, key: int, click: Optional[Tuple[int, int, int]] = None) -> None:
        """Keys and presses while the menu is open: up/down (k/j), enter, a direct key shown in it, esc or a to
        close; a press on an entry runs it, a press outside closes the menu (and does nothing else). The release of
        the press that opened it never gets here (on_key drops releases). A menu opened with a right click takes
        presses only: any key closes it and gives the keyboard back to the view."""
        menu = self.menu
        if menu is None:
            return
        if menu.by_mouse and key != curses.KEY_MOUSE:  # typed after a right click: meant for the terminal
            self.menu = None
            send_keys_to_view([key] + drain_keys(self.s.scr), self.win)
            self.forward_until = time.monotonic() + FORWARD_GRACE
            return
        if key == curses.KEY_UP or key == ord("k") and not menu.every:
            menu.selected = max(0, menu.selected - 1)
        elif key == curses.KEY_DOWN or key == ord("j") and not menu.every:
            menu.selected = min(len(menu.entries) - 1, menu.selected + 1)
        elif key in (curses.KEY_ENTER, 10, 13):
            self.run_entry(menu.entries[menu.selected], menu.item)
        elif key == 27 or not menu.every and key in (ord(MENU_KEY), ord("q"), MENU_FKEY):
            self.menu = None
        elif key == curses.KEY_MOUSE:
            click = click if click is not None else read_mouse()
            if click is None or time.monotonic() < self.mouse_quiet:
                return
            self.mouse_quiet = time.monotonic() + MOUSE_QUIET
            what, index = menu_hit(self.menu_at, click[0], click[1]) if self.menu_at else ("outside", -1)
            if what == "entry":
                menu.selected = index
                self.run_entry(menu.entries[index], menu.item)
                if self.menu is not None and self.menu is not menu:  # a new list, after waiting for hc: a double
                    self.mouse_quiet = time.monotonic() + MOUSE_QUIET  # click's second press picks nothing from it
                if menu.by_mouse and self.prompt is not None:
                    self.prompt.by_mouse = True
            elif what == "outside":
                self.menu = None
                if click[2] == 3:  # a right press on another row: its menu at once (owner, 26 Nov: a left click
                    self.right_press(click)  # was needed first)
            if menu.by_mouse and self.menu is None and self.prompt is None and not self.help:
                focus_view(self.win)  # a right-click menu gone without a question: the keyboard back to the view
        elif menu.every and 32 <= key < 127:
            menu.jump(chr(key).lower())
        elif 32 <= key < 127:
            entry = next((e for e in menu.entries if e.key == chr(key).lower()), None)
            if entry is not None:
                self.run_entry(entry, menu.item)
        if menu.back and self.menu is None and self.prompt is None:
            focus_view(self.win)  # the list a right-click menu opened: as above

    def right_press(self, click: Tuple[int, int, int]) -> None:
        """A right press at (x, y): the menu of the row drawn there, or of a usage line; nothing elsewhere (the
        separator, an empty line)."""
        what, item = sidebar_hit(click[1], self.arrow_y, self.open_y, self.rows, click[0], self.help_x,
                                 self.rule_y, self.keychain_y, self.usage_ys)
        item = self.usage_item_at(click[1]) if what == "usage" else item  # a usage line: its menu
        if item:
            self.mouse_quiet = time.monotonic() + MOUSE_QUIET
            self.open_menu(item, by_mouse=True)

    def set_mode(self, mode: str) -> None:
        """The open sidebar or the folded strip. Kept for the next start (all windows); the pane sizes itself for
        the new mode (refit; not outside tmux, nor with HCGUI_AUTOSIZE=0)."""
        if mode == self.mode:
            return
        self.mode = mode
        self.strip_width = 0  # a dragged strip width lasts until the next state change
        if mode == "open":
            self.open_width = read_open_width(self.state)  # dragged in another window meanwhile, perhaps
        write_sidebar_state(mode, self.state)
        self.refit()

    def step(self) -> bool:
        """c, or a click on "‹": one state smaller (next_sidebar_state). False when that is hidden: the program
        ends (hide)."""
        after = next_sidebar_state(self.mode)
        if after == "hidden":
            return self.hide()
        self.set_mode(after)
        return True

    def hide(self) -> bool:
        """q, or c in the strip: the sidebar goes. "hidden" is written first, so this window's tab bar takes over the
        engine at once (tab_engine_wanted) and the next start begins hidden; then the keyboard goes to the view,
        sidebar.pid goes, and False ends the program: tmux closes its pane, and the tab bar and the view take its
        columns. tabs.json stays: the tab bar draws it until its own engine writes the next one. When "hidden" cannot
        be written (a full disk) the sidebar goes all the same: the tab bar's engine starts ENGINE_GRACE later."""
        try:
            write_sidebar_state("hidden", self.state)
        except OSError:
            log_error("sidebar", self.win)
        focus_view(self.win)
        remove_own_pid(self.win)
        return False

    def expand(self) -> None:
        """The prompts and their messages need room: open the strip first."""
        self.set_mode("open")

    def zoom(self) -> None:
        text = zoom_view(self.win)
        if text:
            self.notice.say(text)

    # drawing ---------------------------------------------------------------------------------------------------
    def draw(self) -> None:
        s = self.s
        s.scr.erase()
        height, width = s.size()
        sections = self.sections()
        spaces, rigs = sections.spaces, sections.rigs
        if not sections.agents:
            self.drag_y = None  # hidden meanwhile (in another window too): no separator to hold
        with self.lock:
            error, loaded, locked, machines = self.error, self.loaded.is_set(), self.keychain == "locked", self.machines
            usage = list(self.usage)
        notice = self.notice.current()
        compact = self.mode == "strip"
        # the open sidebar only, and not while hidden (u; read each time: another window may switch it)
        usage = usage if usage_enabled() and not compact and read_usage_shown(self.state) else []
        message = bool(notice or error)
        said = prompt_lines(notice, "", max(1, width - 1), self.notice.lines) if notice and self.notice.lines > 1 \
            else [notice]
        # the whole question, wrapped; the frame then says how much of it fits. A typed one gets up to
        # PROMPT_TITLE_MAX lines and the typed line under them; d's question (one key) every line it needs, no typed
        # line: what ends is all on screen before y (yes_lines)
        yes = self.prompt is not None and self.prompt.kind == "delete"
        if self.prompt is None:
            title_lines = 1
        elif yes:
            title_lines = yes_height(self.prompt.title, self.prompt.ask, max(1, width - 1)) - 1
        else:
            title_lines = max(1, len(prompt_lines(self.prompt.title, self.prompt.ask, max(1, width - 1),
                                                  PROMPT_TITLE_MAX)))
        self.body_height, self.arrow_y, self.open_y, reserved = sidebar_frame(
            height, message, self.prompt is not None, compact, title_lines, locked, max(1, len(said)), len(usage))
        self.keychain_y = keychain_line(height, compact, locked)
        self.usage_ys = usage_rows(height, compact, locked, self.body_height, reserved, len(usage))
        items = sections.items()
        cursor = self.cursor_index(items)
        # held but not moved yet: drawn where it was (an automatic line below the limit would jump up a row)
        dragged = self.drag_y is not None and self.drag_y != self.drag_from
        self.rule_plan = rule = self.drag_y if dragged else split_row(self.read_split(), height)
        plan = sections.plan(self.body_height, cursor, compact, rule)
        if items and not any(row.item == cursor for _, row in plan):  # no line for that row: back to its group
            group = Item("group", items[cursor].group, "")
            cursor = items.index(group) if group in items else 0
            plan = sections.plan(self.body_height, cursor, compact, rule)
        self.rule_y = next((y for y, row in plan if row.kind == "rule"), -1)
        self.rule_at = rule_line(plan, self.body_height)
        if items:
            self.cursor, self.cursor_pos = items[cursor], cursor
        shown = current_target(self.win)
        home = self.home()
        self.rows = {}
        if not spaces and not rigs:
            s.put(1, 1, "no terminals" if loaded else "loading…", curses.A_DIM)
        for y, row in plan:
            if compact:
                self.draw_compact(y, row, width, cursor, shown)
                if row.kind in ("group", "agent", "plus", "needs", "dev"):
                    self.rows[y] = items[row.item]
            elif row.kind == "needs" and row.term:
                t = row.term
                attr = curses.A_REVERSE if row.item == cursor else 0
                s.fill(y, attr)
                server = server_name(t.machine, machines, self.names) if t.machine != home else ""
                s.put(y, 1, "●", attr | dot_attr(t.look))
                s.put(y, 3, needs_text(t.shown, t.mark, server, max(1, width - 5 - len(t.look))), attr)
                s.put(y, max(4, width - 1 - len(t.look)), t.look, attr | curses.A_DIM)
                self.rows[y] = items[row.item]
            elif row.kind == "dev" and row.dev:
                attr = curses.A_REVERSE if row.item == cursor else 0
                s.fill(y, attr)
                label = dev_text(row.dev, width - 3)  # from column 1, under the dots of the rows above (owner)
                port = len(f":{row.dev.port}")
                s.put(y, 1, label[:port], attr)
                s.put(y, 1 + port, label[port:], attr | curses.A_DIM)
                self.rows[y] = items[row.item]
            elif row.kind == "plus":
                attr = curses.A_REVERSE if row.item == cursor else 0
                s.fill(y, attr)
                s.put(y, 1, "+", attr | curses.A_BOLD)
                typing = self.prompt is not None and PLUS_PROMPTS.get(self.prompt.kind) == row.text
                if typing:  # the name being typed shows on its own row too, not only at the bottom (owner, 26 Nov)
                    typed = self.prompt.text + "_"
                    room = max(1, width - 5)
                    s.put(y, 3, typed if text_width(typed) <= room else "…" + typed[-max(1, room - 1):], ask_attr())
                else:
                    s.put(y, 3, clip(PLUS_TEXT[row.text], width - 5), attr | curses.A_DIM)
                self.rows[y] = items[row.item]
            elif row.kind in ("header", "agents"):
                s.put(y, 1, row.text, curses.A_DIM)
            elif row.kind == "rule":
                s.put(y, 0, "─" * (width - 1), self.rule_attr())
            elif row.kind == "more":
                s.put(y, 2, row.text, curses.A_DIM)
            elif row.kind == "agent_group" and row.group:
                s.put(y, 1, clip(row.group.shown, width - 3))  # no count (owner: read as a subscription number)
            elif row.kind == "group" and row.group:
                g = row.group
                attr = curses.A_REVERSE if row.item == cursor else 0
                s.fill(y, attr)
                mark = g.key == self.cur
                status = summary_status(g.terms)
                s.put(y, 0, "›" if mark else " ", attr | curses.A_BOLD)
                s.put(y, 1, "●" if status else "○", attr | dot_attr(status))
                s.put(y, 3, clip(g.shown, width - 5), attr | (curses.A_BOLD if mark else 0))
                self.rows[y] = items[row.item]
            elif row.kind == "agent" and row.term:
                t = row.term
                attr = curses.A_REVERSE if row.item == cursor else 0
                s.fill(y, attr)
                mark = t.address == shown
                s.put(y, 0, "›" if mark else " ", attr | curses.A_BOLD)
                s.put(y, 2, "●" if t.look else "○", attr | dot_attr(t.look))
                # alone in its group: the group's name dim after its own, cut first. No status word: the dot's colour
                # says it (owner, 24 Nov: "we have the colors"); the name gets the room
                name, place = name_parts(t.shown, t.mark, row.place, max(1, width - 5))
                s.put(y, 4, name, attr | (curses.A_BOLD if mark else 0))
                if place:
                    s.put(y, 4 + text_width(glyph(name)), place, attr | curses.A_DIM)  # as put draws the name
                self.rows[y] = items[row.item]
        # the keychain warning just above the arrow lines, the usage lines just above it, the prompt or message just
        # above those
        if self.keychain_y >= 0:
            s.put(self.keychain_y, 0, keychain_text(width - 1), curses.color_pair(1) | curses.A_BOLD)
        self.usage_names = [u.name for u in usage[:len(self.usage_ys)]]
        if self.usage_ys:
            now = time.time()
            # each by its display name: names.json as sections() just read it (groups), so a rename in another
            # window shows at the next draw
            for y, u, text in zip(self.usage_ys, usage, usage_texts(usage, now, width - 1, names=self.names)):
                s.put(y, 0, text, usage_attr(u.percent(now)))
        last = next((y for y in (self.usage_ys[0] if self.usage_ys else -1, self.keychain_y, self.open_y,
                                 self.arrow_y) if y >= 0), height)
        self.yes_cut = False
        if self.prompt is not None and yes:  # the title dim, then the keys bold (where a typed answer would be)
            lines, self.yes_cut = yes_lines(self.prompt.title, self.prompt.ask, max(1, width - 1), reserved)
            keys = len(wrap_words(DELETE_CUT if self.yes_cut else self.prompt.ask, max(1, width - 1)))
            for i, line in enumerate(lines):
                s.put(last - len(lines) + i, 0, line, ask_attr() if i >= len(lines) - keys else 0)
        elif self.prompt and reserved:
            question = prompt_lines(self.prompt.title, self.prompt.ask, max(1, width - 1), reserved - 1)
            for i, line in enumerate(question):
                s.put(last - reserved + i, 0, line, curses.color_pair(ASK_PAIR))
            typed = "> " + self.prompt.text + "_"
            while text_width(typed) >= width:  # its end stays on screen (a role may hold two-column letters)
                typed = "…" + typed[2:] if len(typed) > 2 else ""
            s.put(last - 1, 0, typed, ask_attr())
        elif notice and reserved:
            lines = said if len(said) <= reserved else prompt_lines(notice, "", max(1, width - 1), reserved)
            for i, line in enumerate(lines):
                s.put(last - len(lines) + i, 0, clip(line, width - 1),
                      curses.color_pair(1) if self.notice.bad else curses.A_DIM)
        elif error and reserved:
            s.put(last - 1, 0, clip("hc: " + error, width - 1), curses.color_pair(1))
        for y, label in ((self.arrow_y, fold_label(self.mode, width - 1)), (self.open_y, open_label(width - 1))):
            if y >= 0:
                at = len(label) - len(label.lstrip())  # the arrow itself, bold; the word dim
                s.put(y, 0, label, curses.A_DIM)
                s.put(y, at, label[at], curses.A_BOLD)
        # a dim HELP_SIGN at the end of the "‹" line of the open sidebar: the only sign of the list of keys on screen
        # (the strip has no room for it; its keys work there too)
        self.help_x = -1
        if self.arrow_y >= 0 and not compact:
            self.help_x = help_column(fold_label(self.mode, width - 1), width)
        if self.help_x >= 0:
            s.put(self.arrow_y, self.help_x, HELP_SIGN, curses.A_DIM)
        self.voice_at = (-1, -1)
        sign = (read_text(self.win / "voice") or "voice") if read_voice_on(self.state) and voice_app() else ""
        if sign and self.help_x - len(sign) - 1 > len(fold_label(self.mode, width - 1)):
            self.voice_at = (self.help_x - len(sign) - 1, self.help_x - 1)
            s.put(self.arrow_y, self.voice_at[0], sign, 0 if sign in ("listening", "speaking") else curses.A_DIM)
        self.draw_menu(height, width, items)
        if self.help:
            self.draw_help(height, width)
        s.scr.refresh()

    def draw_help(self, height: int, width: int) -> None:
        """The list of keys ("?") over the whole pane; nothing under it can be clicked until it closes. The status
        dots' lines draw their dot and colour word in that colour (help_rows' spans). The account marks name each
        subscription as its usage line does (names.json as draw just read it)."""
        self.s.scr.erase()
        self.rows, self.menu_at, self.help_x, self.voice_at = {}, None, -1, (-1, -1)
        self.help_links = {}
        for y, row in enumerate(help_rows(width - 1, height, self.names)):
            self.s.put(y, 0, row.text, curses.A_DIM if row.dim else 0)
            if row.link:
                self.s.put(y, 1, row.text[1:], curses.A_UNDERLINE)
                self.help_links[y] = (1, len(row.text), row.link)
            if row.status is not None:
                for x, n in row.spans:
                    self.s.put(y, x, row.text[x:x + n], dot_attr(row.status))

    def draw_menu(self, height: int, width: int, items: Sequence[Item]) -> None:
        """The open menu, over everything else, next to its row (menu_box). A menu whose row has gone (ended, deleted
        in another window, an agent that came to need you) closes; a list to pick from only with its terminal, not
        with its "needs you" row. A usage line's menu goes above the first of them, so it covers none; it closes
        once its subscription's line is not drawn (hidden, a failed check, a short pane, its file gone). A menu that
        a right click opened, and the list it led to, then give the keyboard back to the view: the right click took
        it from the terminal, and keys typed on would act on the sidebar."""
        self.menu_at = None
        menu = self.menu
        if menu is None:
            return
        if menu.item.kind == USAGE_KIND:
            if menu.item.address not in self.usage_names:
                self.menu = None
                if menu.by_mouse:
                    focus_view(self.win)
                return
            row_y = room = self.usage_ys[0]
        elif menu.item not in items and not (menu.every and self.term_of(menu.item.address)):
            self.menu = None
            if menu.back or menu.by_mouse:
                focus_view(self.win)  # letters typed on would act on the sidebar
            return
        else:
            row_y = menu.row = next((y for y, item in self.rows.items() if item == menu.item), menu.row)
            # the arrow lines, the keychain warning and the usage lines stay readable
            room = next((y for y in (*self.usage_ys[:1], self.keychain_y, self.open_y, self.arrow_y) if y > row_y),
                        height)
        if menu.every:
            menu.fit(max(1, room - 2))  # 2: its border
        # a menu opened with a right click takes clicks only: no keys shown, nothing selected
        entries = [replace(e, key="") for e in menu.entries] if menu.by_mouse else menu.entries
        selected = -1 if menu.by_mouse else menu.selected
        box = menu_box(row_y, len(entries), max(0, selected), room, width, menu_width(entries))
        if box is None:
            return
        self.menu_at = box
        for y, text, chosen in menu_lines(menu.title, entries, box, selected):
            self.s.put(y, box.left, text, curses.A_REVERSE if chosen else 0)

    def draw_compact(self, y: int, row: Row, width: int, cursor: int, shown: str) -> None:
        """One line of the folded strip, for any width from 3 columns: marker, status dot and as much of the name as
        fits (Screen.put cuts it at the pane's edge, by columns), no status words, titles cut the same way."""
        s = self.s
        if row.kind in ("header", "agents"):
            s.put(y, 0, row.text, curses.A_DIM)
        elif row.kind == "rule":
            s.put(y, 0, "─" * (width - 1), self.rule_attr())
        elif row.kind == "more":
            s.put(y, 0, row.text if len(row.text) < width else f"+{row.count}", curses.A_DIM)
        elif row.kind == "agent_group" and row.group:
            s.put(y, 0, row.group.shown)
        elif row.kind == "group" and row.group:
            g = row.group
            self.compact_item(y, g.key == self.cur, summary_status(g.terms), g.shown, row.item == cursor)
        elif row.kind == "agent" and row.term:  # alone in its group too: the name only (no room for the group's)
            t = row.term
            name = with_mark(t.shown, t.mark, width - 3) if t.mark else t.shown  # the mark stays at the edge
            self.compact_item(y, t.address == shown, t.look, name, row.item == cursor)
        elif row.kind == "needs" and row.term:
            t = row.term
            name = with_mark(t.shown, t.mark, width - 3) if t.mark else t.shown
            self.compact_item(y, False, t.look, name, row.item == cursor)
        elif row.kind == "dev" and row.dev:
            attr = curses.A_REVERSE if row.item == cursor else 0
            s.fill(y, attr)
            s.put(y, 1, f":{row.dev.port}", attr)
        elif row.kind == "plus":  # "+" only: the strip has no room for the words
            attr = curses.A_REVERSE if row.item == cursor else 0
            s.fill(y, attr)
            s.put(y, 1, "+", attr | curses.A_BOLD)

    def compact_item(self, y: int, mark: bool, status: str, name: str, at_cursor: bool) -> None:
        attr = curses.A_REVERSE if at_cursor else 0
        self.s.fill(y, attr)
        self.s.put(y, 0, "›" if mark else " ", attr | curses.A_BOLD)
        self.s.put(y, 1, "●" if status else "○", attr | dot_attr(status))
        self.s.put(y, 2, name, attr | (curses.A_BOLD if mark else 0))

    # the separator ---------------------------------------------------------------------------------------------
    def read_split(self) -> Optional[Tuple[int, int]]:
        """The moved separator from the shared file "split" (another window may move it too). One stat per draw;
        read again only when the file changed (also when it went: the automatic layout)."""
        stamp = mtime(self.state / "split")
        if stamp != self.split_stamp:
            self.split_stamp, self.split = stamp, read_split(self.state)
        return self.split

    def rule_attr(self) -> int:
        """Dim; bold while it is dragged, so a drag shows also where the terminal sends no moves."""
        return curses.A_BOLD if self.drag_y is not None else curses.A_DIM

    def set_split(self, row: int) -> None:
        """Keep the separator on `row` of this pane's height (write_split), for every window."""
        height = self.s.size()[0]
        try:
            write_split(row, height, self.state)
        except OSError as exc:
            self.notice.say("separator: " + describe_error(exc))
            return
        self.split, self.split_stamp = (row, height), mtime(self.state / "split")

    def reset_split(self) -> None:
        """A double press on the separator: the automatic layout again (the file "split" goes)."""
        try:
            clear_split(self.state)
        except OSError as exc:
            self.notice.say("separator: " + describe_error(exc))
            return
        self.split, self.split_stamp = None, 0
        self.notice.say("separator: automatic again", bad=False)

    def press_rule(self) -> None:
        """A left press on the separator: a drag starts (its release puts the line, end_drag); the second press of a
        double press (within MOUSE_QUIET of one that moved nothing) gives the automatic layout back instead."""
        now = time.monotonic()
        if self.rule_pressed is not None and now - self.rule_pressed < MOUSE_QUIET:
            self.rule_pressed = None
            self.reset_split()
            return
        self.rule_pressed = now
        if clamp_rule(self.rule_y, self.body_height) is not None:
            # from the line as drawn, not clamped: an automatic line below the limit, let go one row up, moved
            self.drag_y = self.drag_from = self.rule_y
            self.drag_seen = now

    def drag_to(self, y: int) -> Optional[int]:
        """The line a drag held at row y puts the separator on: back on its own line there, else clamped."""
        return self.drag_from if y == self.drag_from else clamp_rule(y, self.body_height)

    def follow_drag(self, y: int) -> None:
        """The pointer moved with the button held: the separator goes along (drawn only; written at the release)."""
        self.drag_seen = time.monotonic()
        to = self.drag_to(y)
        if to is not None:
            self.drag_y = to

    def end_drag(self, y: int) -> None:
        """The release that ends a drag: the separator stays on that line (clamped: a release above or below the
        pane lands at the limit) and is kept (the file "split"). On the line it started from nothing is written: a
        click on the separator moves nothing, and a quick second one is a double press (press_rule)."""
        start, self.drag_y = self.drag_from, None
        to = self.drag_to(y)
        if to is None or to == start:
            return
        self.rule_pressed = None
        self.set_split(to)

    def nudge_rule(self, step: int) -> None:
        """[ or - (step -1), ] or = (+1): the separator one line up or down (rule_step), kept as a drag is. From
        rule_line's line: also right when the automatic layout dropped the line for a crowded upper part."""
        if not read_agents_shown(self.state):
            self.notice.say(f"agents hidden ({AGENTS_KEY} shows them)", bad=False)
            return
        current = self.rule_at
        to = rule_step(current, step, self.body_height)
        if to is None:
            self.notice.say("no room to move the separator", bad=False)
        elif to != current:
            self.set_split(to)

    # size ------------------------------------------------------------------------------------------------------
    def width_goal(self) -> int:
        """The width of the current mode: open, the width its divider was last dragged to, else HCGUI_WIDTH; the
        folded strip, a width it was dragged to since the last state change, else HCGUI_NARROW."""
        if self.mode == "strip":
            return self.strip_width or NARROW
        return self.open_width

    def keep_width(self, width: int) -> None:
        """The divider was dragged to `width` columns: that is the width now, never undone by refit. Open, it is also
        kept for the next sidebar of every window (the file "width"); in the strip only until the next state change.
        A width that cannot be written is still kept here."""
        if self.mode == "open":
            self.open_width = max(WIDTH_LIMITS[0], min(WIDTH_LIMITS[1], width))
            try:
                write_open_width(width, self.state)
            except OSError:
                pass
        else:
            self.strip_width = width
        self.sized_at = width
        # dragged past the open width's limits (10-200): the next round sizes the pane to the limit it is kept at
        self.aimed = self.width_goal() if self.width_goal() == width else -1

    def refit(self) -> None:
        """Size the pane for the current mode, exactly (tmux). Nothing to do while curses shows the width the last
        sizing left and the mode wants no other (no tmux call then). Else it looks at tmux's own sizes (curses learns
        them up to 250 ms late, so its width is never taken for a drag): a new mode (c, o) or a window of another
        width (tmux spreads that over the panes, the sidebar first) gets the mode's width, capped so the view keeps
        MIN_VIEW columns; a new width of this pane in a window of the same width is a dragged divider, kept
        (keep_width), at every step of the drag. Never while the view is zoomed (a resize would end the zoom):
        looked at again every ZOOM_LOOK seconds until it is not."""
        if not autosize_enabled():
            return
        goal = self.width_goal()
        height, width = self.s.size()
        if goal == self.aimed and width == self.sized_at and height == self.sized_h:
            return
        now = time.monotonic()
        if self.zoom_look is not None and now - self.zoom_look < ZOOM_LOOK:
            return
        pane = own_pane()
        look = window_look(pane) if pane else None
        if look is None:
            return
        self.zoom_look = now if look.zoomed else None
        if look.zoomed:
            # no drag can happen while zoomed: the first look after it sizes the pane (the window width is
            # forgotten); until curses shows another size (the zoom's end does) nothing is asked again
            self.window_width, self.sized_at, self.sized_h = -1, width, height
            return
        self.sized_h = look.pane_height
        if goal == self.aimed and look.width == self.window_width:
            if look.pane_width != self.sized_at:
                self.keep_width(look.pane_width)  # the divider was dragged
            return  # else curses has not caught up with tmux yet: nothing changed
        self.aimed = goal
        after = size_pane(pane, cols=max(1, min(goal, look.width - 1 - MIN_VIEW)))
        if after is not None:
            self.sized_at, self.window_width = after.pane_width, after.width
        else:
            self.sized_at, self.window_width = look.pane_width, look.width

    def watch_menu(self) -> None:
        """The key list, a menu and a question go once another pane has the keyboard (a click there, Option+Space):
        they would stay over the rows, with no key to reach them. One tmux call a round, only while one is open."""
        pane = own_pane()
        if (self.help or self.menu is not None or self.prompt is not None) and pane and pane_active(pane) is False:
            self.help = False
            self.menu = None  # a question too: with the keyboard elsewhere it can no longer be answered
            self.cancel_prompt()

    # loop ------------------------------------------------------------------------------------------------------
    def handle_prompt(self, key: int) -> None:
        """Keys while a question is open. d's question on a space or an agent takes one key (answer_delete); the others
        take typed text (plain ASCII), backspace, ctrl+U clears, enter does it, esc cancels. A question asked from a
        right-click menu (by_mouse), once a key answered or cancelled it, gives the keyboard back to the view, as the
        tab bar's questions do: the right click gave the sidebar the keyboard (hcgui.tmux.conf), and typing on would
        act on the sidebar, not on the terminal it looks like. Not when it is asked again ("changed: …"), nor for a
        question asked with a key (d, e, s, m: the sidebar had the keyboard on purpose); a press that cancels acts
        itself (on_key), and so does a paste (it goes to the view)."""
        prompt = self.prompt
        if prompt is None:
            return
        if prompt.kind == "delete":
            self.answer_delete(prompt, key)
        elif key in (curses.KEY_ENTER, 10, 13):
            self.prompt = None
            self.submit(prompt)
        elif key == 27:
            self.prompt = None
        elif key in (curses.KEY_BACKSPACE, 127, 8):
            prompt.text = prompt.text[:-1]
        elif key == 21:  # ctrl+U: clear the line (a rename starts with the current name filled in)
            prompt.text = ""
        elif prompt.kind == "role" and 32 <= key < 256:
            prompt.type_role(key)
        elif 32 <= key < 127 and len(prompt.text) < 200:
            prompt.text += chr(key)
        if prompt.by_mouse and self.prompt is None:
            focus_view(self.win)

    def handle_key(self, key: int, click: Optional[Tuple[int, int, int]] = None) -> bool:
        """One key or press (`click`: the press on_key read already); False to quit (the sidebar was hidden: see
        hide)."""
        if key in (ord("q"), ord("Q")):
            return self.hide()  # the pane would close anyway: quitting is hiding
        if key in (curses.KEY_UP, ord("k")):
            self.move(-1)
        elif key in (curses.KEY_DOWN, ord("j")):
            self.move(1)
        elif key in (curses.KEY_ENTER, 10, 13):
            item = self.cursor_item()
            if item:
                self.activate(item)
        elif key in (ord("n"), ord("N")):
            self.new_in_cursor_group()
        elif key in (ord("s"), ord("S")):
            self.ask_new_space()
        elif key in (ord(MENU_KEY), ord(MENU_KEY.upper()), MENU_FKEY):
            self.open_menu(self.cursor_item())
        elif key in (ord("e"), ord("E")):
            self.ask_rename(self.cursor_item())
        elif key in (ord("d"), ord("D")):
            self.ask_delete(self.cursor_item())
        elif key in (ord("m"), ord("M")):
            self.expand()
            self.ask_move()
        elif key in (ord("t"), ord("T")):
            self.open_team(self.cursor_item())
        elif key in (ord("c"), ord("C")):
            return self.step()
        elif key in (ord("o"), ord("O")):
            self.set_mode("open")
        elif key in (ord("z"), ord("Z")):
            self.zoom()
        elif key in (ord("r"), ord("R")):
            self.refresh_now()
        elif key in (ord(SERVERS_KEY), ord(SERVERS_KEY.upper())):
            self.toggle_servers()
        elif key in (ord(AGENTS_KEY), ord(AGENTS_KEY.upper())):
            self.toggle_agents()
        elif key in (ord(DEVS_KEY), ord(DEVS_KEY.upper())):
            self.toggle_devs()
        elif key in (ord(USAGE_KEY), ord(USAGE_KEY.upper())):
            self.toggle_usage()
        elif key in (ord(VOICE_KEY), ord(VOICE_KEY.upper())):
            self.toggle_voice()
        elif key in (ord(SAY_KEY), ord(SAY_KEY.upper())):
            self.read_aloud("")
        elif key in HELP_KEYS:
            self.open_help()
        elif key in RULE_KEYS:
            self.nudge_rule(RULE_KEYS[key])
        elif key == curses.KEY_MOUSE:
            click = click if click is not None else read_mouse()
            if click is not None and time.monotonic() < self.back_until:
                focus_view(self.win)  # a double click on "›": tmux gave this pane the keyboard for its second press
            if click is None or time.monotonic() < self.mouse_quiet:
                return True
            # the item that was drawn on that line, not a new lookup
            what, item = sidebar_hit(click[1], self.arrow_y, self.open_y, self.rows, click[0], self.help_x,
                                     self.rule_y, self.keychain_y, self.usage_ys, self.voice_at)
            if click[2] == 3:  # the right button: the row's menu (none on the separator: it is no row)
                self.right_press(click)
                return True
            if what == "usage":
                return True  # a left click on a usage line does nothing
            if what == "keychain":
                self.mouse_quiet = time.monotonic() + MOUSE_QUIET  # a double click opens one terminal
                self.show_unlock()
                return True
            if what == "rule":
                self.press_rule()
                return True
            if what == "help":
                self.mouse_quiet = time.monotonic() + MOUSE_QUIET  # a double click must not close it again
                self.open_help()
                return True
            if what == "voice":
                self.mouse_quiet = time.monotonic() + MOUSE_QUIET  # a double click switches once
                self.toggle_voice()
                return True
            if what in ("step", "open"):  # a double click must not fold and then hide (or open, then fold)
                self.mouse_quiet = time.monotonic() + MOUSE_QUIET
            if what == "step":
                return self.step()
            if what == "open":
                self.set_mode("open")
            elif item:
                self.cursor = item
                self.activate(item)
        return True

    def give_back(self) -> None:
        """BACK_QUIET after this sidebar was brought back: the second press of a double click on "›" landed
        on its pane, and tmux gave it the keyboard for that, also before this program read the mouse. The split never
        does (-d). Back to the view: what was typed next acted here, n started a shell (final review, 26 Dec)."""
        pane = own_pane()
        if pane and pane_active(pane):
            focus_view(self.win)

    def open_help(self) -> None:
        """?: the list of keys over the sidebar (the strip opens first: the list needs the room)."""
        self.expand()
        self.menu = None
        self.help = True

    def close_help(self, key: int, click: Optional[Tuple[int, int, int]] = None) -> None:
        """Any key or press closes the list of keys, and does nothing else; a left press on a link's underlined
        words (HelpLine.link) opens that page too. A release (no press) does not count, neither does a second press
        within MOUSE_QUIET of the one that opened it (a double click)."""
        if key == curses.KEY_MOUSE:
            click = click if click is not None else read_mouse()
            if click is None or time.monotonic() < self.mouse_quiet:
                return
            self.mouse_quiet = time.monotonic() + MOUSE_QUIET
            first, end, link = self.help_links.get(click[1], (0, 0, "")) if click[2] == 1 else (0, 0, "")
            if first <= click[0] < end and not open_page(link):
                self.notice.say(link.partition("://")[2], bad=False)  # no browser from here: where to go
        self.help = False

    def on_key(self, key: int) -> bool:
        """What the loop got from getch (not -1); False to quit. A size change is no key: it keeps the notice and,
        unlike a key or a click, does not show that the pane can be seen again after a zoom."""
        if key == curses.KEY_RESIZE:
            return True  # the next round's refit looks at the new size
        plain = option_space(self.s.scr, key, self.typed, self.win)
        if plain is None:
            return True
        key, click = plain, None
        if key == curses.KEY_MOUSE:
            event = read_mouse_event()
            quiet = time.monotonic() - self.drag_seen >= DRAG_IDLE
            route = mouse_route(event[2] if event else "", self.drag_y is not None, quiet)
            if route == "lost":  # a new click, read as a move: the drag goes, the line back; the click is dropped
                self.drag_y = None
                return True
            if event is not None and route == "follow":
                self.follow_drag(event[1])
                return True
            if event is not None and route == "end":
                self.end_drag(event[1])
                return True
            if event is None or route == "drop":
                return True  # a button let go, or a move: the press already acted; notice, menu and key list stay
            click = (event[0], event[1], 1 if event[2] == "press" else 3)
        # a key or a right press ends a drag, the separator back where it was. So would a left press, but ncurses
        # 6.0 reads one during a drag as a move ("lost" above, after DRAG_IDLE)
        if key == 27:
            pasted = read_paste(self.s.scr)
            if pasted is not None:
                self.drag_y = None
                self.pasted(pasted)
                return True
        if click is None and self.menu is None and self.prompt is None and time.monotonic() < self.forward_until:
            # typed on after a key closed a right-click menu, or after dictated words: meant for the terminal too
            self.forward_until = time.monotonic() + FORWARD_GRACE
            self.pass_on(typed_on(self.s.scr, key))
            return True
        one_key = self.prompt is not None and self.prompt.kind == "delete"
        words = read_words(self.s.scr, key, one_key) if self.prompt is None or one_key else []
        if words:
            self.dictated(words, one_key)
            return True
        if self.drag_y is not None:
            self.drag_y = None
            if key == 27:
                return True  # esc only ends the drag
        self.notice.clear()
        if self.help:
            self.close_help(key, click)
            return True
        if self.prompt is not None and click is not None and time.monotonic() >= self.mouse_quiet:
            self.cancel_prompt()  # a press elsewhere: the question goes, the press acts (not a double click's second)
        if self.prompt is not None:
            self.handle_prompt(key)
            return True
        if self.menu is not None:
            self.handle_menu(key, click)
            return True
        return self.handle_key(key, click)

    def dictated(self, words: Sequence[int], question: bool) -> None:
        """Words typed at once while the sidebar has the keyboard (read_words): no keys of the sidebar, they go to the
        shown terminal, and what is typed next too. An open question that one key answers stays, unanswered."""
        words = rest_of_words(self.s.scr, words)
        if question:  # all of them: the last one alone, a y perhaps, would answer it
            return
        self.menu, self.help = None, False
        self.forward_until = time.monotonic() + FORWARD_GRACE
        note_words(self.win)
        self.pass_on(words)

    def pass_on(self, keys: Sequence[int]) -> None:
        """`keys` to the shown terminal, with the keyboard; not to an agent that waits for an answer: a letter, a digit
        or enter could be one."""
        asks = asking(current_target(self.win), self.known_terms())
        if asks:
            self.notice.say(NOT_TYPED.format(asks))
        else:
            send_keys_to_view(keys, self.win)

    def pasted(self, text: str) -> None:
        """A paste reached the sidebar (a file dropped while it had the keyboard): into the open question that takes
        text, else to the terminal in the view. d's question takes one key, never text: a paste is no y, so it
        cancels that question and goes on to the view (as at the tab bar's Close)."""
        if self.prompt is not None and self.prompt.kind != "delete":
            if self.prompt.kind == "role":
                self.prompt.text = role_text(self.prompt.text + text, len(self.prompt.text))
            else:
                self.prompt.text = (self.prompt.text + prompt_text(text))[:200]
            return
        self.cancel_prompt()
        self.menu = None
        if not paste_to_view(text, self.win):
            self.notice.say("the paste could not be passed on to the terminal")

    def first_draw(self) -> None:
        """"loading…" at once, as begin waits up to 8 s for the first listing. The cursor that draw placed (on the
        only row then, "new space") is dropped: it goes to the current group once the listing is in."""
        self.draw()
        self.cursor, self.cursor_pos = None, 0

    def keep_pid(self) -> None:
        """This program's pid to sidebar.pid, once: the tab bar's engine stops on it (watch_sidebar). A write that
        failed (a full disk) is tried again at every round: without the file the tab bar would run an engine of its
        own and draw "›" beside this sidebar."""
        if self.pid_kept:
            return
        try:
            write_atomic(self.win / "sidebar.pid", f"{os.getpid()}\n")
            self.pid_kept = True
        except OSError as exc:
            unsaved(self.notice, exc, "sidebar", self.win, keep=True)

    def run(self) -> None:
        setup_curses(self.s.scr, right=True, motion=True)
        report_drags(self.s.scr, True)  # the separator follows the pointer while it is dragged
        bracketed_paste(True)  # a paste (a dropped file) is told from typing, and goes on to the view
        self.keep_pid()  # first: the tab bar's engine stops on it
        if self.back_until:
            timer = threading.Timer(BACK_QUIET, self.give_back)
            timer.daemon = True
            timer.start()
        threading.Thread(target=self.refresh_forever, daemon=True).start()
        threading.Thread(target=self.extras_forever, daemon=True).start()
        question = QuestionSign("side", self.win)
        try:
            self.first_draw()
            # A state file that cannot be written (unsaved) ends neither the start nor a round nor a key: the pane
            # would close, and on a full disk "›" could not bring it back.
            try:
                self.begin(autoopen_enabled())
            except OSError as exc:
                unsaved(self.notice, exc, "sidebar", self.win)
            while True:
                seen, last_round = pick_stamp(self.win), time.monotonic()  # before: a pick meanwhile is not missed
                self.keep_pid()
                try:
                    self.check_next()
                    self.sync()
                except OSError as exc:
                    unsaved(self.notice, exc, "sidebar", self.win, keep=True)
                self.draw()
                self.pane_title.send(self.title)  # after the refresh: curses has written all it holds
                self.refit()
                self.watch_menu()
                try:
                    self.watch_team()
                except OSError as exc:
                    unsaved(self.notice, exc, "sidebar", self.win, keep=True)
                question.show(self.prompt is not None)
                key = wait_key(self.s.scr, self.win, seen, last_round, self.team)
                if key is None:
                    return
                try:
                    if key != -1 and not self.on_key(key):
                        return
                except OSError as exc:
                    unsaved(self.notice, exc, "sidebar", self.win)
        finally:
            report_drags(self.s.scr, False)
            bracketed_paste(False)
            remove_own_pid(self.win)  # tabs.json stays: the tab bar takes over from it (tab_engine_wanted)


# ---------------------------------------------------------------------------------------------------------------
# Tab bar
# ---------------------------------------------------------------------------------------------------------------
@dataclass
class TabDrag:
    """A tab held with the left button (owner, 25 Nov: drag the tabs left and right): its group, its address, the
    order it started from and the order it shows now (moved), and when the last move came (DRAG_IDLE)."""

    group: str
    address: str
    start: List[str]
    order: List[str]
    seen: float


def arranged(tabs: Sequence[dict], order: Sequence[str]) -> List[dict]:
    """`tabs` in `order` (addresses); a tab `order` does not name keeps its place after them."""
    at = {address: i for i, address in enumerate(order)}
    return sorted(tabs, key=lambda t: at.get(str(t.get("address", "")), len(at)))


def arranged_addresses(addresses: Sequence[str], order: Sequence[str]) -> List[str]:
    """`addresses` in `order` (as arranged does for tabs)."""
    at = {address: i for i, address in enumerate(order)}
    return sorted(addresses, key=lambda a: at.get(a, len(at)))


# Seconds a dropped tab keeps its new place before the engine's next snapshot shows the saved order itself
TAB_ORDER_HOLD = 3.0


class TabBar:
    def __init__(self, stdscr: "curses.window", win: Path = WINDOW, state: Path = STATE) -> None:
        self.s = Screen(stdscr)
        self.win = win
        self.state = state
        self.notice = Notice()
        self.layout: Optional[TabLayout] = None
        self.last_plus = float("-inf")  # monotonic() may start near 0: the first click must count
        self.sized_rows = -1  # the height the pane had after its last sizing (refit); -1: not sized yet
        self.rows_aimed = -1  # the height the last sizing aimed at (rows_goal)
        self.zoom_look: Optional[float] = None  # when refit last found the view zoomed (None: it was not)
        self.engine: Optional[Engine] = None  # this tab bar's own engine, while the window has no sidebar
        self.missing_since: Optional[float] = None  # since when no live sidebar was seen (None: one runs)
        self.alone = False  # no sidebar: the engine runs here and "›" is drawn
        self.opening: Optional[float] = None  # after "›": when the sidebar's pane was made (until it runs)
        self.pane_title = PaneTitle()  # this pane's window title (tabs_title)
        self.menu: Optional[TabMenu] = None  # a tab's menu (a right click on it), drawn on the row below the tabs
        self.prompt: Optional[Prompt] = None  # its rename, move or close question, on that row
        self.menu_segs: List[Seg] = []  # the menu's pieces as last drawn (for a click on an entry)
        self.close_cut = False  # Close's question did not fit when last drawn: y does nothing then
        self.forward_until = 0.0  # until then keys go on to the view (FORWARD_GRACE after a key closed a menu)
        self.typed = Typed()  # for Option+Space (option_space)
        self.mouse_quiet = 0.0  # presses until then are a double click's second, dropped while a question opens
        self.asked_again = float("-inf")  # when Close last asked again (CLOSE_AGAIN); not 0: see last_plus
        self.asked_at = float("-inf")  # when Close asked from a menu opened by a key (DELETE_HOLD); -inf: by a click
        self.hints_until = 0.0  # until then the key hints and the hc id show (show_hints: a click on the bar)
        self.last_shown = ""  # the terminal shown at the last round (note_shown)
        self.tab_drag: Optional[TabDrag] = None  # a tab held with the left button (press_tab)
        self.dropped: Optional[Tuple[str, List[str], float]] = None  # (group, order, until): a drop not in the snap yet
        self.drawn: Optional[List[dict]] = None  # the tabs in the order last drawn (a drag or a drop shows its own)
        self.right_want: Optional[str] = None  # the right pane's shell at the last sync_right ("": none; None: not yet)
        self.right_look = 0.0  # when sync_right asks tmux again with nothing changed
        self.right_unshown = False  # the right pane's shell could not be shown (a full disk): the next look does
        self.right_focus = ""  # a shell just started on the right: its pane takes the keyboard when it comes
        self.right_since = 0.0  # when right_focus was set (it is given up after RIGHT_WAIT)
        self.right_width = 0  # the right pane's width when it last closed (a drag is kept), 0: RIGHT_SHARE
        self.right_head: Optional[str] = None  # the text last written to HEAD_FILE
        self.files: Optional["subprocess.Popen[bytes]"] = None  # the files window while it is open (open_popup)
        self.folder_at: Optional[Tuple[int, int, int]] = None  # the folder as last drawn: row, first column, end
        self.voice: Optional[Voice] = None  # runs with the loop (run)

    def draw(self, snap: Optional[dict], shown: str) -> None:
        s = self.s
        s.scr.erase()
        height, width = s.size()
        notice = self.notice.current()
        lead = 1 if self.alone else 0  # the column of "›"
        self.layout = self.folder_at = None
        if snap is None:
            if lead:
                self.layout = TabLayout([Seg(0, 0, "›", "open")], 1)
                s.put(0, 0, "›", curses.A_BOLD)
            s.put(0, 1 + lead, "loading…" if self.alone else "waiting for the sidebar…", curses.A_DIM)
            s.scr.refresh()
            return
        tabs = self.tabs_in_order(snap)
        self.drawn = tabs
        addresses = [str(t.get("address", "")) for t in tabs]
        active = addresses.index(shown) if shown in addresses else -1
        tab_rows, hint_row = tab_bar_rows(height)
        bad = self.notice.bad
        if not notice and self.opening is not None:  # from the state, not a notice: the next key would clear that
            notice, bad = "opening the sidebar…", False
        say = curses.color_pair(1) if bad else curses.A_DIM
        if notice and hint_row < 0:  # a one-row pane: the message takes the row for its few seconds
            s.put(0, 1, clip(notice, width - 3), say)
            s.scr.refresh()
            return
        if self.prompt is not None and self.prompt.kind == "close":
            tab_rows = min(tab_rows, TAB_ROWS - 1)  # the rows the bar grows by are the question's (rows_goal)
        layout = layout_tabs([tab_label(t) for t in tabs], active, width - 1 - lead, tab_rows)
        layout = with_opener(layout) if lead else layout
        self.layout = layout
        marked = self.menu.address if self.menu else (self.prompt.address if self.prompt else "")
        marked = marked or (self.tab_drag.address if self.tab_drag else "")  # the held tab, as the menu's
        for seg in layout.segs:
            if seg.kind == "tab":
                attr = curses.A_REVERSE if seg.index == active else 0
                if marked and tabs[seg.index].get("address") == marked:  # the tab the menu belongs to
                    attr |= curses.A_UNDERLINE | curses.A_BOLD
                status = str(tabs[seg.index].get("status") or "")
                s.put(seg.y, seg.x, seg.text, attr)
                s.put(seg.y, seg.dot_x, "●" if status else "○", attr | dot_attr(status))
            else:
                s.put(seg.y, seg.x, seg.text, curses.A_DIM if seg.kind == "sep" else curses.A_BOLD)
        self.menu_segs = []
        if marked:
            self.draw_tab_menu(layout.rows if layout.rows < hint_row else max(0, hint_row), hint_row, width, lead)
            s.scr.refresh()
            return
        if hint_row >= 0:  # the last row, the one below the tabs (TAB_ROWS): a notice, else the info row
            if notice:
                s.put(hint_row, 1 + lead, clip(notice, width - 3 - lead), say)
            else:
                hints = time.monotonic() < self.hints_until  # a click on the bar (show_hints)
                left, hint = info_row(str(snap.get("title") or snap.get("name") or ""),
                                      tabs[active] if active >= 0 else None, width - 3 - lead, hints, self.alone)
                s.put(hint_row, 1 + lead, left, curses.A_DIM)
                span = folder_span(left, tabs[active]) if active >= 0 else None
                self.folder_at = (hint_row, 1 + lead + span[0], 1 + lead + span[1]) if span else None
                if hint:
                    s.put(hint_row, width - 2 - len(glyph(hint)), hint, curses.A_DIM)
        s.scr.refresh()

    def draw_tab_menu(self, y: int, hint_row: int, width: int, lead: int) -> None:
        """The open tab menu, or its question, on row y (the row below the tabs, else the last row), and what the
        keys do on the hint row when that is another row."""
        s = self.s
        x0 = 1 + lead
        room = max(1, width - 2 - x0)
        s.fill(y, 0)  # on a short pane the row may hold tabs
        if self.menu is not None:
            self.menu_segs = [Seg(y, g.x + x0, g.text, g.kind, g.index)
                              for g in tab_menu_segs(self.menu.label, self.menu.entries, room)]
            for g in self.menu_segs:
                attr = curses.A_BOLD if g.kind == "entry" else curses.A_DIM
                s.put(g.y, g.x, g.text, attr | (curses.A_REVERSE if g.kind == "entry" and
                                                g.index == self.menu.selected else 0))
            hint = TAB_MENU_KEYS_HINT if self.menu.selected >= 0 else TAB_MENU_HINT
        elif self.prompt is not None:
            p = self.prompt
            hint = TAB_ASK.get(p.kind, "")
            if p.kind == "close":
                rows = max(1, hint_row - y) if hint_row > y else 1
                lines = wrap_words(p.title, room, True)
                self.close_cut = len(lines) > rows or (hint_row <= y and len(lines) > 0 and
                                                       text_width(f"{hint} · {p.title}") > room)
                if self.close_cut:
                    lines = lines[:max(1, rows)]
                    hint = CLOSE_CUT
                for i, line in enumerate(lines if hint_row > y else [f"{hint} · {p.title}"]):
                    s.fill(y + i, 0)
                    s.put(y + i, x0, clip(line, room), curses.A_BOLD if hint_row > y else ask_attr())
            else:
                typed = f"{p.title} {p.text}_"
                s.put(y, x0, typed if text_width(typed) <= room else "…" + typed[-max(1, room - 1):], ask_attr())
        else:
            return
        if 0 <= hint_row != y:
            s.put(hint_row, x0, clip(hint, room), curses.A_DIM if self.menu is not None else ask_attr())

    def open_tab_menu(self, snap: dict, address: str, keys: bool = False,
                      at: Optional[Tuple[int, int]] = None) -> bool:
        """A tab's menu (tab_menu_entries). From a right click on a tab or in the view: a popup with its top-left
        corner at `at` (the window's column and line), alone (owner, 26 Nov: the line below the tabs goes when the
        popup goes; tmux tells nothing when a menu is cancelled, so that line is not drawn for it). Returns True for
        a popup shown. Without one (no `at`, tmux could not show it): the menu on the row below the tabs; from a key
        (`keys`: a, Shift+F10) picked with ←→."""
        tab = tab_of(snap, address)
        if tab is None:
            return False
        self.prompt = None
        self.menu = TabMenu(address, tab_label(tab), tab_entries(snap, address), 0 if keys else -1)
        if at is not None:
            args = menu_popup_args(self.menu, at[0], at[1])
            if args and tmux(*args) is not None:
                self.menu = None  # a choice comes as a "pick" line (run_pick)
                forget_press(self.s.scr)  # tmux's menu takes the release: every second right click did nothing
                return True
        return False

    def menu_key(self, key: int, snap: Optional[dict]) -> None:
        """A key in a menu opened by a key: ←→ (h l) move, enter runs, an entry's letter runs it, esc (q) closes;
        any other key does nothing."""
        menu = self.menu
        if menu is None:
            return
        count = len(menu.entries)
        if key in (curses.KEY_LEFT, ord("h")):
            menu.selected = (menu.selected - 1) % count
        elif key in (curses.KEY_RIGHT, ord("l")):
            menu.selected = (menu.selected + 1) % count
        elif key in (27, ord("q"), MENU_FKEY):
            self.close_menu()
        elif snap is not None:
            letter = chr(key).lower() if 32 < key < 127 else ""
            pick = menu.selected if key in (curses.KEY_ENTER, 10, 13) else next(
                (i for i, e in enumerate(menu.entries) if letter and e.key == letter), -1)
            if 0 <= pick < count:
                self.run_tab_entry(menu.entries[pick], snap)

    def run_pick(self, action: str, address: str, snap: Optional[dict]) -> None:
        """A choice in the popup: that entry of `address`'s menu as it is now, as a click on it in the row."""
        tab = tab_of(snap, address) if snap is not None else None
        if tab is None:
            self.notice.say("that terminal has ended")
            return
        entries = tab_entries(snap, address)
        entry = next((e for e in entries if e.action == action), None)
        if entry is None:
            self.menu = None
            return
        self.menu = TabMenu(address, tab_label(tab), entries)
        self.run_tab_entry(entry, snap)

    def menu_below(self, x: int) -> Optional[Tuple[int, int]]:
        """Where a tab's popup goes for a right click at column x of this pane: that column of the window, just below
        the tab bar (the row below the tabs stays in sight). None when tmux cannot tell."""
        pane = own_pane()
        box = pane_box(pane) if pane else None
        return (box[0] + x, box[1] + box[2]) if box else None

    def close_menu(self) -> None:
        """The menu or its question went without an action: the keyboard back to the shown terminal."""
        self.menu = self.prompt = None
        focus_view(self.win)

    def handle_menu(self, key: int, snap: Optional[dict], click: Optional[Tuple[int, int, int]]) -> None:
        """While a tab's menu is open: a press on an entry runs it; a right press on a tab opens that tab's menu;
        any other press closes the menu. A key closes it too, and goes on to the terminal with the keys typed after
        it (they were meant for the terminal; none of them may pick an entry); esc only closes."""
        menu = self.menu
        if key != curses.KEY_MOUSE and menu is not None and menu.selected >= 0:  # opened by a key
            self.menu_key(key, snap)
            return
        if key != curses.KEY_MOUSE:  # typed after a right click: meant for the terminal
            self.menu = self.prompt = None
            send_keys_to_view([key] + drain_keys(self.s.scr), self.win)
            self.forward_until = time.monotonic() + FORWARD_GRACE
            return
        if menu is None or snap is None or click is None:
            self.close_menu()
            return
        hit = hit_test(self.layout, click[0], click[1]) if self.layout else None
        index = menu_entry_at([g for g in self.menu_segs if g.y == click[1]], click[0])
        if click[2] == 3 and hit and hit[0] == "tab" and hit[1] < len(snap["tabs"]):
            if self.open_tab_menu(snap, str(snap["tabs"][hit[1]]["address"]), at=self.menu_below(click[0])):
                focus_view(self.win)
        elif click[2] == 1 and index is not None and index < len(menu.entries):
            self.run_tab_entry(menu.entries[index], snap)
        else:
            self.mouse_quiet = time.monotonic() + MOUSE_QUIET  # a double click's second press shows no hints
            self.close_menu()

    def watch_menu(self) -> None:
        """A menu or question goes once another pane has the keyboard (a click there): it would stay on screen, with
        no key to close it. One tmux call a round, only while one is open."""
        pane = own_pane()
        if (self.menu is not None or self.prompt is not None) and pane and pane_active(pane) is False:
            if self.prompt is not None and self.prompt.kind == "close":
                self.notice.say("not closed", bad=False)
            self.menu = self.prompt = None

    def run_tab_entry(self, entry: Entry, snap: dict) -> None:
        """What a tab menu entry does. Rename, move and close ask first, on the menu's row; this pane takes the
        keyboard for the answer."""
        menu = self.menu
        self.menu = None
        tab = tab_of(snap, menu.address) if menu else None
        if menu is None or tab is None:
            self.notice.say("that terminal has ended")
            focus_view(self.win)
            return
        label = str(tab.get("label") or menu.address)
        self.mouse_quiet = time.monotonic() + MOUSE_QUIET
        if entry.action == "new":
            self.plus(snap)
            focus_view(self.win)
            return
        if entry.action == "right":
            self.open_right(snap, menu.address, tab)
            return
        if entry.action == "files":
            self.open_files(tab)
            return
        if entry.action == "say":
            self.read_aloud(menu.address)
            focus_view(self.win)
            return
        if entry.action == "sort":  # the dragged order goes: by name again, in every window
            try:
                write_order(str(snap.get("group") or ""), None, self.state)
            except OSError:
                self.notice.say("the order could not be changed")
            self.dropped = None
            poke_engine(self.win)
            focus_view(self.win)
            return
        if entry.action == "rename":
            self.prompt = Prompt("rename", f"rename {label} to:", label, address=menu.address,
                                 key="term:" + menu.address, own=str(tab.get("own") or label))
        elif entry.action == "move":
            self.prompt = Prompt("move", f"move {label} to space:", address=menu.address)
        elif entry.action == "close":
            self.prompt = close_question(tab)
            # from a menu opened by a key the d may be a letter of a word typed here: its y is not taken
            self.asked_at = time.monotonic() if menu.selected >= 0 else float("-inf")
        else:
            return
        focus_pane("tabs", self.win)

    def handle_prompt(self, key: int, snap: Optional[dict], shown: str) -> None:
        """Keys while a tab's question is open. Close: CLOSE_YES closes, any other key or a press cancels; asked from
        a menu opened by a key, CLOSE_YES does nothing for DELETE_HOLD (a y typed with the d, in a word). Rename and
        move: typed text (plain ASCII), backspace, ctrl+U clears, enter does it, esc or a press cancels."""
        prompt = self.prompt
        if prompt is None:
            return
        if key == curses.KEY_MOUSE:  # a press cancels: a double click's second press then shows no hints
            self.mouse_quiet = time.monotonic() + MOUSE_QUIET
        if prompt.kind == "close":
            if not is_yes(key) or snap is None:
                self.notice.say("not closed", bad=False)
                self.close_menu()
                return
            tab = tab_of(snap, prompt.address)
            if tab is None:
                self.notice.say("that terminal has ended")
                self.close_menu()
                return
            now = time.monotonic()
            if yes_waits(self.close_cut, self.asked_again, now) or yes_waits(False, self.asked_at, now, DELETE_HOLD):
                return  # the list is not all on screen, it changed a moment ago, or a key just asked: nothing yet
            again = changed_question(prompt, close_question(tab))
            if again is not None:  # what ends changed since the question: ask again
                self.prompt = again
                self.asked_again = time.monotonic()
                return
            self.prompt = None
            self.close_tabs(prompt, snap)
            return
        if key in (curses.KEY_ENTER, 10, 13):
            self.prompt = None
            if prompt.kind == "rename" and snap is not None:
                self.rename_tab(prompt, snap)
            elif prompt.kind == "move":
                self.move_tab(prompt, snap)
            focus_view(self.win)
        elif key in (27, curses.KEY_MOUSE):
            self.close_menu()
        elif key in (curses.KEY_BACKSPACE, 127, 8):
            prompt.text = prompt.text[:-1]
        elif key == 21:  # ctrl+U: clear the line (a rename starts with the current name filled in)
            prompt.text = ""
        elif 32 <= key < 127 and len(prompt.text) < 200:
            prompt.text += chr(key)

    def rename_tab(self, prompt: Prompt, snap: dict) -> None:
        """A display name for the terminal (names.json), as the sidebar's rename: refused when another terminal
        shows it already."""
        taken = [name for address, name in snapshot_names(snap).items() if address != prompt.address]
        what, value = plan_rename(prompt.text, prompt.own, taken)
        if what == "bad":
            self.notice.say("rename: " + value)
            return
        try:
            change_names({prompt.key: value}, self.state)
        except OSError as exc:
            self.notice.say("rename: " + describe_error(exc))

    def busy(self, text: str, snap: Optional[dict]) -> None:
        """Say what the bar waits for, drawn now: the call to hc that follows runs in the loop, which draws nothing
        and reads no key until hc answers (seconds for a server far away, up to its time limit for one that does not
        answer). After the call: drop_typed, so what was pressed, typed or pasted meanwhile does not act all at
        once."""
        self.notice.say(text, bad=False)
        self.draw(snap, current_target(self.win))

    def move_tab(self, prompt: Prompt, snap: Optional[dict]) -> None:
        """The terminal's label "space" (as the sidebar's m); the engine reads labels again at once."""
        name = prompt.text.strip()
        if not name:
            return
        if not valid_space_name(name):
            self.notice.say("not a usable space name")
            return
        self.busy("moving…", snap)
        try:
            run_hc("label", prompt.address, "space=" + name)
        except Exception as exc:  # noqa: BLE001
            self.notice.say("move: " + describe_error(exc))
            return
        finally:
            drop_typed(self.s.scr)
        self.notice.clear()
        poke_engine(self.win, full=True)

    def close_tabs(self, prompt: Prompt, snap: dict) -> None:
        """End the tab's terminal and those that end with it (end_all, as the sidebar's End terminal), drop
        their display names, then show the next tab when the shown one closed (the one shown after the ends: a
        pick meanwhile wins). One that could not be ended still runs: it keeps its name, and the view when it is
        shown. On a full disk it goes to its end all the same: what could not be ended is said, else that the next
        tab could not be saved, and the view gets the keyboard (the terminal it showed has ended; left in the bar,
        what is typed for a terminal would be the bar's keys)."""
        addresses = prompt.data
        self.notice.say(f"closing {len(addresses)} terminal{'s' if len(addresses) != 1 else ''}…", bad=False)
        self.draw(snap, current_target(self.win))
        gone, failed = end_all(addresses)
        drop_typed(self.s.scr)  # pressed, typed or pasted while they ended: not the bar's keys now
        try:
            if gone:
                change_names({"term:" + a: "" for a in gone}, self.state)
        except OSError:
            pass
        try:
            poke_engine(self.win)
        except OSError:
            pass  # a full disk: the engine lists what ended at its next round
        order = [str(t.get("address", "")) for t in snap["tabs"]]
        shown = current_target(self.win)
        after = tab_after_close(order, gone, shown)
        self.notice.clear()
        if failed:
            self.notice.say(f"close: {len(failed)} of {len(addresses)} failed, " + failed[0])
        if after != shown:
            try:
                show(after, self.win, tab_title(snap, after) if after else NO_TITLE)
            except OSError as exc:
                unsaved(self.notice, exc, "tabs", self.win, keep=True)  # said, unless a failed end is
        focus_view(self.win)

    def check_ask(self, snap: Optional[dict], shown: str) -> None:
        """The window's request file "ask", read once (take_ask). A line "menu <x> <y>", a right click in the view
        (hcgui.tmux.conf writes it): the shown terminal's tab menu, here, with the keyboard, as a right click on its
        tab, and at the pointer (parse_menu_ask); "menu key" (Shift+F10 there): that menu picked with ←→. A line
        "pick <action> <address>": a choice in the popup (run_pick). A line "notice <text>" (the view relay,
        ask_notice: a drop that was not sent) or "info <text>" (a drop being sent, or sent after the tab bar said so): the last of them as a notice, an error or not, after the
        menu, so the menu does not clear it."""
        if not (self.win / "ask").exists():
            return
        lines = take_ask(self.win)
        asked = parse_menu_ask(lines)
        if asked is not None:
            if snap is None or tab_of(snap, shown) is None:
                self.notice.say("nothing shown", bad=False)
            else:
                self.notice.clear()
                at = (asked[1][0], asked[1][1] + 1) if asked[1] else None  # just below the pointer
                if not self.open_tab_menu(snap, shown, keys=asked[0] == "key", at=at):
                    focus_pane("tabs", self.win)  # the row below the tabs takes the keyboard
        pick = parse_pick(lines)
        if pick is not None:
            self.run_pick(pick[0], pick[1], snap)
        notices = [(line.startswith(ASK_NOTICE), line.split(" ", 1)[1].strip()) for line in lines
                   if line.startswith((ASK_NOTICE, ASK_INFO))]
        if notices and notices[-1][1]:
            self.notice.say(notice_line(notices[-1][1]), bad=notices[-1][0])

    def rows_goal(self) -> int:
        """TAB_ROWS; while Close's question is open, as many rows as it needs (up to CLOSE_ROWS), so the whole list
        of what ends is on screen before y."""
        p = self.prompt
        if p is None or p.kind != "close":
            return TAB_ROWS
        room = max(1, self.s.size()[1] - 3 - (1 if self.alone else 0))
        tab_rows = self.layout.rows if self.layout is not None else 1
        return max(TAB_ROWS, min(CLOSE_ROWS, tab_rows + len(wrap_words(p.title, room, True)) + 1))

    def step(self, snap: dict, shown: str, delta: int) -> None:
        """Previous / next tab. At either end nothing happens: showing the shown tab again would only make the view
        flash."""
        addresses = [str(t.get("address", "")) for t in snap["tabs"]]
        if not addresses:
            return
        if shown in addresses:
            index = max(0, min(len(addresses) - 1, addresses.index(shown) + delta))
            if addresses[index] == shown:
                return
        else:
            index = 0 if delta > 0 else len(addresses) - 1
        show(addresses[index], self.win, tab_title(snap, addresses[index]))

    def open_right(self, snap: dict, address: str, tab: Mapping[str, object]) -> None:
        """"Split right": a shell beside the terminal at `address` (new_right_shell), shown in the right
        pane once the engine lists it (sync_right), with the keyboard. The tab is shown first when it is not:
        before hc is asked for anything (the folder, then the shell), so a terminal picked in the sidebar while hc
        answers stays shown."""
        if right_of(snap, address) or (self.right_focus and time.monotonic() - self.right_since < RIGHT_WAIT):
            self.notice.say("a right pane is there or starting", bad=False)  # a second pick before it is listed
            focus_view(self.win)
            return
        if address != current_target(self.win):
            show(address, self.win, tab_title(snap, address))
        self.busy("starting a shell…", snap)
        folder, start = self.folder_now(tab), str(tab.get("start") or "")
        try:
            try:
                child = new_right_shell(address, folder, self.win)
            except subprocess.CalledProcessError as exc:
                if error_kind(exc) != "spawn_failed" or folder == start:
                    raise
                child = new_right_shell(address, start, self.win)  # that folder has been removed: where it started
        except Exception as exc:  # noqa: BLE001
            self.notice.say("new: " + describe_error(exc))
            focus_view(self.win)
            return
        finally:
            drop_typed(self.s.scr)
        self.notice.clear()
        self.right_focus, self.right_since = child, time.monotonic()
        self.right_look = 0.0
        focus_view(self.win)

    def folder_now(self, tab: Mapping[str, object]) -> str:
        """The folder the terminal of `tab` is active in, asked for now: the engine asks for a tab that is not shown
        only every INFO_SECONDS, on another machine not for all of them, so one shown a moment ago may have an old
        one too. The folder known when there is no answer within FOLDER_WAIT: nothing else happens here meanwhile."""
        address, known = str(tab.get("address") or ""), str(tab.get("cwd") or "")
        if not address:
            return known
        try:
            return parse_folder(run_hc("get", address, "--json", timeout=FOLDER_WAIT)) or known
        except Exception:  # noqa: BLE001 - no answer: the folder known
            return known

    def open_files(self, tab: Mapping[str, object]) -> None:
        """The files window (open_popup) for the folder the terminal of `tab` is active in, on its machine: a click on
        the folder below the tabs, "Files" in a tab's menu, or f. One at a time. The view gets the keyboard first, so
        it has it once the window closes."""
        focus_view(self.win)
        if self.files is not None:
            return
        machine, folder = machine_of(str(tab.get("address") or "")), self.folder_now(tab)
        if not folder.startswith("/"):
            self.notice.say("files: the folder of this terminal is not known")
            return
        pane = own_pane()
        look = window_look(pane) if pane else None
        width = share_of(look.width, FILES_COLUMNS) if look else 0
        title = files_title(short_folder(folder), str(tab.get("server") or machine) if machine != LOCAL else "", width)
        try:
            write_atomic(self.win / FILES_FILE, json.dumps({"machine": machine, "folder": folder}) + "\n")
        except OSError as exc:
            self.notice.say("files: " + describe_error(exc))
            return
        try:
            self.files = open_popup("files", title, width, 0, self.win, BASE, hcgui_env(os.environ))
        except BlockingIOError:
            self.notice.say("files: " + POPUP_BUSY)
            return
        if self.files is None:
            self.notice.say("files: could not open the window")

    def watch_files(self) -> None:
        """The files window has closed: another may open. Its program's failure (error.log), or a window too small for
        tmux's popup, is said."""
        code = self.files.poll() if self.files is not None else None
        if code is None:
            return
        self.files = None
        forget_press(self.s.scr)  # the click that opened it was let go over it
        if code != 0:
            self.notice.say("files: could not open the window")

    def sync_right(self, snap: Optional[dict], shown: str, now: float) -> None:
        """The right pane follows the shown tab: its shell (right_of) shown there, the pane made when missing, and
        closed when the shown tab has none. tmux is asked only when that changed, else every RIGHT_LOOK seconds (a
        pane closed meanwhile comes back). Nothing while the snapshot is missing (loading: it would close the pane)
        or the view is zoomed (a new or closed pane would end the zoom). A shell that could not be shown (a full
        disk) is shown at the next look, also when its target was written: the counter the pane's view waits for
        may be what failed, and nobody picks a second time here (show)."""
        if snap is None or not tmux_enabled():
            return
        want = right_of(snap, shown)
        self.write_head(snap, want)
        if want == self.right_want and now < self.right_look:
            return
        self.right_want, self.right_look = want, now + RIGHT_LOOK
        view = pane_id("view", self.win)
        look = window_look(view) if view else None
        if look is None or look.zoomed:  # looked at again after ZOOM_LOOK, or when the shown tab changes
            self.right_look = now + ZOOM_LOOK
            return
        pane, head = right_panes(self.win)
        if not want or not pane:  # a header without its pane goes too
            if head:
                tmux("kill-pane", "-t", head)
                head = ""
        if not want:
            if pane:
                self.right_width = pane_width(pane) or self.right_width  # made again at that width
                tmux("kill-pane", "-t", pane)
            return
        folder = self.win / RIGHT_DIR
        if not pane or current_target(folder) != want or self.right_unshown:
            try:
                folder.mkdir(exist_ok=True)
            except OSError:
                return
            self.right_unshown = True
            show(want, folder, tab_title(snap, want))
            self.right_unshown = False
            if pane:  # the pane stays and shows another shell
                leave_copy_mode(self.win, pane)
        if not pane or not head:
            env = hcgui_env(os.environ)
            if not pane:
                pane = open_right_pane(self.win, BASE, env, self.right_width, look.pane_width)
            if pane:
                open_head_pane(pane, self.win, BASE, env)
        if self.right_focus and (pane and self.right_focus == want or now - self.right_since > RIGHT_WAIT):
            if pane and self.right_focus == want:
                tmux("select-pane", "-t", pane)
            self.right_focus = ""

    def write_head(self, snap: dict, want: str) -> None:
        """The header's text (right_head_text of the shell shown on the right) to HEAD_FILE when it changed: a new
        shell, a new name or folder."""
        text = right_head_text(snap, want, str(Path.home())) if want else ""
        if text == self.right_head:
            return
        try:
            write_atomic(self.win / RIGHT_DIR / HEAD_FILE, text + "\n")
            self.right_head = text
        except OSError:
            pass

    def plus(self, snap: dict) -> None:
        """A new shell in the current group (the same helper as the sidebar's n), then show it, unless another
        terminal was picked while hc started it (in the sidebar, another program): that pick wins, as what is typed
        now is meant for it. hc may take longer than a double click: what was pressed, typed and pasted in this bar
        while it ran is dropped, and a second press that comes after its answer counts from then (last_plus;
        mouse_quiet for the one after "New terminal" in a tab's menu)."""
        if time.monotonic() - self.last_plus < 0.5:  # one shell per click, also on a double click
            return
        self.last_plus = time.monotonic()
        space = str(snap.get("name") or "") if snap.get("kind") == "space" else ""
        was = current_target(self.win)
        self.busy("starting a shell…", snap)
        try:
            address = new_shell(str(snap.get("machine") or LOCAL), str(snap.get("cwd") or ""), self.win, space)
        except Exception as exc:  # noqa: BLE001
            self.notice.say("new: " + describe_error(exc))
            return
        finally:
            drop_typed(self.s.scr)
            self.last_plus = time.monotonic()
            self.mouse_quiet = self.last_plus + MOUSE_QUIET
        if current_target(self.win) != was:
            self.notice.say(f"started {address}, not shown", bad=False)
            return
        self.notice.clear()
        # not a tab yet: its id and the group's server (the engine writes the full title once it is listed)
        show(address, self.win, window_title(address.rsplit("/", 1)[-1], str(snap.get("server") or "")))

    def pass_on(self, keys: Sequence[int], snap: Optional[dict], shown: str) -> None:
        """`keys` to the shown terminal, with the keyboard; not to an agent that waits for an answer (as
        Sidebar.pass_on)."""
        asks = (snap or {}).get("asks") if (snap or {}).get("shown") == shown else ""
        if asks:
            self.notice.say(NOT_TYPED.format(printable(str(asks))))
        else:
            send_keys_to_view(keys, self.win)

    def handle_key(self, key: int, snap: Optional[dict], shown: str,
                   click: Optional[Tuple[int, int, int]] = None) -> None:
        """One key or press (`click`: the press on_key read already, (x, y, 1 left or 3 right)). Without a snapshot
        (still loading) only z, enter and bringing the sidebar back work. A tab's menu or question takes every key
        while it is open."""
        if key == curses.KEY_MOUSE and click is None:
            click = read_mouse()
            if click is None:
                return
        if self.prompt is not None:
            if key == curses.KEY_MOUSE and time.monotonic() < self.mouse_quiet:
                return  # the second press of the double click that opened the question
            self.handle_prompt(key, snap, shown)
            return
        if self.menu is not None:
            self.handle_menu(key, snap, click)
            return
        if key in (curses.KEY_LEFT, ord("h")):
            if snap is not None:
                self.step(snap, shown, -1)
        elif key in (curses.KEY_RIGHT, ord("l")):
            if snap is not None:
                self.step(snap, shown, 1)
        elif key in (curses.KEY_ENTER, 10, 13, curses.KEY_DOWN):
            focus_view(self.win)
        elif key in (ord("z"), ord("Z")):
            text = zoom_view(self.win)
            if text:
                self.notice.say(text)
        elif key in (ord("c"), ord("C"), ord("o"), ord("O")):
            if self.alone:  # with a sidebar in the window these keys belong to it
                self.open_sidebar(time.monotonic())
        elif key in HELP_KEYS:
            self.notice.say(tab_keys(self.alone), bad=False)
        elif key in (ord(SAY_KEY), ord(SAY_KEY.upper())):
            self.read_aloud("")
        elif key in (ord("f"), ord("F")):
            tab = tab_of(snap, shown)
            if tab is not None:
                self.open_files(tab)
            else:
                self.notice.say("nothing shown", bad=False)
        elif key in (ord(MENU_KEY), ord(MENU_KEY.upper()), MENU_FKEY):  # the shown tab's menu, picked with ←→
            if snap is not None and tab_of(snap, shown) is not None:
                self.open_tab_menu(snap, shown, keys=True)
            else:
                self.notice.say("nothing shown", bad=False)
        elif key == curses.KEY_MOUSE and click is not None:
            hit = hit_test(self.layout, click[0], click[1]) if self.layout else None
            tabs = self.drawn if self.drawn is not None else (snap["tabs"] if snap is not None else [])
            if click[2] == 3:  # the right button: a tab's menu, at the pointer
                if snap is not None and hit and hit[0] == "tab" and hit[1] < len(tabs):
                    if self.open_tab_menu(snap, str(tabs[hit[1]]["address"]), at=self.menu_below(click[0])):
                        focus_view(self.win)  # the popup alone: the keyboard goes back where it is used
            elif hit and hit[0] == "open":
                self.open_sidebar(time.monotonic())
                forget_press(self.s.scr)  # the new sidebar is under the pointer and takes the release
            elif snap is not None and hit and hit[0] == "tab" and hit[1] < len(tabs):
                address = str(tabs[hit[1]]["address"])
                show(address, self.win, tab_title(snap, address))
                focus_view(self.win)
                self.press_tab(snap, tabs, address)
            elif snap is not None and hit and hit[0] == "plus":
                self.plus(snap)
                focus_view(self.win)
            elif self.folder_at is not None and click[1] == self.folder_at[0] \
                    and self.folder_at[1] <= click[0] < self.folder_at[2] and tab_of(snap, shown) is not None:
                if time.monotonic() >= self.mouse_quiet:
                    self.open_files(tab_of(snap, shown) or {})
            elif click[2] == 1 and not hit and time.monotonic() >= self.mouse_quiet:
                # a left click on the bar off the tabs: the key hints (not the second press of a double click whose
                # first ran a menu entry, closed the menu or cancelled a question: tmux sends it here without
                # taking the keyboard back from the view). The line moves: its own second press may be on the folder
                self.mouse_quiet = time.monotonic() + MOUSE_QUIET
                self.show_hints()

    def read_aloud(self, address: str) -> None:
        """p, "Read aloud" (say_again)."""
        text = say_again(self.win, address)
        if text:
            self.notice.say(text, bad=False)

    def show_hints(self) -> None:
        """For NOTICE_SECONDS, the row below the tabs (info_row) shows the space's name, the line about the shown
        terminal with its hc id, and the key hints (owner, 24 Nov). Otherwise it shows that line only."""
        self.notice.clear()
        self.hints_until = time.monotonic() + NOTICE_SECONDS

    def tabs_in_order(self, snap: dict) -> List[dict]:
        """The snapshot's tabs as they are drawn: in a held tab's order (tab_drag), or in a dropped one's until the
        snapshot shows it (or TAB_ORDER_HOLD went by: the save did not take)."""
        tabs = list(snap["tabs"])
        group = str(snap.get("group") or "")
        if self.tab_drag is not None and self.tab_drag.group == group:
            return arranged(tabs, self.tab_drag.order)
        if self.dropped is not None:
            key, order, until = self.dropped
            now_order = [str(t.get("address", "")) for t in tabs]
            if key != group or time.monotonic() >= until or now_order == arranged_addresses(now_order, order):
                self.dropped = None
            else:
                return arranged(tabs, order)
        return tabs

    def press_tab(self, snap: dict, tabs: Sequence[dict], address: str) -> None:
        """A left press on a tab (it is shown already): a drag starts, kept only once the tab moved (drop_tab)."""
        order = [str(t.get("address", "")) for t in tabs]
        if len(order) > 1:
            self.tab_drag = TabDrag(str(snap.get("group") or ""), address, order, list(order), time.monotonic())

    def follow_tab(self, x: int, y: int) -> None:
        """The pointer moved with the tab held: over another tab, the held one goes beside it, before it while the
        pointer is on its left half, after it from its middle on; over "+", the last place. By the half: a narrow
        tab that simply took a wide one's place would still have the pointer over the wide one, and each further
        move would change their places again, back and forth, until the pointer is past the wide one."""
        drag = self.tab_drag
        if drag is None:
            return
        drag.seen = time.monotonic()
        segs = self.layout.segs if self.layout else []
        seg = next((s for s in segs if s.kind in ("tab", "plus") and s.y == y and s.x <= x < s.end), None)
        tabs = self.drawn or []
        if seg is not None and seg.kind == "tab" and seg.index < len(tabs):
            target = str(tabs[seg.index].get("address", ""))
            if target != drag.address and target in drag.order and drag.address in drag.order:
                at, held = drag.order.index(target), drag.order.index(drag.address)
                after = 2 * x >= seg.x + seg.end
                drag.order = moved(drag.order, drag.address, at - (at > held) + after)
        elif seg is not None:
            drag.order = moved(drag.order, drag.address, len(drag.order))

    def drop_tab(self) -> None:
        """The release that ends a drag: a new order is kept (order.json, for every window) and the engine asked
        for a snapshot in it; an unmoved tab (a click) writes nothing."""
        drag, self.tab_drag = self.tab_drag, None
        if drag is None or drag.order == drag.start or not drag.group:
            return
        try:
            write_order(drag.group, drag.order, self.state)
        except OSError:
            self.notice.say("the new order could not be saved")
            return
        self.dropped = (drag.group, drag.order, time.monotonic() + TAB_ORDER_HOLD)
        poke_engine(self.win)

    def note_shown(self, shown: str, now: float) -> None:
        """A terminal newly shown (the window's first, a pick, a switch): the row below the tabs gives all its info
        for NOTICE_SECONDS, as after a click on the bar, then the short line again (owner, 24 Nov: all the info once
        it is shown, then hidden). A notice on that row still comes first (draw)."""
        if shown and shown != self.last_shown:
            self.hints_until = now + NOTICE_SECONDS
        self.last_shown = shown

    # the window without a sidebar ------------------------------------------------------------------------------
    def watch_sidebar(self, now: float) -> None:
        """Run the engine here while this window has no live sidebar (tab_engine_wanted), stop it as soon as one
        has written its pid. Called at every round of the loop."""
        alive = sidebar_alive(self.win)
        if alive:
            self.missing_since = None
        elif self.missing_since is None:
            self.missing_since = now
        missing_for = 0.0 if self.missing_since is None else now - self.missing_since
        self.alone = tab_engine_wanted(alive, missing_for, read_sidebar_state(self.state) == "hidden")
        if self.alone and self.engine is None:
            self.start_engine()
        elif not self.alone and self.engine is not None:
            self.stop_engine()

    def start_engine(self) -> None:
        engine = Engine(self.state, self.win)
        self.engine = engine
        threading.Thread(target=engine.refresh_forever, daemon=True).start()
        threading.Thread(target=engine.drive, args=(autoopen_enabled(),), daemon=True).start()

    def stop_engine(self) -> None:
        if self.engine is not None:
            self.engine.stop()
            self.engine = None

    def open_sidebar(self, now: float) -> None:
        """c or a click on "›": the sidebar back, open and at full height (split_sidebar, one tmux call). "open" is
        written first, so the new sidebar starts with it. Until the new sidebar runs (check_opening) another "›" does
        nothing, so a double click makes one sidebar."""
        if self.opening is not None:
            return
        write_sidebar_state("open", self.state)
        if not split_sidebar(self.win, BASE, hcgui_env(os.environ), read_open_width(self.state)):
            write_sidebar_state("hidden", self.state)
            self.notice.say("could not open the sidebar")
            return
        self.opening = now

    def check_opening(self, now: float) -> None:
        """After "›": done once the new sidebar runs (its pid file), also when it was hidden again before this was seen.
        A sidebar that has not started within OPEN_TIMEOUT seconds is reported, and the state goes back to "hidden"."""
        if self.opening is None:
            return
        if sidebar_alive(self.win) or read_sidebar_state(self.state) == "hidden":
            self.opening = None
        elif now - self.opening >= OPEN_TIMEOUT:
            self.opening = None
            write_sidebar_state("hidden", self.state)
            self.notice.say("could not open the sidebar")

    def refit(self) -> None:
        """Keep the pane TAB_ROWS rows high, exactly (tmux): a resized window is spread over the panes by tmux, and a
        dragged line under the tabs is put back. No tmux call while the height is the one the last sizing left.
        Never while the view is zoomed (a resize would end the zoom): looked at again every ZOOM_LOOK seconds until
        it is not."""
        if not autosize_enabled():
            return
        goal = self.rows_goal()
        if self.s.size()[0] == self.sized_rows and goal == self.rows_aimed:
            return
        now = time.monotonic()
        if self.zoom_look is not None and now - self.zoom_look < ZOOM_LOOK:
            return
        pane = own_pane()
        look = window_look(pane) if pane else None
        if look is None:
            return
        self.zoom_look = now if look.zoomed else None
        if look.zoomed:
            self.sized_rows, self.rows_aimed = self.s.size()[0], goal  # nothing asked again until the size changes
            return
        if look.pane_height == goal:  # tmux has it right; curses has not caught up yet
            self.sized_rows, self.rows_aimed = goal, goal
            return
        after = size_pane(pane, rows=goal)
        self.sized_rows = after.pane_height if after is not None else look.pane_height
        self.rows_aimed = goal

    def on_key(self, key: int, snap: Optional[dict], shown: str) -> None:
        """What the loop got from getch (not -1). A size change is no key: it keeps the notice (the bar's own way
        back to its rows after Close's question is one, and what the answer said must stay), and the next round's
        refit looks at it. A paste (a dropped file) goes into the open question, else on to the view."""
        if key == curses.KEY_RESIZE:
            return
        plain = option_space(self.s.scr, key, self.typed, self.win)
        if plain is None:
            return
        key = plain
        if key == 27:
            pasted = read_paste(self.s.scr)
            if pasted is not None:
                if self.prompt is not None and self.prompt.kind != "close":
                    self.prompt.text = (self.prompt.text + prompt_text(pasted))[:200]
                else:
                    self.menu = self.prompt = None
                    if not paste_to_view(pasted, self.win):
                        self.notice.say("the paste could not be passed on to the terminal")
                return
        if key not in (curses.KEY_MOUSE, curses.KEY_RESIZE) and self.menu is None and self.prompt is None \
                and time.monotonic() < self.forward_until:
            self.forward_until = time.monotonic() + FORWARD_GRACE  # typed on after a key closed the menu, or words
            self.pass_on(typed_on(self.s.scr, key), snap, shown)
            return
        one_key = self.prompt is not None and self.prompt.kind == "close"
        words = read_words(self.s.scr, key, one_key) if self.prompt is None or one_key else []
        if words:  # dictated: no keys of the tab bar (as Sidebar.dictated)
            words = rest_of_words(self.s.scr, words)
            if not one_key:
                self.menu = self.tab_drag = None
                self.forward_until = time.monotonic() + FORWARD_GRACE
                note_words(self.win)
                self.pass_on(words, snap, shown)
            return
        click = None
        if key == curses.KEY_MOUSE and self.tab_drag is not None:  # a tab held: its moves and its release
            event = read_mouse_event()
            what = event[2] if event else ""
            if what == "release":
                self.drop_tab()
                return
            if what == "motion" and time.monotonic() - self.tab_drag.seen < DRAG_IDLE:
                self.follow_tab(event[0], event[1])
                return
            # a key, a new press, or a move after DRAG_IDLE (most likely a new click after a lost release: see
            # mouse_route): the drag ends, the order as it was; the event itself is dropped
            self.tab_drag = None
            return
        if key == curses.KEY_MOUSE:
            click = read_mouse()
            if click is None:
                return  # a button let go: its press already acted, and the notice it set stays
        self.tab_drag = None
        self.notice.clear()
        self.handle_key(key, snap, shown, click)

    def run(self) -> None:
        setup_curses(self.s.scr, right=True, motion=True)  # the right button: a tab's menu; moves: a dragged tab
        self.s.scr.refresh()
        report_drags(self.s.scr, True)  # a held tab follows the pointer
        bracketed_paste(True)  # a paste (a dropped file) is told from typing, and goes on to the view
        self.voice = Voice(self.win, self.state)
        self.voice.start()
        question = QuestionSign("tabs", self.win)
        try:
            while True:
                now = time.monotonic()
                seen = pick_stamp(self.win)  # before reading: a pick meanwhile is not missed
                while self.voice.notices:
                    self.notice.say(*self.voice.notices.popleft())
                snap = read_snapshot(self.win)
                shown = current_target(self.win)
                try:  # a state file that cannot be written (unsaved) ends neither a round nor a key, as in the sidebar
                    self.watch_sidebar(now)
                    self.check_opening(now)
                    self.check_ask(snap, shown)
                    self.sync_right(snap, shown, now)
                except OSError as exc:
                    unsaved(self.notice, exc, "tabs", self.win, keep=True)
                self.watch_files()
                self.note_shown(shown, now)
                self.draw(snap, shown)
                self.pane_title.send(tabs_title(snap, shown))  # after the refresh: curses has written all it holds
                self.refit()
                self.watch_menu()
                question.show(self.prompt is not None)
                key = wait_key(self.s.scr, self.win, seen, now, self.files)
                if key is None:
                    return
                if key != -1:
                    try:
                        self.on_key(key, snap, shown)
                    except OSError as exc:
                        unsaved(self.notice, exc, "tabs", self.win)
        finally:
            report_drags(self.s.scr, False)
            bracketed_paste(False)
            self.voice.stop()
            self.stop_engine()


def start_hidden() -> int:
    """A sidebar started while the state is "hidden" (start.sh always makes three panes) ends at once, without
    drawing: tmux closes its pane, and the tab bar and the view take its columns. start.sh gives the view the
    keyboard."""
    return 0


# The pane's title "hcGUI" (OSC 2), then an empty working directory (OSC 7 with no URL), sent once at the start;
# later titles (PaneTitle) are OSC 2 alone. In an hcGUI window tmux keeps both for the pane (the window shows the
# title of the pane with the keyboard; start.sh cleared Ghostty's folder icon). Run straight in Ghostty, the empty
# OSC 7 makes it forget the shell's folder (1.3, stream_handler reportPwd), so no folder icon shows; the title goes
# first, as an empty OSC 7 also clears a title while none was seen.
PANE_TITLE = f"\033]2;{NO_TITLE}\007\033]7;\007"


class PaneTitle:
    """Sends the window title of this pane (OSC 2) when it changes, never every frame. `sent` starts as what
    claim_pane sent."""

    def __init__(self, fd: int = 1, sent: str = NO_TITLE) -> None:
        self.fd = fd
        self.sent = sent

    def send(self, title: Optional[str]) -> bool:
        """Send `title` unless it is None (not known: the title stays) or was the last one sent. True when it was
        written. Never raises; not a terminal: nothing is written, and it counts as sent."""
        if title is None or title == self.sent:
            return False
        self.sent = title
        try:
            if os.isatty(self.fd):
                os.write(self.fd, title_escape(title))
                return True
        except OSError:
            pass
        return False


def claim_pane(fd: int = 1) -> None:
    """Send PANE_TITLE when `fd` is a terminal. Never raises."""
    try:
        if os.isatty(fd):
            os.write(fd, PANE_TITLE.encode())
    except OSError:
        pass


# ---------------------------------------------------------------------------------------------------------------
# The view relay: a drop reaches a terminal on another machine
# ---------------------------------------------------------------------------------------------------------------
# A file dropped on the window arrives as a paste of its path on this Mac: Ghostty pastes the path (a backslash
# before spaces and other shell signs, several files joined by spaces), bracketed (ESC[200~ ... ESC[201~) when the
# program asked for it, and tmux passes it on to the pane with the keyboard, usually the view (a drop on the sidebar
# or the tab bar is passed on there too: paste_to_view). A terminal on another machine cannot open that path. tmux
# cannot filter what a pane reads, so the view pane runs `hcgui.py view` (relay_view): view.sh in a pseudo terminal
# of the relay's own, every byte passed on unchanged both ways, except Option+Space and such a paste while a terminal
# of another machine is shown: each file is sent there with `hc put`, and the paths there are pasted instead. One
# relay per window, around view.sh, never one per attach: view.sh's switch path (18 ms from a pick to the new attach's first
# byte) gains no process.
PASTE_OPEN = b"\x1b[200~"
PASTE_CLOSE = b"\x1b[201~"
PASTE_CAP = 1 << 20  # bytes of one paste held at most; a longer one passes through unchanged, as it comes
MARKER_HOLD = 0.02  # seconds a possible start of PASTE_OPEN at the end of a read is held (a lone esc key, at most)
PASTE_IDLE = 1.0  # seconds a paste may go without a byte before its end marker; then it passes through unchanged
DROP_FILES = 20  # files one drop may name
DROP_TEXT = DROP_FILES * 2 * 1024  # the longest such paste: 20 paths of PATH_MAX (1024) bytes, each byte escaped
PUT_MAX = 8_000_000  # bytes one `hc put` takes (herdr-core 0.1.21: "at most 8 MB per put", exit 6)
PUT_TIMEOUT = 60.0  # seconds for one `hc put`, and for one copy made smaller
# Seconds a whole drop may take (keys typed meanwhile wait): then it goes on as it came, keys and all, and what is
# still being sent is given up. Without it a drop of 20 files on a stalled connection held the keyboard 20 minutes.
DROP_TIMEOUT = PUT_TIMEOUT
DROP_TELL = 0.5  # seconds a drop may take before the tab bar says it is being sent (a quick one says nothing)
# Folders of the account's Library folder (~/Library) that hold the owner's own documents, sent as any other file:
# iCloud Drive, and the folders of cloud storage apps (Dropbox, Google Drive, OneDrive). Compared without case.
LIBRARY_OPEN = frozenset(("mobile documents", "cloudstorage"))
SIPS = "/usr/bin/sips"  # part of macOS
SHRINK_ARGS = ("-s", "format", "jpeg", "-s", "formatOptions", "85")  # a JPEG of quality 85
SHRINK_SIDE = 2576  # pixels a side at most (sips -Z); a smaller image keeps its size: -Z would enlarge it
IMAGE_SUFFIXES = frozenset((".png", ".jpg", ".jpeg", ".heic", ".heif", ".tif", ".tiff", ".gif", ".bmp", ".webp"))
# The characters Ghostty puts a backslash before in a dropped path (Ghostty.Shell.escape, macOS); a landed path is
# pasted the same way, so the program there reads it as it reads a drop.
SHELL_SPECIALS = frozenset("\\ ()[]{}<>\"'`!#$&;|*?\t")
# Those of them that make a shell run or write something when a path is pasted into it as it is: $( ) and backticks,
# ; & | (another command follows), < > (a file written over; <( ) in zsh and bash), ( ) (zsh: x(e:command:)) and !
# (an earlier command line). The others (a space, brackets, quotes) only make the path name something else.
SHELL_RUNS = frozenset("`$;&|<>()!")
RELAY_CHUNK = 65536  # bytes per read, either way
RELAY_QUEUE = 1 << 20  # typed bytes waiting for the inner terminal (or for a drop) beyond which stdin is not read
ASK_NOTICE = "notice "  # a line of the request file "ask": the tab bar shows the rest of the line as a notice
ASK_INFO = "info "  # the same, as a notice that is no error ("drop: sending shot.png to mini")
ASK_LINES = 8  # lines of "ask" taken at once (the latest)


def held_tail(buf: bytes) -> int:
    """How many bytes at the end of `buf` could be the start of PASTE_OPEN (an esc, "esc [", ... up to one byte
    short of it): those are held until the next read shows what they are."""
    for n in range(min(len(PASTE_OPEN) - 1, len(buf)), 0, -1):
        if buf.endswith(PASTE_OPEN[:n]):
            return n
    return 0


class PasteParser:
    """Splits what is typed into the view into plain bytes and bracketed pastes, read by read: a marker may come
    split over several reads. Plain bytes go on at once, except a possible start of PASTE_OPEN at the very end of a
    read, held until the next read or MARKER_HOLD (the relay calls due()). A paste is held until its end marker;
    one over `cap` bytes, or one without a byte for PASTE_IDLE, is given back as plain bytes, unchanged, and not
    treated as a paste any more (its end marker then passes as plain bytes too).

    feed() returns events in order: ("data", bytes) to pass on, ("paste", text) a whole paste without its markers.
    """

    def __init__(self, cap: int = PASTE_CAP) -> None:
        self.cap = cap
        self.partial = b""  # outside a paste: the possible start of PASTE_OPEN that ended the last read
        self.body: Optional[bytearray] = None  # inside a paste: what came after PASTE_OPEN so far
        self.held_since = 0.0  # when `partial` began to be held
        self.last_byte = 0.0  # inside a paste: when its last byte came

    def feed(self, data: bytes, now: float = 0.0) -> List[Tuple[str, bytes]]:
        out: List[Tuple[str, bytes]] = []
        old = self.partial
        buf = old + data
        self.partial = b""
        while buf:
            if self.body is None:
                start = buf.find(PASTE_OPEN)
                if start < 0:
                    keep = held_tail(buf)
                    if len(buf) > keep:
                        out.append(("data", buf[:len(buf) - keep]))
                    self.partial = buf[len(buf) - keep:]
                    break
                if start:
                    out.append(("data", buf[:start]))
                self.body = bytearray()
                buf = buf[start + len(PASTE_OPEN):]
                self.last_byte = now
                continue
            seen = len(self.body)
            self.body += buf
            self.last_byte = now
            end = self.body.find(PASTE_CLOSE, max(0, seen - len(PASTE_CLOSE) + 1))  # the marker may straddle reads
            if end < 0:
                if len(self.body) > self.cap:
                    out.append(("data", PASTE_OPEN + bytes(self.body)))
                    self.body = None
                break
            whole = bytes(self.body[:end])
            out.append(("paste", whole) if len(whole) <= self.cap else ("data", PASTE_OPEN + whole + PASTE_CLOSE))
            buf = bytes(self.body[end + len(PASTE_CLOSE):])
            self.body = None
        if self.partial and not (old and self.partial == old + data):  # a new hold, not the old one grown
            self.held_since = now
        return out

    def deadline(self) -> Optional[float]:
        """When due() has something to give back: the held start of a marker, or a paste gone quiet."""
        if self.body is not None:
            return self.last_byte + PASTE_IDLE
        return self.held_since + MARKER_HOLD if self.partial else None

    def due(self, now: float) -> bytes:
        """What may wait no longer at `now`, as plain bytes: a held possible marker start after MARKER_HOLD, a paste
        without its end marker after PASTE_IDLE (with its start marker, unchanged)."""
        when = self.deadline()
        return self.take() if when is not None and now >= when else b""

    def take(self) -> bytes:
        """Everything held, as it was typed (the relay keeps it while a drop is sent), and start afresh."""
        held = self.partial if self.body is None else PASTE_OPEN + bytes(self.body)
        self.partial, self.body = b"", None
        return held


def raw_event(event: Tuple[str, bytes]) -> bytes:
    """An event of PasteParser.feed as it was typed."""
    kind, payload = event
    return PASTE_OPEN + payload + PASTE_CLOSE if kind == "paste" else payload


def drop_files(text: str, target: str, is_file: Callable[[str], bool] = os.path.isfile) -> Optional[List[str]]:
    """The files of this Mac that a paste (`text`, without its markers) names, when it is a drop to send to the
    shown terminal `target`: that terminal is on another machine, and the paste, without the white space at either
    end, is 1 to DROP_FILES shell words (as Ghostty writes a drop: a backslash before spaces and other signs), each
    the absolute path of an existing regular file here. Anything else (None) is pasted as it came."""
    if not target or machine_of(target) == LOCAL or len(text.strip()) > DROP_TEXT:  # shlex is slow on a long text
        return None
    try:
        words = shlex.split(text.strip())
    except ValueError:  # an open quote: not a drop
        return None
    if not 1 <= len(words) <= DROP_FILES:
        return None
    return words if all(os.path.isabs(w) and is_file(w) for w in words) else None


def name_key(name: str) -> str:
    """A file name as macOS's file system compares it: without case, and the same however its accents are encoded
    (one character or a letter and a combining mark)."""
    return unicodedata.normalize("NFD", name).casefold()


def refused_why(path: str, home: str) -> str:
    """Why the file `path` is never sent with a drop, or "": a hidden file (a name starting with a dot), a file in a
    hidden folder (~/.ssh, ~/.aws, ~/.gnupg, ~/.config, "..": the parts as written, no link followed), or a file in
    the account's Library folder (`home`/Library: Keychains, Cookies, Mail, Messages, the data of apps), except in
    LIBRARY_OPEN. Names are compared as the file system compares them (name_key), and "//" counts as "/", so a
    path spelled otherwise ("/users/ME//library/...") is caught too. So is the same folder under another path:
    macOS has it also below /System/Volumes/Data and below the startup disk's name in /Volumes, and a link may lead
    to it. For that, each folder above the file is compared with the Library folder itself (the same device and
    file number), not by name. A link to a folder inside it is not looked into, as before: a Desktop kept in iCloud
    Drive is sent."""
    parts = [p for p in path.split("/") if p]
    if parts and parts[-1].startswith("."):
        return "a hidden file"
    if any(p.startswith(".") for p in parts):
        return "in a hidden folder"
    library = [name_key(p) for p in home.split("/") if p] + ["library"]
    keys = [name_key(p) for p in parts]
    inside = len(keys) > len(library) and keys[:len(library)] == library
    if inside and not (len(keys) > len(library) + 1 and keys[len(library)] in LIBRARY_OPEN):
        return "in the Library folder"
    try:
        real = os.stat(os.path.join(home, "Library"))
    except (OSError, ValueError):  # no such folder: nothing can be the same
        return ""
    for i in range(1, len(parts)):
        try:
            same = os.path.samestat(os.stat("/" + "/".join(parts[:i])), real)
        except (OSError, ValueError):  # a folder that is not there, or cannot be looked at: nothing below it either
            break
        if same and not (len(parts) > i + 1 and keys[i] in LIBRARY_OPEN):
            return "in the Library folder"
    return ""


def drop_refusal(files: Sequence[str], home: Optional[str] = None) -> str:
    """The notice for a drop that is never sent (refused_why of its first such file), or "" to send it. Why: a
    program on another machine can put text on this Mac's clipboard (OSC 52: tmux's set-clipboard and Ghostty let
    it through, and hc attach passes it on), so a paste of paths is no proof that the owner dropped those files: it
    could name ~/.ssh/id_ed25519. Such a drop is pasted as it came, and the notice says why."""
    home = home if home is not None else os.path.expanduser("~")
    for path in files:
        why = refused_why(path, home)
        if why:
            return f"drop: {os.path.basename(path)} not sent: {why}"
    return ""


def shell_escape(path: str) -> str:
    """A path the way Ghostty pastes a dropped file: a backslash before each of SHELL_SPECIALS."""
    return "".join("\\" + c if c in SHELL_SPECIALS else c for c in path)


def drop_paste(text: str, landed: Sequence[str]) -> bytes:
    """The paste that replaces a drop: the landed paths, shell-escaped, joined by single spaces, with the white
    space the original had at either end, inside the paste markers."""
    lead = text[:len(text) - len(text.lstrip())]
    trail = text[len(text.rstrip()):]
    body = lead + " ".join(shell_escape(p) for p in landed) + trail
    return PASTE_OPEN + body.encode("utf-8", "surrogateescape") + PASTE_CLOSE


class DropError(Exception):
    """Why a file of a drop was not sent: the last part of the notice ("drop: x.png not sent: over 8 MB")."""


def landed_path(raw: str) -> str:
    """Where `hc put --json` says the file landed ({"bytes": N, "path": "..."}); "" for any other answer. A path
    with a control character is no answer either: pasted, an esc in it could end the paste early."""
    try:
        data = json.loads(raw)
    except ValueError:
        return ""
    path = data.get("path") if isinstance(data, dict) else None
    if not isinstance(path, str) or not path or any(ord(c) < 32 or ord(c) == 127 for c in path):
        return ""
    try:
        path.encode("utf-8")  # a lone surrogate ("\ud800" in the JSON) could not be pasted
    except UnicodeEncodeError:
        return ""
    return path


def put_one(path: str, address: str, runner: Callable[..., str]) -> str:
    """`hc put --json <address> <path>`: the path where the file landed on the terminal's machine."""
    try:
        raw = runner("put", "--json", address, path, timeout=PUT_TIMEOUT)
    except subprocess.CalledProcessError as exc:  # hc --json writes its error on stderr; also read stdout
        raise DropError(describe_error(subprocess.CalledProcessError(
            exc.returncode, exc.cmd, output=exc.output, stderr=exc.stderr or exc.output))) from exc
    except Exception as exc:  # noqa: BLE001 - a timeout, hc missing: the notice says it
        raise DropError(describe_error(exc)) from exc
    landed = landed_path(raw)
    if not landed:
        raise DropError("hc's answer was not understood")
    return landed


def image_side(path: str) -> int:
    """The longer side of an image in pixels, as sips reads it; 0 when it cannot tell."""
    try:
        out = subprocess.run([SIPS, "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True,
                             check=False, timeout=PUT_TIMEOUT, stdin=subprocess.DEVNULL).stdout
    except (OSError, subprocess.SubprocessError):
        return 0
    sides = [int(n) for n in re.findall(r"pixel(?:Width|Height): *([0-9]+)", out)]
    return max(sides) if sides else 0


def shrink_image(source: str, copy: str) -> bool:
    """A smaller JPEG copy of an image, made by macOS's sips at `copy`: SHRINK_ARGS, and at most SHRINK_SIDE pixels
    a side (sips -Z, only for a larger image: it would enlarge a smaller one). False when it failed."""
    side = image_side(source)
    fit = ("-Z", str(SHRINK_SIDE)) if side == 0 or side > SHRINK_SIDE else ()
    try:
        done = subprocess.run([SIPS, *SHRINK_ARGS, *fit, source, "--out", copy], capture_output=True, check=False,
                              timeout=PUT_TIMEOUT, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return False
    return done.returncode == 0


def needs_copy(path: str) -> bool:
    """Is `path` an image over PUT_MAX, sent as a smaller copy (put_file)?"""
    try:
        return os.path.getsize(path) > PUT_MAX and os.path.splitext(path)[1].lower() in IMAGE_SUFFIXES
    except OSError:
        return False


def put_file(path: str, address: str, runner: Callable[..., str],
             shrink: Callable[[str, str], bool] = shrink_image, tmp_dir: Optional[str] = None) -> str:
    """Send one file beside the terminal `address`; where it landed. Up to PUT_MAX bytes as it is. A larger image
    (IMAGE_SUFFIXES) goes as a smaller JPEG copy with the same stem, made in a private temp folder (only this user
    may read it; inside `tmp_dir` when given, which the view relay removes when it ends, also while a copy is being
    made or sent) and deleted right after; a larger file of another kind is not sent. Raises DropError."""
    try:
        size = os.path.getsize(path)
    except OSError as exc:
        raise DropError("could not be read") from exc
    if size <= PUT_MAX:
        return put_one(path, address, runner)
    if os.path.splitext(path)[1].lower() not in IMAGE_SUFFIXES:
        raise DropError("over 8 MB")
    try:
        folder = tempfile.mkdtemp(prefix="hcgui-drop-", dir=tmp_dir)  # mode 0700
    except OSError as exc:  # tmp_dir gone: the relay is ending
        raise DropError("over 8 MB, could not be made smaller") from exc
    try:
        small = os.path.join(folder, Path(path).stem + ".jpg")
        if not shrink(path, small) or not os.path.isfile(small):
            raise DropError("over 8 MB, could not be made smaller")
        if os.path.getsize(small) > PUT_MAX:
            raise DropError("over 8 MB, also when made smaller")
        return put_one(small, address, runner)
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def send_drop(files: Sequence[str], address: str, runner: Runner = None,
              shrink: Optional[Callable[[str, str], bool]] = None, tmp_dir: Optional[str] = None,
              cancelled: Callable[[], bool] = lambda: False) -> Tuple[Optional[List[str]], str]:
    """Send each file of a drop beside the terminal `address`, in order: (the landed paths, ""), or (None, the
    notice) at the first file that could not be sent; the drop is then pasted as it came. Files sent before stay
    there. `cancelled` is asked before each file: the relay gave the drop up (DROP_TIMEOUT), send no more."""
    landed: List[str] = []
    for path in files:
        if cancelled():
            return None, f"drop: {os.path.basename(path)} not sent: given up"
        try:
            landed.append(put_file(path, address, runner or run_hc, shrink or shrink_image, tmp_dir))
        except Exception as exc:  # noqa: BLE001 - DropError, or anything else: the original paste goes on
            why = str(exc) if isinstance(exc, DropError) else describe_error(exc)
            return None, f"drop: {os.path.basename(path)} not sent: {why}"
    return landed, ""


def notice_line(text: str) -> str:
    """One line for the request file "ask": no control characters, no character the file cannot hold (a file name
    read with surrogateescape), at most 200 characters."""
    text = text.encode("utf-8", "replace").decode("utf-8")
    return "".join(" " if ord(c) < 32 or ord(c) == 127 else c for c in text)[:200]


def ask_notice(text: str, win: Path = WINDOW, bad: bool = True) -> None:
    """Have the tab bar show `text` as a notice: a line "notice <text>" (an error) or "info <text>" (`bad` False)
    in the window's request file "ask", which the tab bar watches (pick_stamp) and reads once (take_ask). Lines
    already waiting there stay, a "menu" (a right click in the view) too: one short appended write, as tmux's own
    (hcgui.tmux.conf), so neither writer replaces the other's line."""
    append_ask((ASK_NOTICE if bad else ASK_INFO) + notice_line(text), win)


def ask_next(win: Path = WINDOW) -> None:
    """Have the next agent that needs you shown (Engine.check_next), as hcgui.tmux.conf does for alt+space."""
    try:
        append_ask("next", win, NEXT_FILE)
    except OSError:  # the window is closing: nothing to show it in
        pass


def append_ask(line: str, win: Path = WINDOW, name: str = "ask") -> None:
    """One line at the end of the window's request file "ask" (ask_notice), or of `name`."""
    line += "\n"
    fd = os.open(win / name, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(fd, line.encode("utf-8", "replace"))
    finally:
        os.close(fd)


def take_ask(win: Path = WINDOW) -> List[str]:
    """The last ASK_LINES lines of the request file "ask", read once: it is renamed away first, so a request
    written meanwhile is never removed unread. [] when there is none."""
    ask = win / "ask"
    taken = ask.with_name(f".ask.{os.getpid()}.taken")
    try:
        os.replace(ask, taken)
    except OSError:
        return []
    try:
        return [line.strip() for line in read_text(taken).splitlines() if line.strip()][-ASK_LINES:]
    finally:
        try:
            taken.unlink()
        except OSError:
            pass


def exit_code(status: int) -> int:
    """A wait status as a shell gives it: the exit code, or 128 + the signal that ended the program."""
    code = os.waitstatus_to_exitcode(status)
    return code if code >= 0 else 128 - code


@dataclass
class Drop:
    """A drop the view relay is sending (ViewRelay.start_drop)."""

    number: int  # the relay's count: a result of a drop given up (DROP_TIMEOUT) comes back with an old number
    text: str  # the paste without its markers, decoded
    body: bytes  # the paste without its markers, as it came
    target: str  # the terminal shown when it was dropped: the only one it is pasted into
    files: List[str]
    started: float  # time.monotonic()
    tell_at: float  # when the tab bar is told (again) that it is being sent
    told: bool = False  # the tab bar said it is being sent: it then says when it was sent
    cancel: threading.Event = field(default_factory=threading.Event)  # given up: the thread sends no more files
    thread: Optional[threading.Thread] = None

    @property
    def what(self) -> str:
        """The file's name, or how many files: for the notices."""
        return os.path.basename(self.files[0]) if len(self.files) == 1 else f"{len(self.files)} files"


class ViewRelay:
    """The view pane's program, around view.sh (relay_view starts both). Every byte goes on unchanged both ways:
    what view.sh and its `hc attach` write goes to the pane as it is read, what is typed goes to view.sh's terminal
    at once (what that terminal has not taken when another one is picked is thrown away: drop_stale). Only a
    bracketed paste is looked at, when its end marker comes (PasteParser): a drop for a terminal of
    another machine (drop_files; never a hidden file or one in ~/Library: drop_refusal) is sent there in a thread
    (send_drop) while output keeps flowing; keys typed meanwhile wait and follow the new paste, in order, and after
    DROP_TELL the tab bar says the drop is being sent. When a file cannot be sent, or after DROP_TIMEOUT, the paste
    goes on as it came, and the tab bar says why (ask_notice). The paste goes only into the terminal it was dropped
    on: when another one is shown by then (a pick meanwhile), nothing is pasted, and the tab bar says so. The keys
    that wait are kept by the terminal shown when they were typed (held) and go only into that one: those of the
    terminal shown when the drop ends follow it, the others are thrown away.

    Option+Space comes as OPTION_SPACE (hcgui.tmux.conf) and is taken out (option_space).

    Never changed: view.sh, its traps, files and title escapes; view.pid stays a child of view.loop (hcgui.py checks
    that before it ends an attach). The relay holds a key back only when it may start a paste marker, for at most
    MARKER_HOLD."""

    def __init__(self, master: int, child: int, win: Path = WINDOW, fd_in: int = 0, fd_out: int = 1,
                 runner: Runner = None, shrink: Optional[Callable[[str, str], bool]] = None,
                 asks: Optional[Path] = None) -> None:
        self.master, self.child, self.win = master, child, win
        self.asks = asks or win  # the window's folder: notices go to its tab bar (the right pane's view has its own)
        self.fd_in, self.fd_out = fd_in, fd_out
        self.runner, self.shrink = runner, shrink
        self.parser = PasteParser()
        self.typed = Typed()
        self.to_child = bytearray()  # typed bytes view.sh's terminal has not taken yet
        self.stuck_gen: Optional[str] = None  # while that terminal takes no more of them: the pick counter then
        # typed while a drop is being sent, by the terminal shown then: those of the one shown when it ends follow
        # it, in order (end_drop)
        self.held: Dict[str, bytearray] = {}
        self.drop: Optional[Drop] = None  # the drop being sent
        self.drops = 0  # drops started: their numbers
        self.lock = threading.Lock()  # `finished` and `closed`, shared with the sending threads
        self.finished: List[Tuple[int, Optional[bytes], str]] = []  # from the threads: (number, new paste, notice)
        self.closed = False  # the relay's pipes are closed: a thread that ends later must not write to their numbers
        self.scratch: Optional[str] = None  # the relay's temp folder for smaller copies, removed when it ends
        self.stopping = 0  # the signal that ends the relay (SIGHUP, SIGTERM)
        self.resized = False
        self.child_signal = False  # SIGCHLD came: view.sh may have ended
        self.wake_r, self.wake_w = os.pipe()  # signals (set_wakeup_fd): select returns at once
        self.done_r, self.done_w = os.pipe()  # the sending thread is done
        for fd in (self.wake_r, self.wake_w, self.done_r, self.done_w):
            os.set_blocking(fd, False)

    def run(self, attrs: Optional[list] = None) -> int:
        """Relay until view.sh ends (its exit code) or the pane goes (SIGHUP to view.sh's processes). `attrs`: the
        pane's terminal settings before the relay made it raw, set again at the end."""
        handlers = {sig: signal.getsignal(sig) for sig in (signal.SIGHUP, signal.SIGTERM, signal.SIGWINCH,
                                                           signal.SIGCHLD, signal.SIGINT, signal.SIGQUIT,
                                                           signal.SIGTSTP)}
        wakeup = -1
        try:
            for sig in (signal.SIGHUP, signal.SIGTERM):
                signal.signal(sig, self.on_stop)
            signal.signal(signal.SIGWINCH, self.on_resize)
            signal.signal(signal.SIGCHLD, self.on_child)
            for sig in (signal.SIGINT, signal.SIGQUIT, signal.SIGTSTP):  # as view.sh: a stray one never ends the view
                signal.signal(sig, signal.SIG_IGN)
            wakeup = signal.set_wakeup_fd(self.wake_w, warn_on_full_buffer=False)  # a warning would land in the pane
            if attrs is not None:
                try:
                    tty.setraw(self.fd_in, termios.TCSANOW)  # every byte as typed; view.sh's terminal does the rest
                except termios.error:
                    pass
            self.copy_size()  # a resize between the start and the handler above
            return self.loop()
        finally:
            if attrs is not None:
                try:
                    termios.tcsetattr(self.fd_in, termios.TCSANOW, attrs)
                except (termios.error, OSError):
                    pass
            try:
                signal.set_wakeup_fd(wakeup)
            except (ValueError, OSError):
                pass
            for sig, handler in handlers.items():
                if handler is not None:
                    signal.signal(sig, handler)
            self.close()

    def close(self) -> None:
        """The end: view.sh's terminal and the relay's pipes closed, the drop being sent given up, and the temp
        folder removed with any smaller copy still in it. The sending thread is not waited for (the process ends
        now and the thread with it; a sips it started then finds no folder to write to). Once only: a second call
        would close numbers the process may have given to other files since."""
        with self.lock:
            if self.closed:
                return
            self.closed = True
            for fd in (self.master, self.wake_r, self.wake_w, self.done_r, self.done_w):
                try:
                    os.close(fd)
                except OSError:
                    pass
        if self.drop is not None:
            self.drop.cancel.set()
        if self.scratch:
            shutil.rmtree(self.scratch, ignore_errors=True)

    @property
    def busy(self) -> bool:
        """A drop is being sent: what is typed waits (held)."""
        return self.drop is not None

    @property
    def queued(self) -> int:
        """The typed bytes that wait here: for view.sh's terminal to take them, or for the drop being sent, whichever
        terminal they were typed for."""
        return len(self.to_child) + sum(len(keys) for keys in self.held.values())

    def on_stop(self, signum: int, frame: object) -> None:
        self.stopping = signum

    def on_resize(self, signum: int, frame: object) -> None:
        self.resized = True

    def on_child(self, signum: int, frame: object) -> None:
        self.child_signal = True

    def loop(self) -> int:
        while True:
            if self.stopping:
                return self.hang_up(128 + self.stopping)
            if self.resized:
                self.resized = False
                self.copy_size()
            if self.child_signal:
                self.child_signal = False
                code = self.child_ended(block=False)
                if code is not None:
                    return code
            now = time.monotonic()
            self.on_time(now)
            when = self.next_time()
            reads = [self.master, self.wake_r, self.done_r]
            if self.queued < RELAY_QUEUE:
                reads.append(self.fd_in)
            try:
                ready, writable, _ = select.select(reads, [self.master] if self.to_child else [], [],
                                                   None if when is None else max(0.0, when - now))
            except InterruptedError:
                continue
            if self.wake_r in ready:
                self.drain(self.wake_r)
            if self.done_r in ready:
                self.drain(self.done_r)
                self.drop_sent()
            if self.master in ready and not self.from_child():
                code = self.child_ended(block=True)
                return 0 if code is None else code
            if self.fd_in in ready and not self.from_outer():
                return self.hang_up(0)
            if writable or self.to_child:
                self.flush_child()

    def on_time(self, now: float) -> None:
        """What is due at `now`: while a drop is sent, the tab bar told so (after DROP_TELL, then again before the
        notice runs out), or the drop given up (DROP_TIMEOUT: it goes on as it came, and the keys that waited
        follow); else what the parser may hold no longer."""
        drop = self.drop
        if drop is not None:
            if now >= drop.started + DROP_TIMEOUT:
                drop.cancel.set()
                self.end_drop(None, f"drop: {drop.what} not sent: no answer within {DROP_TIMEOUT:g} s", now)
            elif now >= drop.tell_at:
                drop.told = True
                drop.tell_at = now + NOTICE_SECONDS - 1.0
                self.tell(f"drop: sending {drop.what} to {machine_of(drop.target)}; keys wait", bad=False)
        if self.drop is None:
            late = self.parser.due(now)
            if late:
                self.drop_stale()
                self.to_child += late
                self.flush_child()

    def next_time(self) -> Optional[float]:
        """When on_time has something to do; None: nothing until a byte comes."""
        if self.drop is not None:
            return min(self.drop.started + DROP_TIMEOUT, self.drop.tell_at)
        return self.parser.deadline()

    def tell(self, text: str, bad: bool = True) -> None:
        """A notice in the tab bar (ask_notice); a window folder that cannot be written is no reason to stop."""
        try:
            ask_notice(text, self.asks, bad)
        except Exception:  # noqa: BLE001 - the relay goes on without the notice
            pass

    @staticmethod
    def drain(fd: int) -> None:
        try:
            while os.read(fd, 512):
                pass
        except OSError:
            pass

    def copy_size(self) -> None:
        """The pane's size to view.sh's terminal (its programs get SIGWINCH from the kernel when it changed)."""
        try:
            fcntl.ioctl(self.master, termios.TIOCSWINSZ, fcntl.ioctl(self.fd_in, termios.TIOCGWINSZ, b"\0" * 8))
        except OSError:
            pass

    def write_out(self, data: bytes) -> bool:
        """`data` to the pane, all of it. False when the pane has gone."""
        view = memoryview(data)
        while view:
            try:
                n = os.write(self.fd_out, view)
            except BlockingIOError:
                select.select([], [self.fd_out], [], 1.0)
                continue
            except OSError:
                return False
            view = view[n:]
        return True

    def from_child(self) -> bool:
        """What view.sh's terminal wrote, on to the pane. False when that terminal has closed (view.sh ended)."""
        try:
            data = os.read(self.master, RELAY_CHUNK)
        except BlockingIOError:
            return True
        except OSError:
            return False
        if not data:
            return False
        if not self.write_out(data):
            self.stopping = self.stopping or signal.SIGHUP
        return True

    def from_outer(self) -> bool:
        """What was typed, on to view.sh's terminal (or held while a drop is sent, with what was typed before for
        the terminal shown now). False when the pane has gone (end of file, or an error: a closed pane reads so)."""
        try:
            data = os.read(self.fd_in, RELAY_CHUNK)
        except BlockingIOError:
            return True
        except OSError:
            return False
        if not data:
            return False
        data = self.option_space(data)
        if self.busy:
            self.held.setdefault(current_target(self.win), bytearray()).extend(data)
        elif data:
            self.take(self.parser.feed(data, time.monotonic()))
            self.flush_child()
        return True

    def option_space(self, data: bytes) -> bytes:
        """What was typed, with each OPTION_SPACE taken out: the next agent that needs you is asked for, at once, also
        while a drop is sent. After a sign that needs option it is a plain space (Typed.slip)."""
        now = time.monotonic()
        first, *rest = data.split(OPTION_SPACE)
        self.typed.add(first, now)
        out = [first]
        for part in rest:
            if self.typed.slip(now):
                out.append(b" ")
            else:
                ask_next(self.asks)
            self.typed.add(b" " + part, now)
            out.append(part)
        return b"".join(out)

    def take(self, events: Sequence[Tuple[str, bytes]], shown: Optional[str] = None) -> None:
        """Events of the parser: plain bytes go on; a paste goes on as it came, unless it is a drop to send. Then
        everything after it waits until it was sent. `shown`: the shown terminal, when the caller has read it."""
        self.drop_stale()
        for i, event in enumerate(events):
            kind, payload = event
            if kind == "paste" and self.start_drop(payload, events[i + 1:], shown):
                return
            self.to_child += raw_event(event)

    def start_drop(self, body: bytes, behind: Sequence[Tuple[str, bytes]] = (),
                   shown: Optional[str] = None) -> bool:
        """A paste ended: is it a drop to send (drop_files, with the shown terminal: `shown` when the caller has
        read it, "" meaning none; None: read now)? Then a thread sends it, and True; `behind`, the events read with
        it that follow it, and what the parser still holds wait as typed for that terminal. A drop naming a file
        that is never sent (drop_refusal) goes on as it came, with a notice."""
        try:
            text = body.decode("utf-8", "surrogateescape")
            target = current_target(self.win) if shown is None else shown
            files = drop_files(text, target)
            refusal = drop_refusal(files) if files else ""
        except Exception:  # noqa: BLE001 - never a lost paste: it goes on as it came
            return False
        if not files:
            return False
        if refusal:
            self.tell(refusal)
            return False
        if self.scratch is None and any(needs_copy(f) for f in files):
            try:
                self.scratch = tempfile.mkdtemp(prefix="hcgui-view-")  # mode 0700; removed by close
            except OSError:
                pass  # put_file makes its folder in the usual temp folder
        now = time.monotonic()
        self.drops += 1
        drop = Drop(self.drops, text, body, target, list(files), now, now + DROP_TELL)
        drop.thread = threading.Thread(target=self.send, args=(drop,), daemon=True)
        try:
            drop.thread.start()
        except RuntimeError:  # no thread to be had: the paste goes on as it came
            return False
        self.drop = drop
        self.held = {target: bytearray(b"".join(raw_event(e) for e in behind) + self.parser.take())}
        return True

    def send(self, drop: Drop) -> None:
        """The sending thread: (the new paste, "") or (None, the notice) for the main loop (drop_sent), which
        decides what is pasted: the terminal shown may have changed meanwhile."""
        paste: Optional[bytes] = None
        why = f"drop: {drop.what} not sent"
        try:
            landed, why = send_drop(drop.files, drop.target, self.runner, self.shrink, self.scratch,
                                    drop.cancel.is_set)
            if landed is not None:
                paste = drop_paste(drop.text, landed)
        except Exception as exc:  # noqa: BLE001 - the original paste goes on, and the notice says why
            paste, why = None, f"drop: {drop.what} not sent: {describe_error(exc)}"
        finally:
            with self.lock:
                self.finished.append((drop.number, paste, why))
                if not self.closed:
                    try:
                        os.write(self.done_w, b"x")
                    except OSError:
                        pass

    def drop_sent(self) -> None:
        """Back from a sending thread: the drop being sent ends (end_drop). A result of a drop given up at
        DROP_TIMEOUT comes too late: its paste went on as it came then."""
        with self.lock:
            finished, self.finished = self.finished, []
        for number, paste, why in finished:
            if self.drop is not None and number == self.drop.number:
                self.end_drop(paste, why, time.monotonic())

    def end_drop(self, paste: Optional[bytes], why: str, now: float) -> None:
        """The drop being sent ends: the new paste (`paste`), or the original one (None, the notice `why`), goes on,
        then what was typed meanwhile (it may hold another drop). Only into the terminal it was dropped on: when
        another one is shown now (a pick meanwhile, on this machine or another), nothing is pasted and the notice
        says so (before the relay, a paste reached the terminal shown when it was dropped). Of what was typed
        meanwhile only the keys typed while the terminal shown now was shown go on; the others are thrown away,
        enter and all. Away and back keeps them, whatever came for the other terminal meanwhile: tmux itself writes
        there (a focus report, when the keyboard reaches the view with a pick). The shown terminal is read once,
        for the paste, the keys and a second drop among them: a pick between two looks would send one terminal's
        keys behind the other's paste. A drop the tab bar said was being sent says when it was sent."""
        drop, self.drop = self.drop, None
        if drop is None:
            return
        shown = current_target(self.win)
        if shown != drop.target:
            out = b""
            why = (why + "; " if why else "drop: ") + "not pasted: another terminal is shown now"
        else:
            out = paste if paste is not None else PASTE_OPEN + drop.body + PASTE_CLOSE
        if why:
            self.tell(why)
        elif drop.told:
            self.tell(f"drop: {drop.what} sent to {machine_of(drop.target)}", bad=False)
        self.drop_stale()
        self.to_child += out
        typed, self.held = bytes(self.held.get(shown, b"")), {}
        if typed:
            self.take(self.parser.feed(typed, now), shown)
        self.flush_child()

    def flush_child(self) -> None:
        """As much of the typed bytes as view.sh's terminal takes now; the rest when select says it can take more,
        unless another terminal was picked by then (drop_stale)."""
        self.drop_stale()
        while self.to_child:
            try:
                n = os.write(self.master, self.to_child)
            except BlockingIOError:
                if self.stuck_gen is None:
                    self.stuck_gen = read_text(self.win / "gen")
                return
            except OSError:  # that terminal has closed: from_child sees it
                self.to_child.clear()
                break
            if n <= 0:
                return
            del self.to_child[:n]
        self.stuck_gen = None

    def drop_stale(self) -> None:
        """Typed bytes wait here when view.sh's terminal takes no more: nothing is attached, or the attach does not
        read (a paste of some KB then). They were typed for the terminal shown then: once another one is picked
        they are thrown away, as view.sh throws away what the kernel holds of them (flush_input), and never typed
        into the next terminal. In time, as view.sh makes room only after the pick counter moved. Called before
        more is added, so keys typed after the pick are kept. The counter is read only while bytes wait."""
        if self.stuck_gen is not None and read_text(self.win / "gen") != self.stuck_gen:
            self.to_child.clear()
            self.stuck_gen = None

    def child_ended(self, block: bool) -> Optional[int]:
        """view.sh's exit code once it has ended (what it wrote last still goes to the pane); None while it runs."""
        try:
            pid, status = os.waitpid(self.child, 0 if block else os.WNOHANG)
        except ChildProcessError:
            return 0
        if pid == 0:
            return None
        deadline = time.monotonic() + 0.2
        while time.monotonic() < deadline:  # its last words; a program it left behind may hold the terminal open
            try:
                data = os.read(self.master, RELAY_CHUNK)
            except OSError:
                break
            if not data or not self.write_out(data):
                break
        return exit_code(status)

    def hang_up(self, code: int) -> int:
        """The pane has gone (or the relay was told to end): SIGHUP to view.sh and everything it started (its process
        group: view.sh runs it all in its own), as closing the pane did before the relay; then the relay ends (run
        closes view.sh's terminal)."""
        try:
            os.killpg(self.child, signal.SIGHUP)
        except OSError:
            pass
        return code


def start_child(argv: Sequence[str], attrs: Optional[list], size: Optional[bytes]) -> None:
    """In the new process of os.forkpty: the terminal settings and size of the pane (as view.sh had them when it
    ran in the pane itself), the signals back to their defaults (the relay's, and Python's own SIG_IGN for SIGPIPE
    and SIGXFSZ, would carry over to view.sh and hc), then `argv`. Never returns."""
    try:
        if attrs is not None:
            termios.tcsetattr(0, termios.TCSANOW, attrs)
        if size is not None:
            fcntl.ioctl(0, termios.TIOCSWINSZ, size)
        for sig in (signal.SIGINT, signal.SIGQUIT, signal.SIGTSTP, signal.SIGPIPE, signal.SIGXFSZ, signal.SIGHUP,
                    signal.SIGTERM, signal.SIGWINCH, signal.SIGCHLD):
            signal.signal(sig, signal.SIG_DFL)
        os.execv(argv[0], list(argv))
    except BaseException as exc:  # noqa: BLE001 - the pane says why, and this process ends
        try:
            os.write(2, f"hcGUI view: cannot start {argv[0]}: {exc}\r\n".encode("utf-8", "replace"))
        except OSError:
            pass
    os._exit(127)


def relay_view(child: Optional[Sequence[str]] = None, win: Path = WINDOW) -> int:
    """`hcgui.py view`, the view pane's program: `child` (view.sh) in a pseudo terminal of its own behind a
    ViewRelay, which ends with view.sh's exit code. Not in a terminal (nothing to relay), or no pseudo terminal to
    be had: view.sh runs in this process's place, as before the relay (a drop then reaches it unchanged)."""
    argv = list(child) if child else ["/bin/sh", str(BASE / "view.sh")]
    if not os.isatty(0):
        os.execv(argv[0], argv)
    try:
        attrs: Optional[list] = termios.tcgetattr(0)
    except termios.error:
        attrs = None
    try:
        size: Optional[bytes] = fcntl.ioctl(0, termios.TIOCGWINSZ, b"\0" * 8)
    except OSError:
        size = None
    try:
        pid, master = os.forkpty()
    except OSError:
        os.execv(argv[0], argv)
    if pid == 0:
        start_child(argv, attrs, size)
    os.set_inheritable(master, False)
    os.set_blocking(master, False)
    return ViewRelay(master, pid, view_dir(win), asks=win).run(attrs)


def view_dir(win: Path = WINDOW) -> Path:
    """The folder of this view's own files (target, gen, title, view.pid): the window's, or for the right pane's view
    HCGUI_VIEW_DIR (view.sh reads the same setting)."""
    value = os.environ.get("HCGUI_VIEW_DIR", "")
    return Path(value) if value else win


class RightHead:
    """The right pane's header (HEAD_ROLE, above it): a blank row, then its shell's name · folder (HEAD_FILE, which
    the tab bar writes) and HEAD_CLOSE at the right. HEAD_CLOSE, a right press here or a right click in the shell
    (hcgui.tmux.conf writes HEAD_ASK_LINE to the file "ask" of the right pane's folder): Close's question, here, in
    the header made as high as the question needs. CLOSE_YES ends the shell and those that end with it (after
    DELETE_HOLD, as the sidebar's End terminal; not while the question is cut, which its last rows then say:
    HEAD_CUT); any other key or press cancels and gives the shell the keyboard.
    Without a question a press gives the shell the keyboard, and a key typed here goes on to it."""

    def __init__(self, scr: "curses.window", folder: Path, win: Path) -> None:
        self.s = Screen(scr)
        self.folder, self.win = folder, win
        self.text: Optional[str] = None
        self.close_x = -1
        self.prompt: Optional[Prompt] = None
        self.asked_at = 0.0
        self.cut = False  # the question did not fit: y waits (yes_waits)
        self.asked_rows = (0, 0)  # the width a resize found the question at, and the rows it needed then (resized)

    def question_lines(self, width: int) -> List[str]:
        """The question's rows: what ends, wrapped, then the key."""
        title = self.prompt.title if self.prompt else ""
        return [" " + line for line in wrap_words(title, max(1, width - 3), True)] + [f" {CLOSE_YES} closes · any "
                                                                                       "other key cancels"]

    def draw(self) -> None:
        s = self.s
        s.scr.erase()
        height, width = s.size()
        if self.prompt is not None:
            lines = self.question_lines(width)
            self.cut = len(lines) > height
            asks = len(lines) - 1  # the first row that says what the keys do
            # Cut, CLOSE_YES does nothing: the last rows say so. Not in a header of one row: it was just asked to
            # grow (ask_close), unless the question is too long for a header of any height.
            if self.cut and (height > 1 or len(lines) > HEAD_MAX_ROWS):
                said = [" " + line for line in wrap_words(HEAD_CUT, max(1, width - 3))][:max(1, height - 1)]
                asks = max(0, height - len(said))
                lines = lines[:asks] + said
            for y, line in enumerate(lines[:height]):
                s.put(y, 0, line, ask_attr() if y >= asks else curses.A_BOLD)
        else:
            line, self.close_x = head_line(self.text or "", width)
            y = min(HEAD_ROWS, height) - 1
            s.put(y, 0, line, curses.A_BOLD)
            if self.close_x >= 0:
                s.put(y, self.close_x, HEAD_CLOSE, curses.A_DIM)
        s.scr.refresh()

    def size(self, rows: int) -> None:
        """This pane `rows` rows high (the question's, at most HEAD_MAX_ROWS; HEAD_ROWS again after it)."""
        pane = own_pane()
        if pane:
            size_pane(pane, rows=max(HEAD_ROWS, min(HEAD_MAX_ROWS, rows)))

    def ask_close(self) -> None:
        """Close's question for the shell shown below, with the keyboard; nothing when it is not in the tabs."""
        address = current_target(self.folder)
        snap = read_snapshot(self.win)
        tab = tab_of(snap, address) if snap is not None and address else None
        if tab is None:
            return
        self.prompt, self.asked_at = close_question(tab), time.monotonic()
        self.size(len(self.question_lines(self.s.size()[1])))
        pane = own_pane()
        if pane:
            tmux("select-pane", "-t", pane)
        self.draw()

    def end_question(self) -> None:
        self.prompt = None
        self.asked_rows = (0, 0)
        self.size(HEAD_ROWS)
        self.draw()

    def resized(self) -> None:
        """The pane's size changed. An open question was sized for the width it was asked at (ask_close): in a pane
        made narrower it needs more rows, and was called cut, y doing nothing, with rows free to take. So the rows
        it needs now are asked of tmux, once for a width and that number of rows (asked_rows): a window with no
        more rows to give is not asked again at every size change, its own among them."""
        if self.prompt is not None:
            height, width = self.s.size()
            want = (width, min(HEAD_MAX_ROWS, len(self.question_lines(width))))
            if want != self.asked_rows and want[1] != height:
                self.size(want[1])
            self.asked_rows = want
        self.draw()

    def watch(self) -> None:
        """An open question goes, the keyboard left where it is, once the pane below shows another shell (another
        tab with a right pane was picked: it would name the wrong one) or another pane has the keyboard (a click
        there: no key would reach it; as TabBar.watch_menu). One tmux call a round, only while one is open."""
        if self.prompt is None:
            return
        pane = own_pane()
        if current_target(self.folder) != self.prompt.address or pane and pane_active(pane) is False:
            self.end_question()

    def answer(self, key: int) -> None:
        """A key or press while the question is open."""
        prompt = self.prompt
        if prompt is None:
            return
        words = read_words(self.s.scr, key, True)
        if words:  # dictated: no answer, however it starts
            rest_of_words(self.s.scr, words)
            return
        if not is_yes(key):
            self.end_question()
            send_keys_to_view([], self.win, right_pane(self.win))
            return
        if yes_waits(self.cut, self.asked_at, time.monotonic(), DELETE_HOLD):
            return
        snap = read_snapshot(self.win)
        tab = tab_of(snap, prompt.address) if snap is not None else None
        if tab is None:
            self.end_question()
            return
        again = changed_question(prompt, close_question(tab))
        if again is not None:  # what ends changed since the question: ask again, in the rows the new list needs
            self.prompt, self.asked_at = again, time.monotonic()
            self.size(len(self.question_lines(self.s.size()[1])))
            self.draw()
            return
        self.close(prompt.data)

    def close(self, addresses: Sequence[str]) -> None:
        """End the shell and those that end with it (end_all, as the tab bar's Close), drop their display names
        (not of one that could not be ended: it still runs); the tab bar then closes this pane and the shell's
        (sync_right). The keyboard goes to the view. What was typed here while they ended is dropped: the loop
        would pass it on to the right shell, enter included, to the one that could not be ended or to another
        tab's. The header asks for no paste markers, so a paste is known only by what still comes (WORDS_QUIET)."""
        self.prompt = None
        self.s.scr.erase()
        self.s.put(min(HEAD_ROWS, self.s.size()[0]) - 1, 0, " closing…", curses.A_DIM)
        self.s.scr.refresh()
        gone, failed = end_all(addresses)
        drop_typed(self.s.scr, WORDS_QUIET)
        try:
            if gone:
                change_names({"term:" + a: "" for a in gone})
        except OSError:
            pass
        try:
            if failed:
                ask_notice(f"close: {len(failed)} of {len(addresses)} failed, " + failed[0], self.win)
            poke_engine(self.win)
        except OSError:
            pass  # a full disk: the engine lists what ended at its next round
        focus_view(self.win)
        self.end_question()

    def press(self, x: int, y: int, button: int) -> None:
        if self.prompt is not None:
            self.answer(curses.KEY_MOUSE)
        elif button == 3 or (self.close_x >= 0 and abs(x - self.close_x) <= 1
                             and y == min(HEAD_ROWS, self.s.size()[0]) - 1):
            self.ask_close()
        else:
            send_keys_to_view([], self.win, right_pane(self.win))

    def run(self) -> None:
        setup_curses(self.s.scr, right=True)
        self.s.scr.timeout(HEAD_LOOK_MS)
        while True:
            self.watch()  # first: a right click in another shell, now shown below, asks for that one
            if HEAD_ASK_LINE in take_ask(self.folder) and self.prompt is None:  # a right click in the shell
                self.ask_close()
            text = read_text(self.folder / HEAD_FILE)
            if text != self.text:
                self.text = text
                if self.prompt is None:
                    self.draw()
            key = self.s.scr.getch()
            if key == -1:
                continue
            if key == curses.KEY_RESIZE:
                self.resized()
            elif key == curses.KEY_MOUSE:
                click = read_mouse()
                if click is not None:
                    self.press(*click)
            elif self.prompt is not None:
                self.answer(key)
            else:  # meant for the shell
                send_keys_to_view(typed_on(self.s.scr, key), self.win, right_pane(self.win))


def run_head() -> int:
    """`hcgui.py head`: the right pane's header (RightHead), with the right pane's folder (HCGUI_VIEW_DIR)."""
    setup_locale()
    os.environ.setdefault("ESCDELAY", "25")
    try:
        curses.wrapper(lambda scr: RightHead(scr, view_dir(), WINDOW).run())
    except KeyboardInterrupt:
        pass
    except Exception:
        log_error("head")
        raise
    return 0


class ListWindow:
    """A window over hcGUI (a tmux popup, open_popup) with a list in it: the files (FilesWindow), a team (TeamWindow),
    the roles (RoleList). One row is selected; enter or a click acts on it (`enter`), which may set `done`: the window
    closes. A click acts when the button is let go on the row it was pressed on: the window would be gone before the
    release, which then went to the pane below. For the same reason a click that closes the window does so only
    MOUSE_QUIET later (`leave_at`): a double click's second click would show another terminal."""

    HINTS: Tuple[str, ...] = ()  # the keys: the longest that fits is drawn on the last line
    HEAD = 0  # the lines above the list
    LETTERS = True  # do j, k, g, G and q move and close? Not in a list where a letter jumps
    CLOSES = True  # is hcGUI below it once it is done? Not below the roles: they go back to the team

    def __init__(self, scr: "curses.window", win: Path = WINDOW) -> None:
        self.s = Screen(scr)
        self.win = win
        self.at = ""  # the selected row's key (key_of)
        self.index = 0  # and where it was, for when that row has gone
        self.top = 0  # the first row drawn
        self.notice = Notice()
        self.done = False
        self.leave_at = 0.0  # after a click that closes it: when
        self.held: Optional[str] = ""  # the row the left button was pressed on; None: one curses did not tell
        self.down = False  # a button was pressed and its release not seen
        self.clicked = (-1, 0.0)  # the screen row just clicked: a double click's second click does nothing, until then
        self.quiet = time.monotonic() + MOUSE_QUIET  # the second press of the double click that opened the window

    # what a list is ----------------------------------------------------------------------------------------------
    def listed(self) -> List[Any]:
        """The rows, top to bottom."""
        raise NotImplementedError

    def key_of(self, row: Any) -> str:
        """What tells a row from the others; "" for a line that cannot be selected (a heading)."""
        raise NotImplementedError

    def enter(self, row: Any) -> None:
        """Enter or a click on a row."""
        raise NotImplementedError

    def other_key(self, key: int, rows: List[Any]) -> None:
        """A key that neither moves nor closes."""

    def take(self) -> bool:
        """Between two keys: what came in meanwhile; is there something new to draw?"""
        return False

    def draw(self) -> None:
        raise NotImplementedError

    # rows ------------------------------------------------------------------------------------------------------
    def room(self) -> int:
        """The lines the list has: all but those above it (HEAD) and the last, which has the keys."""
        height = self.s.size()[0]
        return max(0, height - self.HEAD - 1) if height > 1 else height

    def picks(self, rows: Sequence[Any]) -> List[int]:
        return [i for i, row in enumerate(rows) if self.key_of(row)]

    def rows(self) -> List[Any]:
        """The rows, with the selected one still among them. Two files whose names are no text can read the same: the
        one at the selected place counts, not the first."""
        rows = self.listed()
        if not (self.at and self.index < len(rows) and self.key_of(rows[self.index]) == self.at):
            self.select(rows, next((i for i, r in enumerate(rows) if self.at and self.key_of(r) == self.at), self.index))
        return rows

    def select(self, rows: Sequence[Any], index: int) -> None:
        """Select the row at `index`, or the nearest that can be."""
        self.index = min(self.picks(rows), key=lambda i: abs(i - index), default=0)
        self.at = self.key_of(rows[self.index]) if rows else ""

    def move(self, rows: Sequence[Any], step: int) -> None:
        """`step` rows on, headings not counted."""
        picks = self.picks(rows)
        if picks:
            at = picks.index(self.index) if self.index in picks else 0
            self.select(rows, picks[max(0, min(len(picks) - 1, at + step))])

    def page(self, rows: Sequence[Any], lines: int) -> None:
        """A page of `lines` on (or back): as far as every row between is on one of the two screens; one row at least."""
        picks = self.picks(rows)
        if lines > 0:
            after = [i for i in picks if i > self.index]
            to = [i for i in after if self.last_line(rows, i) <= self.index + lines][-1:] or after[:1]
        else:
            before = [i for i in picks if i < self.index]
            to = [i for i in before if i >= self.index + lines][:1] or before[-1:]
        if to:
            self.select(rows, to[0])

    def last_line(self, rows: Sequence[Any], index: int) -> int:
        """The last row that belongs to the one at `index`."""
        return index

    def scroll(self, rows: Sequence[Any]) -> None:
        """Set `top`, so the selected row is on screen, with the headings above the first one."""
        room = self.room()
        first = self.index if any(i < self.index for i in self.picks(rows[:self.index])) else 0
        top = max(self.last_line(rows, self.index) - room + 1, min(self.top, first, max(0, len(rows) - room)))
        self.top = max(0, min(top, self.index))

    def wheel(self, lines: int) -> None:
        """Scroll; the selected row stays on screen."""
        rows, room = self.rows(), max(1, self.room())
        self.top = max(0, min(self.top + lines, len(rows) - room))
        inside = [i for i in self.picks(rows) if self.top <= i < self.top + room]
        inside = [i for i in inside if self.last_line(rows, i) < self.top + room] or inside
        if inside and self.index not in inside:
            self.select(rows, inside[0] if self.index < self.top else inside[-1])

    def draw_keys(self) -> None:
        """The last line: the notice, else the keys."""
        height, width = self.s.size()
        if height > 1:
            notice = self.notice.current()
            hint = next((h for h in self.HINTS if len(h) <= width - 2), "")
            self.s.put(height - 1, 1, clip(notice, max(1, width - 2)) if notice else hint,
                       curses.A_BOLD if notice and self.notice.bad else curses.A_DIM)

    # keys and clicks -------------------------------------------------------------------------------------------
    def on_key(self, key: int) -> None:
        """One key or mouse event. A paste (a dropped file) is no key: its letters would act. Nor is a key curses has
        no name for (shift+enter, option+↓): an esc with more behind it, dropped whole; esc alone closes."""
        if key == curses.KEY_RESIZE:
            return
        if key == curses.KEY_MOUSE:
            if self.leave_at:
                read_mouse_event()
            else:
                self.mouse()
            return
        if self.leave_at:  # pasted at once: the terminal's (a key is not: enter would send a draft there)
            pasted = read_paste(self.s.scr) if key == 27 else None
            if pasted is not None and self.CLOSES:
                paste_to_view(pasted, self.win)
            self.done = True
            return
        if key == 27:
            self.done = read_paste(self.s.scr) is None and not [k for k in drain_keys(self.s.scr) if k != 27]
            return
        self.notice.clear()
        rows = self.rows()
        page = max(1, self.room() - 1)
        moves = {curses.KEY_DOWN: 1, curses.KEY_UP: -1, curses.KEY_HOME: -len(rows), curses.KEY_END: len(rows)}
        if self.LETTERS:
            moves.update({ord("j"): 1, ord("k"): -1, ord("g"): -len(rows), ord("G"): len(rows)})
        if self.LETTERS and key == ord("q"):
            self.done = True
        elif key in moves:
            self.move(rows, moves[key])
        elif key in (curses.KEY_NPAGE, curses.KEY_PPAGE):
            self.page(rows, page if key == curses.KEY_NPAGE else -page)
        elif key in (curses.KEY_ENTER, 10, 13):
            if rows and self.key_of(rows[self.index]):
                self.enter(rows[self.index])
        else:
            self.other_key(key, rows)

    def mouse(self) -> None:
        """One mouse event. macOS's curses has no name for the wheel turned down: an event it cannot give. Nor for a
        press after one that was let go outside the window: it never saw that release and takes the press for a move.
        So the first such event after a press without a release (`down`) may be a press, on a row it does not tell
        (`held` None): it scrolls nothing, and a release right after it is a click where it happens."""
        try:
            _, _, y, _, buttons = curses.getmouse()
        except curses.error:
            if self.down:
                self.down, self.held = False, None
            else:
                self.held = ""
                self.wheel(FILES_WHEEL)
            return
        if buttons & (curses.BUTTON1_PRESSED | curses.BUTTON2_PRESSED | curses.BUTTON3_PRESSED):
            self.down = True
        elif buttons & (curses.BUTTON1_RELEASED | curses.BUTTON2_RELEASED | curses.BUTTON3_RELEASED):
            self.down = False
        if buttons & curses.BUTTON4_PRESSED:
            self.wheel(-FILES_WHEEL)
        elif buttons & getattr(curses, "BUTTON5_PRESSED", 0):
            self.wheel(FILES_WHEEL)
        elif buttons & (curses.BUTTON1_PRESSED | curses.BUTTON1_RELEASED):
            rows, now, line = self.rows(), time.monotonic(), y - self.HEAD
            row = rows[self.top + line] if 0 <= line < self.room() and self.top + line < len(rows) else None
            at = self.key_of(row) if row is not None else ""
            if buttons & curses.BUTTON1_PRESSED:
                again = y == self.clicked[0] and now < self.clicked[1]
                self.held = at if now >= self.quiet and not again else ""
                if self.held:
                    self.select(rows, self.top + line)
                return
            held, self.held = self.held, ""
            if at and held in (at, None):
                self.select(rows, self.top + line)
                self.notice.clear()
                self.clicked = (y, now + MOUSE_QUIET)
                self.enter(row)
                if self.done:
                    self.done, self.leave_at = False, now + MOUSE_QUIET

    def run(self) -> None:
        setup_curses(self.s.scr)
        # every button and the wheel: only the wheel turned down may be an event without a name (mouse)
        curses.mousemask(mouse_buttons(True) | curses.BUTTON2_PRESSED | curses.BUTTON2_RELEASED | curses.BUTTON4_PRESSED
                         | getattr(curses, "BUTTON5_PRESSED", 0))
        self.s.scr.refresh()
        bracketed_paste(True)
        try:
            self.loop()
        finally:
            bracketed_paste(False)

    def loop(self) -> bool:
        """Until the window is done; False when its pane has gone."""
        self.draw()
        while not self.done and not (self.leave_at and time.monotonic() >= self.leave_at):
            key = self.s.scr.getch()  # at most LOOP_WAIT_MS
            if key == -1 and terminal_gone():
                return False
            if key != -1:
                self.on_key(key)
            if self.take() or key != -1 or self.notice.text:
                self.draw()
        return True


class FilesWindow(ListWindow):
    """The files window: the tree of `folder` on `machine`, one folder read at a time (files_args) when it is opened,
    each in a thread, so a machine that does not answer never holds the keys. Enter or a click opens and closes a
    folder; on a file it copies the full path and closes the window; c copies any path. The path goes to tmux and,
    with load-buffer -w, from there to the terminal app's clipboard (OSC 52), so also to a laptop's when the window
    runs elsewhere."""

    HINTS = FILES_HINTS

    def __init__(self, scr: "curses.window", machine: str, folder: str, win: Path = WINDOW,
                 runner: Runner = None) -> None:
        super().__init__(scr, win)
        self.machine, self.runner = machine, runner
        self.tree = FileTree(folder)
        self.asked: Dict[str, float] = {}  # folders being read: since when
        self.answers: "queue.SimpleQueue[Tuple[str, List[Tuple[str, bool]], bool, str]]" = queue.SimpleQueue()
        self.pool = concurrent.futures.ThreadPoolExecutor(max_workers=FILES_ASKS)
        self.ask(self.tree.root)

    def listed(self) -> List[FileRow]:
        return self.tree.rows()

    def key_of(self, row: FileRow) -> str:
        return row.path

    # reading ---------------------------------------------------------------------------------------------------
    def ask(self, folder: str) -> None:
        if folder not in self.asked:
            self.asked[folder] = time.monotonic()
            self.pool.submit(self.read, folder)

    def read(self, folder: str) -> None:
        """In a thread: what `folder` holds, or why it could not be read, to `answers`."""
        try:
            entries, more = parse_files((self.runner or run_hc)(*files_args(self.machine, folder),
                                                                timeout=EXEC_TIMEOUT + 10.0))
            self.answers.put((folder, entries, more, ""))
        except Exception as exc:  # noqa: BLE001 - said on the folder's line
            why = describe_error(exc) or "could not be listed"
            self.answers.put((folder, [], False, "its name cannot be read as text" if "\ufffd" in folder else why))

    def take(self) -> bool:
        """The answers that came in, into the tree; was there one, or is one awaited ("reading…")?"""
        came = bool(self.asked)
        while True:
            try:
                folder, entries, more, error = self.answers.get_nowait()
            except queue.Empty:
                return came
            self.asked.pop(folder, None)
            if error:
                self.tree.failed(folder, error)
            else:
                self.tree.put(folder, entries, more)
                if more and folder == self.tree.root:  # it has no line of its own to say it on
                    self.notice.say(self.tree.note(folder), bad=False)

    # drawing ---------------------------------------------------------------------------------------------------
    def slow(self, folder: str) -> bool:
        """Is `folder` being read, for long enough to say so?"""
        since = self.asked.get(folder)
        return since is not None and folder not in self.tree.listed and time.monotonic() - since >= FILES_SLOW

    def draw(self) -> None:
        s, rows, room = self.s, self.rows(), self.room()
        s.scr.erase()
        width = s.size()[1]
        self.scroll(rows)
        for y, row in enumerate(rows[self.top:self.top + room]):
            attr = curses.A_REVERSE if self.top + y == self.index else 0
            note = "reading…" if row.open and self.slow(row.path) else row.note
            text = clip(row.text, max(1, width - 1 - (text_width(note) + 2 if note else 0)))
            if attr:
                s.fill(y, attr)
            s.put(y, 0, text, attr)
            s.put(y, text_width(text) + 2, note, attr | curses.A_DIM)
        if room > 0 and not rows:
            s.put(0, 1, "reading…" if self.slow(self.tree.root) else self.tree.note(self.tree.root), curses.A_DIM)
        self.draw_keys()
        s.scr.refresh()

    # keys ------------------------------------------------------------------------------------------------------
    def toggle(self, row: FileRow) -> None:
        """Open or close a folder; opened, it is read (again)."""
        if row.open:
            self.tree.shut(row.path)
        else:
            self.tree.open.add(row.path)
            self.ask(row.path)

    def copy(self, row: FileRow) -> None:
        """The row's full path to the clipboard, and the window closes; the tab bar says so. A path with a character
        of SHELL_RUNS is copied the way a dropped file is pasted (shell_escape) and the notice says so: pasted into a
        shell as it is, a file named `notes$(command).md` would run that command."""
        escaped = bool(SHELL_RUNS.intersection(row.path))
        said = "path copied, escaped for a shell" if escaped else "path copied"
        if not copyable(row.path):
            self.notice.say("not copied: the name has a line break or another character that is no text")
        elif tmux("load-buffer", "-w", "-", input=shell_escape(row.path) if escaped else row.path) is None:
            self.notice.say("could not copy the path")
        else:
            try:
                ask_notice(f"{said}: {row.name}", self.win, bad=False)
            except OSError:
                pass  # a full disk: the path is copied all the same, and this window says so
            self.notice.say(said, bad=False)
            self.done = True

    def enter(self, row: FileRow) -> None:
        if row.folder:
            self.toggle(row)
        else:
            self.copy(row)

    def other_key(self, key: int, rows: List[FileRow]) -> None:
        """. shows or hides hidden files, r reads the open folders again. For the selected row: c, → (l) opens a
        folder and then goes into it, ← (h) closes it, or goes to the folder a row is in."""
        if key == ord("."):
            self.tree.hidden = not self.tree.hidden
        elif key == ord("r"):
            for folder in [self.tree.root] + [r.path for r in rows if r.open]:
                self.ask(folder)
        if not rows:
            return
        row = rows[self.index]
        if key == ord("c"):
            self.copy(row)
        elif key in (curses.KEY_RIGHT, ord("l")) and row.folder:
            if not row.open:
                self.toggle(row)
            elif self.index + 1 < len(rows) and rows[self.index + 1].depth > row.depth:
                self.select(rows, self.index + 1)
        elif key in (curses.KEY_LEFT, ord("h")):
            if row.open:
                self.toggle(row)
            else:
                above = [i for i in range(self.index) if rows[i].depth < row.depth]
                self.select(rows, above[-1] if above else self.index)


def run_files() -> int:
    """`hcgui.py files`: the files window (FilesWindow) for the folder the tab bar wrote to FILES_FILE."""
    setup_locale()
    os.environ.setdefault("ESCDELAY", "25")
    try:
        asked = json.loads(read_text(WINDOW / FILES_FILE))
        machine, folder = str(asked["machine"]), str(asked["folder"])
        curses.wrapper(lambda scr: FilesWindow(scr, machine, folder).run())
    except KeyboardInterrupt:
        pass
    except Exception:
        log_error("files")
        raise
    return 0


class RoleList(ListWindow):
    """"Role assignment" in the team window, over its list: the entries the sidebar's list has (role_entries), a
    letter goes to the next name that starts with it; "Write your own…" opens a line to type in (`prompt`). `said`:
    what the team window says once this is gone, and is it bad."""

    HINTS = ("enter choose  a letter jumps to a name  esc back", "enter choose  esc back", "esc back")
    TYPING = "enter save  ctrl+U clear  esc back"
    HEAD = 2
    LETTERS = False
    CLOSES = False

    def __init__(self, scr: "curses.window", member: Member, win: Path = WINDOW, runner: Runner = None) -> None:
        super().__init__(scr, win)
        self.member, self.runner = member, runner or run_hc
        self.role, self.hook = member.role, True
        self.entries: List[Entry] = []
        self.prompt: Optional[Prompt] = None
        self.said = ("", False)
        self.waiting = True
        self.answers: "queue.SimpleQueue[Tuple[List[str], bool, Optional[str], str]]" = queue.SimpleQueue()
        self.pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        self.pool.submit(lambda: self.answers.put(ask_roles(member.address, machine_of(member.address), member.start,
                                                            self.runner)))

    def listed(self) -> List[Entry]:
        return self.entries

    def key_of(self, row: Entry) -> str:
        return row.action

    def take(self) -> bool:
        try:
            roles, self.hook, role, error = self.answers.get_nowait()
        except queue.Empty:
            return False
        self.waiting = False
        self.role = self.role if role is None else role
        self.entries = role_entries(roles, self.role)
        if error:
            self.notice.say("agents: " + error)
        return True

    def draw(self) -> None:
        s, rows, room = self.s, self.rows(), self.room()
        s.scr.erase()
        width = max(1, s.size()[1] - 2)
        if self.prompt is not None:
            s.put(0, 1, clip(f"role of {self.member.name}, in your own words:", width))
            text, lines = self.prompt.text + "_", []
            while text and width > 2:
                lines.append(fit_columns(text, width - 1))
                text = text[len(lines[-1]):]
            for y, line in enumerate(lines[-room:] if room else [], self.HEAD):  # its end, where one types
                s.put(y, 1, line, ask_attr())
        else:
            s.put(0, 1, clip("role of " + self.member.name, width), curses.A_BOLD)
            self.scroll(rows)
            for y, row in enumerate(rows[self.top:self.top + room], self.HEAD):
                attr = curses.A_REVERSE if self.top + y - self.HEAD == self.index else 0
                if attr:
                    s.fill(y, attr)
                s.put(y, 1, clip(row.label, width), attr)
                s.put(y, text_width(row.label) + 3, row.key, attr | curses.A_DIM)
            if self.waiting:
                s.put(self.HEAD, 1, "looking for agents…", curses.A_DIM)
        self.draw_keys()
        if self.prompt is not None and not self.notice.current() and s.size()[0] > 1:
            s.fill(s.size()[0] - 1, 0)
            s.put(s.size()[0] - 1, 1, self.TYPING, curses.A_DIM)
        s.scr.refresh()

    def enter(self, row: Entry) -> None:
        what = row.action[len("role "):]
        if what == "write":
            own = "" if role_agent(self.role) else self.role
            self.prompt = Prompt("role", "", own, address=self.member.address, own=own)
        else:
            self.save("" if what == "none" else what)

    def other_key(self, key: int, rows: List[Entry]) -> None:
        """A letter: the next name that starts with it, after the selected one."""
        if not 32 <= key < 127:
            return
        order = [*range(self.index + 1, len(rows)), *range(0, min(self.index + 1, len(rows)))]
        hit = next((i for i in order if rows[i].label.lower().startswith(chr(key).lower())), None)
        if hit is not None:
            self.select(rows, hit)

    def on_key(self, key: int) -> None:
        """While one's own words are typed every key is text, but enter, esc (back to the list), backspace and
        ctrl+U; a paste is text too."""
        prompt = self.prompt
        if prompt is None or self.leave_at or key == curses.KEY_RESIZE:
            super().on_key(key)
        elif key == curses.KEY_MOUSE:
            read_mouse_event()
        elif key == 27:
            pasted = read_paste(self.s.scr)
            if pasted is not None:
                prompt.text = role_text(prompt.text + pasted, len(prompt.text))
            elif not [k for k in drain_keys(self.s.scr) if k != 27]:
                self.prompt = None
        elif key in (curses.KEY_ENTER, 10, 13):
            self.notice.clear()
            if not prompt.text.strip() and not prompt.own:  # nothing typed: nothing to save
                self.prompt = None
            elif self.save(prompt.text):
                self.prompt = None
        elif key in (curses.KEY_BACKSPACE, 127, 8):
            prompt.text = prompt.text[:-1]
        elif key == 21:
            prompt.text = ""
        elif 32 <= key < 256:
            prompt.type_role(key)

    def save(self, role: str) -> bool:
        """Set the label "role" ("" removes it), as the sidebar does; the engine then asks for the labels again."""
        role = role.strip()
        self.notice.say("saving…", bad=False)
        self.draw()
        try:
            self.runner("label", self.member.address, "role=" + role)
        except Exception as exc:  # noqa: BLE001
            self.notice.say("not saved: " + describe_error(exc))
            return False
        finally:
            drop_typed(self.s.scr)  # enter pressed again meanwhile
        poke_engine(self.win, full=True)
        self.said = ("saved, but Claude Code there runs no role.sh (README: Role assignment)", True) if not self.hook \
            else ("role set for its next prompt" if role else "role removed", False)
        self.notice.clear()
        self.done = True
        return True


class TeamWindow(ListWindow):
    """The team window: the agents of one space, by folder (team_rows). Who they are comes from TEAM_FILE, which the
    sidebar keeps up to date while the window is open (Sidebar.watch_team); the rest is asked here, in threads: `hc get`
    of each agent every REFRESH_SECONDS, git in each folder every TEAM_GIT_SECONDS. Enter or a click writes the agent's
    address to TEAM_PICK and closes the window: the sidebar shows it. r opens the list of roles (RoleList). Nothing is
    typed into a terminal, and no file of a folder is opened or changed."""

    HINTS = TEAM_HINTS
    HEAD = 2

    def __init__(self, scr: "curses.window", win: Path = WINDOW, runner: Runner = None) -> None:
        super().__init__(scr, win)
        self.runner = runner or run_hc
        self.machine = LOCAL
        self.members: Dict[str, Member] = {}
        self.stamp = -1  # TEAM_FILE's time when it was read
        self.git: Dict[str, str] = {}  # folder -> parse_git's words
        self.git_at: Dict[str, float] = {}  # folder -> when it was asked
        self.member_due = 0.0  # when the agents are asked again
        self.ignore_enter = 0.0  # until then: one meant for the list of roles
        self.asked: Set[Tuple[str, str]] = set()  # the questions without an answer: ("get", address), ("git", folder)
        self.answers: "queue.SimpleQueue[Tuple[str, str, Any, str]]" = queue.SimpleQueue()
        self.pool = concurrent.futures.ThreadPoolExecutor(max_workers=TEAM_ASKS)
        self.git_pool = concurrent.futures.ThreadPoolExecutor(max_workers=TEAM_ASKS)  # a slow folder holds up no agent
        self.load()

    def listed(self) -> List[TeamRow]:
        return team_rows(list(self.members.values()))

    def key_of(self, row: TeamRow) -> str:
        return row.member.address if row.kind == "member" and row.member else ""

    def last_line(self, rows: Sequence[TeamRow], index: int) -> int:
        """With the reason of a problem below it."""
        return index + 1 if index + 1 < len(rows) and rows[index + 1].kind == "why" else index

    # what is known -----------------------------------------------------------------------------------------------
    def load(self) -> bool:
        """TEAM_FILE, when it changed: who is in the team. What hc told about those already there is kept."""
        stamp = mtime(self.win / TEAM_FILE)
        if stamp == self.stamp:
            return False
        data = read_json(self.win / TEAM_FILE)
        if self.stamp == -1:
            self.at = str(data.get("at") or "")
        self.stamp, self.machine = stamp, str(data.get("machine") or LOCAL)
        known, self.members = self.members, {}
        listed = data.get("members")
        for m in listed if isinstance(listed, list) else []:
            if isinstance(m, dict) and m.get("address"):
                address = str(m["address"])
                given: Dict[str, Any] = {k: str(m.get(k) or "") for k in ("name", "agent", "mark", "start", "limit")}
                if address in known:
                    self.members[address] = replace(known[address], **given)
                else:
                    first: Dict[str, Any] = {k: str(m.get(k) or "") for k in ("status", "role", "folder")}
                    self.members[address] = Member(address, **given, **first)
                    self.member_due = 0.0
        return True

    def take(self) -> bool:
        changed = self.load()
        while True:
            try:
                what, key, answer, error = self.answers.get_nowait()
            except queue.Empty:
                break
            changed = True
            self.asked.discard((what, key))
            if what == "git":
                self.git_at[key] = time.monotonic()  # a slow one gets its pause too
            if error:
                self.notice.say(error)
            elif what == "git" and answer is not None:
                self.git[key] = answer
            elif what == "get" and key in self.members:
                self.members[key] = replace(self.members[key], **answer)
        self.ask()
        return changed

    def ask(self) -> None:
        """The questions that are due, each in a thread; the agents again only once all have answered."""
        now = time.monotonic()
        if now >= self.member_due and not any(what == "get" for what, _ in self.asked):
            self.member_due = now + REFRESH_SECONDS
            for address in self.members:
                self.asked.add(("get", address))
                self.pool.submit(self.ask_member, address)
        for folder in {m.place for m in self.members.values()}:
            if folder.startswith("/") and ("git", folder) not in self.asked \
                    and now - self.git_at.get(folder, float("-inf")) >= TEAM_GIT_SECONDS:
                self.git_at[folder] = now
                self.asked.add(("git", folder))
                self.git_pool.submit(self.ask_git, folder)

    def ask_member(self, address: str) -> None:
        try:
            self.answers.put(("get", address, member_facts(self.runner("get", address, "--json", timeout=5.0)), ""))
        except Exception as exc:  # noqa: BLE001 - said on the last line; what is known stays
            self.answers.put(("get", address, {}, describe_error(exc)))

    def ask_git(self, folder: str) -> None:
        try:
            self.answers.put(("git", folder, parse_git(self.runner(*git_args(self.machine, folder),
                                                                   timeout=EXEC_TIMEOUT + 10.0)), ""))
        except Exception:  # noqa: BLE001 - the folder's line then says what it said before
            self.answers.put(("git", folder, None, ""))

    # drawing ---------------------------------------------------------------------------------------------------
    def draw(self) -> None:
        s, rows, room, now = self.s, self.rows(), self.room(), time.time()
        s.scr.erase()
        width = s.size()[1]
        members = list(self.members.values())
        if s.size()[0] > 1:
            s.put(0, 1, clip(team_count(members), max(1, width - 2)))
        names = min(max(6, width // 5), max((text_width(m.name + m.mark) for m in members), default=0))
        roles = min(max(6, width // 4), max((text_width(self.role_of(m)) for m in members), default=0))
        words = max((text_width(status_words(m, now)) for m in members), default=0)
        self.scroll(rows)
        for y, row in enumerate(rows[self.top:self.top + room], self.HEAD):
            m = row.member
            if row.kind == "folder":
                self.draw_folder(y, row, width)
            elif row.kind == "why" and m is not None:
                s.put(y, 4, clip(m.message, max(1, width - 5)))  # not red: tmux's popup is grey in a light theme
            elif row.kind == "member" and m is not None:
                attr = curses.A_REVERSE if self.top + y - self.HEAD == self.index else 0
                dim = attr or curses.A_DIM  # dim on the selected row's light ground can hardly be read
                if attr:
                    s.fill(y, attr)
                s.put(y, 2, "●" if m.status else "○", attr | dot_attr(m.state))
                x = 4
                s.put(y, x, with_mark(m.name, m.mark, names), attr)
                x += names + 2
                s.put(y, x, clip(self.role_of(m), roles), attr if m.role else dim)
                x += roles + 2
                s.put(y, x, status_words(m, now), attr)
                x += words + 2
                s.put(y, x, clip(m.title, max(1, width - x - 1)), dim)
        self.draw_keys()
        s.scr.refresh()

    def draw_folder(self, y: int, row: TeamRow, width: int) -> None:
        """A folder's line: the path, the branch, how many changes, how many agents share it. Cut when it is long: the
        path's start first, then the branch's end; never the numbers."""
        branch, dot, changes = self.git.get(row.folder, "").partition(" · ")
        shared = f" · {row.count} agents here" if row.count > 1 else ""
        path = short_folder(row.folder) if row.folder else "folder not known"
        left = width - 2 - min(8, text_width(path)) - text_width(dot + changes) - text_width(shared) - 3
        tail = f" · {clip(branch, max(1, left))}{dot}{changes}" if branch else ""
        room = max(8, width - 2 - text_width(tail) - text_width(shared))
        path = clip_start(path, room) if row.folder else path
        self.s.put(y, 1, path, curses.A_BOLD)
        self.s.put(y, 1 + text_width(path), tail, curses.A_DIM)
        self.s.put(y, 1 + text_width(path + tail), shared)

    @staticmethod
    def role_of(member: Member) -> str:
        """The role column: roles are Claude Code's; another program shows its name there."""
        return (role_name(member.role) or "no role") if member.agent == CLAUDE_AGENT else member.agent

    # keys ------------------------------------------------------------------------------------------------------
    def on_key(self, key: int) -> None:
        if key not in (curses.KEY_ENTER, 10, 13) or time.monotonic() >= self.ignore_enter:
            super().on_key(key)

    def enter(self, row: TeamRow) -> None:
        """Show that agent's terminal."""
        try:
            write_atomic(self.win / TEAM_PICK, self.key_of(row) + "\n")
        except OSError as exc:
            self.notice.say(describe_error(exc))
            return
        self.notice.say("opening…", bad=False)
        self.done = True

    def other_key(self, key: int, rows: List[TeamRow]) -> None:
        member = rows[self.index].member if rows and self.key_of(rows[self.index]) else None
        if key == ord("r") and member is not None:
            self.set_role(member)

    def set_role(self, member: Member) -> None:
        if member.agent != CLAUDE_AGENT:
            self.notice.say("a role is for Claude Code only")
            return
        roles = RoleList(self.s.scr, member, self.win, self.runner)
        if not roles.loop():
            self.done = True
        roles.pool.shutdown(wait=False)
        text, bad = roles.said
        if text:
            self.notice.say(text, bad=bad)
        drop_typed(self.s.scr)  # typed while the role was saved, or just after: not for this list
        self.held, self.down = "", False
        self.quiet = self.ignore_enter = time.monotonic() + MOUSE_QUIET  # the second click of a double click there
        self.member_due = 0.0


def run_team() -> int:
    """`hcgui.py team`: the team window (TeamWindow) for the space the sidebar wrote to TEAM_FILE."""
    setup_locale()
    os.environ.setdefault("ESCDELAY", "25")
    try:
        curses.wrapper(lambda scr: TeamWindow(scr).run())
    except KeyboardInterrupt:
        pass
    except Exception:
        log_error("team")
        raise
    return 0


ERROR_LOG_MAX = 256 * 1024  # bytes of error.log kept: past that it starts again
_last_error = [""]


def log_error(where: str, win: Optional[Path] = None) -> None:
    """The exception being handled, with its traceback, at the end of the window's error.log: a pane that ends on an
    error closes with it, and the background threads go on past theirs, so this file is the only trace. The same
    error again in a row (a thread that fails every second) is written once."""
    text = traceback.format_exc()
    if text == _last_error[0]:
        return
    _last_error[0] = text
    path = (win or WINDOW) / "error.log"
    try:
        mode = "w" if path.exists() and path.stat().st_size > ERROR_LOG_MAX else "a"
        with open(path, mode, encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {where} (pid {os.getpid()})\n{text}\n")
    except OSError:
        pass


def main(argv: Sequence[str]) -> int:
    if len(argv) == 2 and argv[1] == "view":
        return relay_view()
    if len(argv) == 2 and argv[1] == "head":
        return run_head()
    if len(argv) == 2 and argv[1] == "files":
        return run_files()
    if len(argv) == 2 and argv[1] == "team":
        return run_team()
    if len(argv) != 2 or argv[1] not in ("sidebar", "tabs"):
        print("usage: hcgui.py sidebar|tabs|view|head|files|team", file=sys.stderr)
        return 2
    if argv[1] == "sidebar" and read_sidebar_state() == "hidden":
        return start_hidden()
    claim_pane()
    setup_locale()
    os.environ.setdefault("ESCDELAY", "25")
    cls = Sidebar if argv[1] == "sidebar" else TabBar
    try:
        curses.wrapper(lambda stdscr: cls(stdscr).run())
    except KeyboardInterrupt:
        pass
    except Exception:
        log_error(argv[1])
        raise
    return 0


def leave(status: int) -> None:
    """End now. A normal end waits for every `hc get` still running in a thread (up to 5 seconds while a server does
    not answer), and the pane would stand there dead."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.flush()
        except (OSError, ValueError):
            pass
    os._exit(status)


if __name__ == "__main__":
    leave(main(sys.argv))
