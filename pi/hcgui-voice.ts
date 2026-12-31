// hcGUI's voice for Pi: what role.sh is for Claude Code (README: Voice).
//
// hcGUI marks the terminal a prompt was dictated into with the label "voice". When a person sends a prompt, this
// extension asks hc for that label, takes it off and asks the model to end its answer with one line for the ear. When
// the run is over it leaves the answer in <state>/voice/<terminal id>.pi, where hcGUI reads it:
//
//   line 1  "asked" while the answer to a dictated prompt waits to be read aloud, else empty
//   line 2  "new" when the text below answers the last prompt, else empty (the answer before it, kept for "Read aloud")
//   rest    the answer
//
// It says nothing itself and asks no other program than hc. Outside a herdr-core terminal, and in Pi's print, json
// and rpc modes (a Pi another agent starts has that agent's terminal id), it does nothing.
//
// Only the person's own prompts count. A message of another agent (hc send), herdr-core's own note about a child and
// what another extension sends are not theirs: the label waits. Once a dictated prompt has its answer, the answer to
// such a message in the same run is not taken for it. Before that, the run's last answer is to both.
//
// Only node's own modules and a type are imported: an extension that cannot be loaded keeps Pi from starting.
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";
import { createHash } from "node:crypto";
import {
  accessSync,
  constants,
  mkdirSync,
  readdirSync,
  readFileSync,
  renameSync,
  statSync,
  unlinkSync,
  writeFileSync,
} from "node:fs";
import { homedir } from "node:os";
import { dirname, join } from "node:path";

/** The same words as in role.sh. */
export const INSTRUCTION = [
  "This prompt was dictated, and the last line of your answer to it is read aloud.",
  "When you finish, end your reply with one last line starting with \u{1F50A}:",
  "what you would say to someone not looking at the screen.",
  "One sentence, two at most, under 200 characters, in English.",
  "First the result: what you found, what works, or what failed and why, never better than it is.",
  "Then, only if something waits for them, the one question or choice, naming the options.",
  "Plain words and round numbers, units written out.",
  "No code, file names, paths, links, lists, symbols or emoji. Nothing after it.",
  "The rest of the answer stays as usual, and later answers have no such line unless this is said again.",
].join(" ");

const MARKED = /(^|\n)[> *_-]*\u{1F50A}/u; // an answer with the line for the ear
const OTHERS = /^\s*<hc[ >]/; // herdr-core's tag: another agent's message (<hc from=…>), or hc's own note (<hc>)
const LASTS = 600; // seconds a label counts for, before and after its time
const KEPT = 20000; // characters of an answer that are kept
const OLD = 30 * 86400 * 1000; // ms: notes nobody wrote for so long are removed, as role.sh does
const HC_WAIT = 2000; // ms for one call of hc: the prompt waits for it

type Note = { asked: boolean; fresh: boolean; text: string };
/** A prompt on its way to the model: the person's own (`mine`), dictated (`asked`), sent while Pi worked (`queued`)?
 * `coming`: Pi does not have it yet, this extension still looks at it. `late`: a run ended since it was sent. */
type Sent = { text: string; mine: boolean; asked: boolean; queued: boolean; coming: boolean; late: boolean };

/** Was the prompt `text` dictated? `label` is the time (seconds), or the time, "-" and the SHA-256 of the words. */
export function dictated(label: string, text: string, now: number = Date.now() / 1000): boolean {
  const cut = label.indexOf("-");
  const when = cut === -1 ? label : label.slice(0, cut);
  const words = cut === -1 ? "" : label.slice(cut + 1);
  if (!/^[1-9][0-9]{0,9}$/.test(when)) return false;
  const age = Math.floor(now) - Number(when);
  if (age > LASTS || age < -LASTS) return false;
  return words === "" || words === createHash("sha256").update(text.trim()).digest("hex");
}

function readNote(file: string): Note | undefined {
  let raw: string;
  try {
    raw = readFileSync(file, "utf8");
  } catch {
    return undefined;
  }
  const one = raw.indexOf("\n");
  const two = one === -1 ? -1 : raw.indexOf("\n", one + 1);
  if (two === -1) return { asked: false, fresh: false, text: "" };
  return { asked: raw.slice(0, one) === "asked", fresh: raw.slice(one + 1, two) === "new", text: raw.slice(two + 1) };
}

/** Written beside it, then moved over it: hcGUI never reads half a note. Only its owner can read it. */
function writeNote(file: string, note: Note): void {
  mkdirSync(dirname(file), { recursive: true });
  const beside = `${file}.${process.pid}`;
  writeFileSync(beside, `${note.asked ? "asked" : ""}\n${note.fresh ? "new" : ""}\n${note.text}`, { mode: 0o600 });
  renameSync(beside, file);
}

