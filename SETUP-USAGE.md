# Subscription lines: setup by an AI agent

For the person: start Claude Code on the home machine and say:

> Read ~/.local/share/hcgui/SETUP-USAGE.md and set up my subscriptions.

Everything below is for the agent. README.md, "5-hour usage", has the background.

## What the person gets

- One line per Claude subscription at the bottom of the sidebar: `personal¹  42%`, the share of its 5-hour window used.
- With two or more subscriptions, a mark (`¹`, `²`) after the name of each agent, and the subscription's name below the
  tabs.
- A cyan dot and `at limit` for the agents of a used-up subscription, until its limit resets.

After each answer, Claude Code hands its status line command these numbers. `usage.sh` is such a command: it saves them
to `~/.local/state/hcgui/usage/<name>.json` and prints nothing. It reads no login and no token and connects to nothing.

## Never

- Open `.credentials.json` or the keychain, or ask for a password or a token. None is needed.
- Guess which folder belongs to which subscription, or invent a name. Ask.
- Replace a `statusLine` that is there, or change any other key.
- Use admin rights (sudo).

## 1. Look, change nothing

Work on the home machine, the one whose terminals are the spaces in hcGUI: the one `HCGUI_FIRST` names on the Mac with
the window, else the only server in `hc machine ls`, else that Mac itself. A server is the home machine only while a
herdr-core terminal runs there. You are on another machine: say so and stop.

```sh
sh <<'EOF'
ls "$HOME/.local/share/hcgui/usage.sh"
command -v jq
for d in "$HOME/.claude" "$HOME"/.claude-*; do
  [ -d "$d" ] || continue
  f=$d/settings.json
  echo "$d"
  if [ -L "$f" ]; then echo "  settings.json is a link to $(readlink "$f")"; fi
  if [ -f "$f" ]; then echo "  statusLine: $(jq -c .statusLine "$f")"; else echo "  no settings.json"; fi
done
grep -n CLAUDE_CONFIG_DIR "$HOME/.zshrc" "$HOME/.zprofile" "$HOME/.bashrc" 2>/dev/null
ls "$HOME/.local/state/hcgui/usage" 2>/dev/null
EOF
```

- `usage.sh` is missing: `git clone https://github.com/PerIPan/herdr-core-GUI ~/.local/share/hcgui`. An older clone:
  `git -C ~/.local/share/hcgui pull`.
- `jq` is missing: ask before installing it (`brew install jq`).
- A folder without Claude Code sessions of its own is no config folder: leave it out.

## 2. Ask, in one message

1. Which subscription is each config folder signed in to, and a short name for each? 1 to 32 of `A-Z a-z 0-9 . _ -`.
   Two folders with one login get one name. A folder that uses an API key has no such numbers: leave it out.
2. Two or more subscriptions: marks after the agents' names? Proposed: `¹` for the first, `²` for the second. One
   subscription needs none.

## 3. Add the status line

Once per `settings.json`; two folders that share one file (a link) need it once. Set the first three lines. Run it with
`do=show`, show the person the old and the new command, and only after their OK run it with `do=write`.

```sh
sh <<'EOF'
do=show
f=$HOME/.claude/settings.json
pick='n=personal'
# one settings.json for two subscriptions, told apart by the folder Claude Code was started with:
# pick='case "${CLAUDE_CONFIG_DIR:-}" in */.claude-work | */.claude-work/) n=work ;; *) n=personal ;; esac'

run="$pick; sh \"\$HOME/.local/share/hcgui/usage.sh\" \"\$n\""
[ -f "$f" ] && jq -e 'type == "object"' "$f" >/dev/null || { echo "$f: missing, or not valid JSON"; exit 1; }
old=$(jq -r '.statusLine.command // ""' "$f")
case $old in
  *hcgui/usage.sh*) echo "usage.sh is there already: $old"; exit 0 ;;
  '') new=$run ;;
  *) new="i=\$(cat); printf '%s' \"\$i\" | { $run; }; printf '%s' \"\$i\" | { $old
}" ;;
esac
echo "old: ${old:-none}"
echo "new: $new"
[ "$do" = write ] || exit 0
cp "$f" "$f.before-hcgui-$(date +%Y%m%d-%H%M%S)" || exit 1
jq --arg c "$new" '.statusLine = ((.statusLine // {}) + {type: "command", command: $c})' "$f" >"$f.new" &&
  cat "$f.new" >"$f" && echo written
rm -f "$f.new"
EOF
```

- A status line that was there keeps showing what it showed: `usage.sh` runs first and prints nothing.
- No `settings.json` in the folder: create it with `{}` first.
- "usage.sh is there already": compare the name in it with the person's answer; change only that name.

## 4. Test it now

Runs each folder's command with made-up numbers, in a temporary folder. Each line must name that folder's subscription.

```sh
sh <<'EOF'
for d in "$HOME/.claude" "$HOME/.claude-work"; do
  t=$(mktemp -d)
  jq -r '.statusLine.command' "$d/settings.json" >"$t/command"
  printf '%s' '{"rate_limits":{"five_hour":{"used_percentage":42,"resets_at":4102444800}}}' |
    env -u HC_TERMINAL_ID HCGUI_STATE="$t" CLAUDE_CONFIG_DIR="$d" sh "$t/command" >/dev/null
  echo "$d: $(ls "$t/usage")"
  rm -rf "$t"
done
EOF
```

## 5. Marks (two or more subscriptions)

On each Mac that opens hcGUI windows, which may not be the home machine, one line in `~/.zshrc`. The names are the ones
of step 3, letter for letter:

```sh
export HCGUI_MARKS="personal=¹,work=²"
```

A name that is missing there gets `³`.

## 6. Hand over

Tell the person:

- Send one message in a session of each subscription. The line shows within 10 minutes, or at once with `r` in the
  sidebar. After a change of `HCGUI_MARKS`: close every hcGUI window and start the app again.
- `u` hides the lines and shows them again. While they are hidden, the usage is not read, and
  only an agent that says itself that its limit is reached shows `at limit`.
- A right click on a line renames it. That name is hcGUI's own; the files and the marks keep the name of step 3.
- The number is the last one a session on the home machine got. Use on claude.ai or on the phone shows with the next
  answer there.

You cannot see the window: ask what it shows.

## Nothing shows

| Look at | Meaning |
|---------|---------|
| No `~/.local/state/hcgui/usage/<name>.json` after an answer | The command did not run, or got no numbers: an API key, or no answer yet in that session. Or `HCGUI_STATE` is set where Claude Code runs: `usage.sh` then writes into that folder, and hcGUI reads only the default one |
| Claude Code asked to trust the folder, not answered yet | No status line runs before that |
| `disableAllHooks` is `true` in a `settings.json` | It switches the status line off too |
| A `statusLine` in the project's own `.claude/settings.json` | It wins over the account's in that project: `usage.sh` does not run there |
| The file is there, no line | Lines hidden (`u`), `HCGUI_USAGE=0` set, or the wrong home machine (`HCGUI_FIRST`) |
| No mark, or the wrong one | `hc get <terminal>` shows the label `account`. Set once per terminal and never changed after: `hc label <terminal> account=<name>` puts it right |

## Undo

Copy the `settings.json.before-hcgui-…` file back if nothing else changed since; else remove only the `usage.sh` part of
`statusLine`. Remove `HCGUI_MARKS` from `~/.zshrc`, and `~/.local/state/hcgui/usage`.
