// A made-up Pi for pi/hcgui-voice.ts (tests/test_hcgui.py, PiExtensionTests): it loads the extension as Pi does, calls
// its handlers with the steps read from stdin, and prints what each returned and what hc was asked.
//   node tests/pi_voice.mjs <extension>   with HC_TERMINAL_ID and HCGUI_STATE set
// A step: {"label": "<the terminal's label voice>"}, {"hc": <exit code of hc get>}, {"note": true} (the note now),
// {"call": "dictated", "args": [...]} or {"on": "<event>", "event": {...}, "mode": "tui", "branch": [...]} (`branch`:
// the session's entries, as its manager gives them; "during": a step that happens while this one waits for hc to take
// the label off).
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const extension = await import(pathToFileURL(process.argv[2]).href);
const steps = JSON.parse(readFileSync(0, "utf8"));
const note = join(process.env.HCGUI_STATE, "voice", `${process.env.HC_TERMINAL_ID}.pi`);
const read = () => {
  try {
    return readFileSync(note, "utf8");
  } catch {
    return null;
  }
};
const handlers = {};
const calls = [];
let label = "";
let code = 0;
let during = null;
const pi = {
  on: (name, handler) => (handlers[name] ??= []).push(handler),
  exec: async (command, args, options) => {
    // the note as it is when hc is asked: it must be written before the label comes off
    calls.push({ hc: command.split("/").pop(), args, timeout: options?.timeout ?? null, note: read() });
    if (args[0] === "label" && args[2] === "voice=") label = "";
    if (args[0] === "label" && during) {
      const step = during;
      during = null;
      await run(step);
    }
    const stdout = args[0] === "get" ? JSON.stringify({ labels: label === "" ? {} : { voice: label } }) : "";
    return { code, stdout, stderr: "", killed: false, truncated: false };
  },
};
extension.default(pi);
async function run(step) {
  let result;
  during = step.during ?? null;
  for (const handler of handlers[step.on] ?? []) {
    const ctx = { mode: step.mode ?? "tui", sessionManager: { getBranch: () => step.branch ?? [] } };
    result = (await handler({ type: step.on, ...step.event }, ctx)) ?? result;
  }
  return result ?? null;
}
const out = [];
for (const step of steps) {
  if ("label" in step) label = step.label;
  else if ("hc" in step) code = step.hc;
  else if (step.note) out.push(read());
  else if (step.call) out.push(extension[step.call](...step.args));
  else out.push(await run(step));
}
console.log(JSON.stringify({ out, calls, handlers: Object.keys(handlers).sort(), text: extension.INSTRUCTION }));