function sweep(dir: string): void {
  for (const name of readdirSync(dir)) {
    try {
      const path = join(dir, name);
      const stat = statSync(path);
      if (stat.isFile() && Date.now() - stat.mtimeMs > OLD) unlinkSync(path);
    } catch {
      // gone already, or not ours
    }
  }
}

function textOf(message: any): string {
  if (typeof message?.content === "string") return message.content;
  const content = Array.isArray(message?.content) ? message.content : [];
  return content
    .filter((block: any) => block?.type === "text" && typeof block.text === "string")
    .map((block: any) => block.text)
    .join("\n");
}

/** The end of an answer: what is kept of it. */
function kept(text: string): string {
  return text.length > KEPT ? Array.from(text).slice(-KEPT).join("") : text;
}

/** hc as the shell would find it, else where herdr-core installs it; "" when it is not there. */
function findHc(): string {
  const dirs = (process.env.PATH ?? "").split(":").filter((dir) => dir.startsWith("/"));
  for (const path of [...dirs.map((dir) => join(dir, "hc")), join(homedir(), ".local/bin/hc")]) {
    try {
      accessSync(path, constants.X_OK);
      return path;
    } catch {
      // the next one
    }
  }
  return "";
}

export default function (pi: ExtensionAPI) {
  const id = process.env.HC_TERMINAL_ID ?? "";
  if (!/^[A-Za-z0-9._-]{1,64}$/.test(id)) return; // no herdr-core terminal
  const file = join(process.env.HCGUI_STATE || join(homedir(), ".local/state/hcgui"), "voice", `${id}.pi`);
  let hc = "";
  const pending: Sent[] = []; // prompts sent, until the model gets them: Pi may hold several, in an order of its own
  let speak = false; // the prompt the model answers now was dictated: each request asks for the line
  let prompt: unknown; // that prompt's time: how its message is found in a request
  let closed = false; // it has its answer, and the run goes on for something that is not the dictated prompt
  let marked: string | undefined; // since that prompt: the last answer with the line
  let last: string | undefined; // since the last prompt: the last answer
  let failed: string | undefined; // the run's last try ended with this error

  function wait(event: { text: string; streamingBehavior?: string }, mine: boolean): Sent {
    const queued = event.streamingBehavior !== undefined;
    const sent = { text: event.text.trim(), mine, asked: false, queued, coming: mine, late: false };
    pending.push(sent);
    if (pending.length > 20) pending.shift();
    return sent;
  }

  /** The prompt the model gets now, found by its words: the dictated one first (the same words sent before, and
   * taken back from Pi with alt+up, leave a record behind). Pi may have added a hint about a picture after the
   * words. Or put a skill or a template in their place: then the oldest prompt of the person that starts with "/",
   * and with none (another extension changed the words) their oldest. */
  function arrived(text: string): Sent | undefined {
    let at = pending.findIndex((sent) => sent.asked && text === sent.text);
    if (at === -1) at = pending.findIndex((sent) => text === sent.text);
    if (at === -1) at = pending.findIndex((sent) => text.startsWith(`${sent.text}\n\n`));
    if (at === -1 && !OTHERS.test(text)) {
      at = pending.findIndex((sent) => sent.mine && sent.text.startsWith("/"));
      if (at === -1) at = pending.findIndex((sent) => sent.mine);
    }
    return at === -1 ? undefined : pending.splice(at, 1)[0];
  }

  async function label(): Promise<string> {
    hc = hc || findHc();
    if (!hc) return "";
    const got = await pi.exec(hc, ["get", id, "--json"], { timeout: HC_WAIT });
    if (got.code !== 0) return "";
    const voice = JSON.parse(got.stdout)?.labels?.voice;
    return voice === undefined || voice === null ? "" : String(voice);
  }

  // Pi starts, or another session comes into this terminal (/new, /resume): the note held the answer of the session
  // before. In its place, what this session answered last.
  pi.on("session_start", (event, ctx) => {
    try {
      if (ctx.mode !== "tui" || event.reason === "reload" || !readNote(file)) return;
      let text = "";
      try {
        const entries = ctx.sessionManager.getBranch() as any[];
        for (let at = entries.length - 1; at >= 0 && !text; at--) {
          const message = entries[at]?.type === "message" ? entries[at].message : undefined;
          if (message?.role === "assistant" && ["stop", "length"].includes(message.stopReason)) text = textOf(message);
        }
      } catch {
        // then none
      }
      writeNote(file, { asked: false, fresh: false, text: kept(text) });
    } catch {
      // the note stays as it is
    }
  });

  // A prompt is sent, while Pi rests or while it works (only this event comes in both cases).
  pi.on("input", async (event, ctx) => {
    let sent: Sent | undefined;
    try {
      if (ctx.mode !== "tui") return;
      if (event.source !== "interactive" || OTHERS.test(event.text)) {
        // Not the person's: the label waits for theirs. With a label and no note yet, an empty note: the run of this
        // message ends before their prompt is sent, and hcGUI takes a missing note for a missing extension
        if (event.source === "extension") wait(event, false);
        if (!readNote(file) && (await label()) !== "") writeNote(file, { asked: false, fresh: false, text: "" });
        return;
      }
      const mark = await label();
      const note = readNote(file);
      const asked = mark !== "" && dictated(mark, event.text);
      if (!asked) {
        // typed: the last prompt counts, also against a dictated one that still waits in Pi
        speak = closed = false;
        for (const sent of pending) sent.asked = false;
      }
      sent = wait(event, true);
      if (mark === "" && !note) return; // nobody dictated in this terminal yet
      // The note first: when hcGUI sees the label gone, the answer before this prompt is not taken for its answer
      writeNote(file, { asked, fresh: false, text: note?.text ?? "" });
      if (mark !== "") await pi.exec(hc, ["label", id, "voice="], { timeout: HC_WAIT });
      if (!asked) return;
      sent.asked = true; // asked for the line once the model has this prompt: Pi may refuse it (no model, no login)
      sweep(dirname(file));
    } catch {
      // never in the way of a prompt
    } finally {
      if (sent) sent.coming = false; // Pi takes it now
    }
  });

  pi.on("message_end", (event) => {
    try {
      const message = event.message as any;
      if (message?.role === "assistant") {
        if (closed || message.stopReason === "aborted") return;
        if (message.stopReason === "error") {
          failed = String(message.errorMessage || "It failed.");
          return;
        }
        failed = undefined;
        const text = kept(textOf(message));
        if (!text) return;
        if (speak && MARKED.test(text)) marked = text;
        if (message.stopReason !== "toolUse") last = text; // a text before a tool call is no answer
        return;
      }
      // What the model is to answer next: a prompt, or what an extension sends to wake it (role "custom")
      if (message?.role !== "user" && message?.role !== "custom") return;
      const sent = message.role === "user" ? arrived(textOf(message).trim()) : undefined;
      if (sent?.asked) {
        marked = last = failed = undefined; // what was said before a prompt is no answer to it
        closed = false;
        speak = true; // the dictated prompt reaches the model
        prompt = message.timestamp;
      } else if (speak) {
        // Not the dictated prompt: another agent's message, an extension's, a typed prompt sent before it. Once the
        // dictated prompt has its answer, what follows in this run is none to it
        if (last !== undefined) closed = true;
      } else if (message.role === "user") {
        marked = last = failed = undefined;
      }
    } catch {
      // nothing to keep
    }
  });

  // Each request of the run, in the copy that goes to the model: not shown, not kept in the session.
  pi.on("context", (event) => {
    if (!speak || closed) return;
    try {
      const messages = event.messages.slice() as any[];
      const words = { type: "text", text: INSTRUCTION };
      const at = messages.findLastIndex((message) => message?.role === "user" && message.timestamp === prompt);
      if (at === -1) {
        // The prompt is no longer in the request (a long run: Pi put a summary in its place): said after the rest
        messages.push({ role: "user", content: [words], timestamp: Date.now() });
        return { messages };
      }
      const asked = messages[at];
      const content = typeof asked.content === "string" ? [{ type: "text", text: asked.content }] : [...asked.content];
      messages[at] = { ...asked, content: [...content, words] };
      return { messages };
    } catch {
      return;
    }
  });

  // The run is over. Pi waits for this before it reports "done": the note is there when hcGUI looks.
  pi.on("agent_settled", (event, ctx) => {
    try {
      if (ctx.mode !== "tui") return;
      const stopped = event.aborted && !closed; // escape, before the person's prompt had its answer
      const asked = speak && !stopped;
      const text = stopped ? undefined : (failed ?? (asked ? (marked ?? last) : last));
      speak = closed = false;
      marked = last = failed = undefined;
      // Escape: Pi gave the prompts it held back to the person. A prompt sent while Pi rested, and still here, was
      // refused. One sent while it worked may have come too late for this run: it starts the next. Not one that was
      // here at the last end too (taken back with alt+up). One Pi does not have yet stays
      const late = pending.filter((sent) => sent.coming || (!event.aborted && sent.queued && !sent.late));
      for (const sent of late) sent.late = true;
      pending.splice(0, pending.length, ...late);
      const note = readNote(file);
      if (!note && !asked) return; // nobody dictated in this terminal yet
      if (!asked && note?.asked && note.fresh) return; // a run nobody sent: the answer that waits stays
      if (!asked && late.some((sent) => sent.asked)) {
        // A dictated prompt among them: the note goes on saying "asked", with this run's answer for `p`
        writeNote(file, { asked: true, fresh: false, text: text ?? note?.text ?? "" });
        return;
      }
      if (text === undefined) writeNote(file, { asked: false, fresh: false, text: note?.text ?? "" });
      else writeNote(file, { asked, fresh: true, text });
    } catch {
      // hcGUI then finds no answer and says nothing
    }
  });
}
