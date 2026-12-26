#!/bin/sh
# role.sh: a Claude Code hook that hands a session the role of its herdr-core terminal, set in hcGUI (right click on
# an agent, "Role assignment"), and asks for a line to read aloud when the prompt was dictated (hcGUI's voice). It
# types nothing into the terminal: what it prints is added to the session's context. It always ends with exit 0.
#
# Put in the settings.json of the Claude Code config folder on the machine where Claude Code runs, once for each of
# the two events, beside the hooks that are there already:
#
#   {"hooks": {
#     "SessionStart":     [{"hooks": [{"type": "command", "timeout": 5, "command": "<command>"}]}],
#     "UserPromptSubmit": [{"hooks": [{"type": "command", "timeout": 5, "command": "<command>"}]}]}}
#
# <command>, which does nothing once the file is gone (some shells end with 2 then, and Claude Code takes a 2 for
# "block this prompt"):
#
#   [ ! -r \"$HOME/.local/share/hcgui/role.sh\" ] || sh \"$HOME/.local/share/hcgui/role.sh\"
#
# The role is the terminal's label "role" (`hc label <terminal> role=...`):
#
#   agent:<name>   the file <name>.md directly in .claude/agents of the project (the folder the session started in, or
#                  one above it), else in agents of the config folder, of ~/.claude, of a ~/.claude-*: its text without the frontmatter, so its
#                  model and tools do not apply
#   anything else  the role itself, in words
#
# Printed in full at the start of a session, after /clear, after compaction and in a fork; and with the next prompt
# once the label is another one than this session was told last (a file per session in ${HCGUI_STATE:-
# $HOME/.local/state/hcgui}/roles remembers it, until 30 days after its last prompt). With every other prompt one line
# names the role: a prompt taken back (esc, /rewind) or blocked takes the full text out of the conversation again, and
# no hook hears of it. Claude Code takes at most 10,000 characters from a hook: of a longer file the description and
# the path are given.
#
# Voice: hcGUI gives the terminal the label "voice" (the time, in seconds) when somebody dictates into it. The next
# prompt takes the label off and, unless it is older than 10 minutes, asks for a last line that starts with a
# loudspeaker. "<time>-<SHA-256 of the dictated words>": only when the prompt is these words, nothing added or changed.
# ${HCGUI_STATE:-$HOME/.local/state/hcgui}/voice/<terminal> then holds where Claude Code keeps the conversation and
# "asked", for hcGUI to read that line. No label and no such file: nothing.
#
# Outside herdr-core (no HC_TERMINAL_ID), without jq or without an answer from hc: nothing. Nothing either in a run
# without a person (`claude -p`, the Agent SDK): started from an agent's shell it has that terminal's id, not its role.

LC_ALL=C
export LC_ALL
MAX=9000

input=$([ -t 0 ] || cat)
case ${CLAUDE_CODE_ENTRYPOINT-} in sdk*) exit 0 ;; esac
id=${HC_TERMINAL_ID-}
case $id in '' | *[!A-Za-z0-9._-]*) exit 0 ;; esac
[ "${#id}" -le 64 ] || exit 0

jq=
for j in /usr/bin/jq "$(command -v jq 2>/dev/null)" /opt/homebrew/bin/jq; do
  if [ -n "$j" ] && [ -x "$j" ]; then jq=$j; break; fi
done
[ -n "$jq" ] || exit 0
hc=$(command -v hc 2>/dev/null) || hc=
case $hc in /*) ;; *) hc=$HOME/.local/bin/hc ;; esac
[ -x "$hc" ] || exit 0

field() {
  printf '%s' "$input" | "$jq" -r --arg k "$1" '.[$k] // "" | if type == "string" then . else "" end' 2>/dev/null
}
# the prompt's SHA-256, without the spaces around it: how OpenWhisperer names the note of a dictation
hashed() {
  printf '%s' "$input" | "$jq" -j '.prompt // "" | tostring | gsub("\\A\\s+|\\s+\\z"; "")' 2>/dev/null |
    if [ -x /usr/bin/shasum ]; then /usr/bin/shasum -a 256; else sha256sum; fi 2>/dev/null | /usr/bin/head -c 64
}
event=$(field hook_event_name)
from=$(field source)
session=$(field session_id)
case $session in '' | *[!A-Za-z0-9-]*) exit 0 ;; esac
[ "${#session}" -le 64 ] || exit 0

dir=${HCGUI_STATE:-$HOME/.local/state/hcgui}/roles
seen=$dir/$session
known=
told=
if [ -f "$seen" ]; then
  known=1
  told=$(/usr/bin/head -c 8192 "$seen" 2>/dev/null)
fi
case $event:$from in
  UserPromptSubmit:*) at=prompt ;;
  SessionStart:resume) at=resume ;; # what it was told is in the conversation still
  SessionStart:fork) at=fork ;;     # a copy of a conversation, with a role of its terminal perhaps
  SessionStart:*)
    at=start
    # what it was told is gone; forgotten before hc is asked, so without an answer the next prompt tells it
    rm -f "$seen" 2>/dev/null
    ;;
  *) exit 0 ;;
esac

# no answer from hc is not "no role": nothing is said, and nothing remembered
info=$("$hc" get "$id" </dev/null 2>/dev/null) || exit 0
role=$(printf '%s' "$info" | "$jq" -r '.labels.role // "" | if type == "string" then . else "" end
  | gsub("[[:cntrl:]]+"; " ") | gsub("^ +| +$"; "") | .[0:2000]' 2>/dev/null) || exit 0

# voice, before the role: it has nothing to do with it
spoken=
case $info in *'"voice"'*) spoken=$(printf '%s' "$info" | "$jq" -r '.labels.voice // "" | tostring' 2>/dev/null) ;; esac
note=${dir%/roles}/voice/$id
sent=1 # by a person: a turn Claude Code starts itself (a task ended, a wake-up) leaves label and note as they are
case $at:$from in prompt:system | prompt:loop_wakeup | prompt:schedule_wakeup) sent= ;; esac
if [ -z "$sent" ] && [ -n "$spoken" ] && [ ! -f "$note" ]; then # hcGUI looks for the note to tell if this script runs
  mkdir -p "${note%/*}" 2>/dev/null && printf '\n\n' >"$note" 2>/dev/null
fi
if [ -n "$sent" ] && { [ -n "$spoken" ] || [ -f "$note" ]; }; then
  path=$(field transcript_path)
  asked=
  case $from in compact) asked=$(/usr/bin/sed -n 2p "$note" 2>/dev/null) ;; esac # in the middle of a turn
  if [ "$at" = prompt ] && [ -n "$spoken" ]; then
    "$hc" label "$id" voice= </dev/null >/dev/null 2>&1
    words=
    case $spoken in *-*) words=${spoken#*-} spoken=${spoken%%-*} ;; esac
    case $spoken in
      *[!0-9]* | 0* | ???????????*) ;; # no time
      *)
        age=$(($(date +%s) - spoken))
        if [ "$age" -le 600 ] && [ "$age" -ge -600 ] && { [ -z "$words" ] || [ "$words" = "$(hashed)" ]; }; then
          asked=asked
        fi
        ;;
    esac
  fi
  case $path in *"
"*) path= ;; esac
  mkdir -p "${note%/*}" 2>/dev/null && printf '%s\n%s\n' "$path" "$asked" >"$note" 2>/dev/null
  find "${note%/*}" -type f -mtime +30 -exec rm -f {} + 2>/dev/null
  if [ -n "$asked" ]; then
    cat <<'EOT'
This prompt was dictated, and the last line of your answer to it is read aloud. When you finish, end your reply with one
last line starting with 🔊: what you would say to someone not looking at the screen. One sentence, two at most, under 200
characters, in English. First the result: what you found, what works, or what failed and why, never better than it is.
Then, only if something waits for them, the one question or choice, naming the options. Plain words and round numbers,
units written out. No code, file names, paths, links, lists, symbols or emoji. Nothing after it. The rest of the answer
stays as usual, and later answers have no such line unless this is said again.
EOT
  fi
fi

remember() {
  mkdir -p "$dir" 2>/dev/null && printf '%s' "$role" >"$seen" 2>/dev/null
  find "$dir" -type f -mtime +30 -exec rm -f {} + 2>/dev/null
}

if [ -z "$role" ]; then
  if [ "$at" = fork ]; then
    echo "This terminal has no role; one given earlier in this conversation does not apply here."
  elif [ -n "$told" ]; then
    remember
    echo "The role of this terminal was removed in hcGUI: it no longer applies."
  elif [ -n "$known" ] && [ "$at" = prompt ]; then
    touch "$seen" 2>/dev/null
    echo "This terminal has no role; one given earlier no longer applies."
  fi
  exit 0
fi

# the agent file of a role "agent:<name>"; anything that is no file's name is a role in words
name=
file=
case $role in agent:*) name=${role#agent:} ;; esac
case $name in '' | .* | *[!A-Za-z0-9._-]*) name= ;; esac
[ "${#name}" -le 100 ] || name=
# project <folder>: the file in .claude/agents of <folder> or of one above it, below the home folder
project() {
  from=$1
  while [ -z "$file" ] && case $from in /?*) [ "$from" != "$HOME" ] ;; *) false ;; esac do
    if [ -f "$from/.claude/agents/$name.md" ]; then file=$from/.claude/agents/$name.md; fi
    from=$(dirname "$from")
  done
}
if [ -n "$name" ]; then
  cwd=$(field cwd)
  project "${CLAUDE_PROJECT_DIR:-$cwd}" # the start folder
  for from in "${CLAUDE_CONFIG_DIR:-$HOME/.claude}" "$HOME/.claude" "$HOME"/.claude-*; do # hcGUI's list has them all
    if [ -z "$file" ] && [ -f "$from/agents/$name.md" ]; then file=$from/agents/$name.md; fi
  done
  project "$cwd" # last: it moves when Claude runs cd, and another project's file is another role
fi

if [ -n "$known" ] && [ "$role" = "$told" ] && { [ "$at" = prompt ] || [ "$at" = resume ]; }; then
  touch "$seen" 2>/dev/null # in use: the 30 days start again
  [ "$at" = prompt ] || exit 0
  what=$role
  if [ -n "$name" ]; then what="$name, from ${file:-a file that is not on this machine}"; fi
  case $what in *.) ;; *) what=$what. ;; esac
  printf 'Role of this terminal: %s No other role given earlier applies.\n' "$what"
  exit 0
fi
remember

lead="This terminal ($id) has a role, set by its label \"role\" in herdr-core (hcGUI)."
rest="It says what this session is for; what the user asks here comes first."
if [ "$at" = fork ]; then
  rest="It replaces any role given earlier in this conversation. $rest"
elif [ -n "$told" ] && [ "$told" != "$role" ]; then
  rest="It replaces the role given earlier in this session. $rest"
fi
if [ -z "$name" ]; then
  printf '%s %s\nThe role: %s\n' "$lead" "$rest" "$role"
  exit 0
fi
if [ -z "$file" ] || [ ! -r "$file" ]; then
  printf '%s %s\nThe role: the agent file "%s", which is not on this machine.\n' "$lead" "$rest" "$name"
  exit 0
fi
# the frontmatter: from a first line "---" (a byte order mark before it goes) to the next one
text=$(awk 'NR == 1 { sub(/^\357\273\277/, "") }
  NR == 1 && /^---[ \t\r]*$/ { head = 1; next }
  head && /^---[ \t\r]*$/ { head = 0; next }
  !head' "$file")
if [ "${#text}" -le "$MAX" ]; then
  printf '%s %s\nThe role: %s. Its text, from %s:\n\n%s\n' "$lead" "$rest" "$name" "$file" "$text"
else
  # its description: on one line, or on the indented lines after it (YAML's ">-" and "|")
  about=$(awk 'NR > 1 && /^---[ \t\r]*$/ { exit }
    on { if (!/^[ \t]/ && !/^\r?$/) exit; sub(/^[ \t]+/, ""); printf " %s", $0; next }
    sub(/^description:[ \t]*/, "") { on = 1; if (!/^[>|]/) printf "%s", $0 }' "$file" | /usr/bin/head -c 2000)
  printf '%s %s\nThe role: %s. In short: %s\n' "$lead" "$rest" "$name" "${about# }"
  printf 'The whole description is too long to repeat here (%s characters); it is in the file %s, ' "${#text}" "$file"
  printf 'not read yet in this session.\n'
fi
exit 0
