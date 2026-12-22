#!/usr/bin/env node
// Give a cold agent this repository and one task, nothing else, and record what it did.
//   node evals/cold-run.mjs <git ref> <task.txt> <new empty folder outside any git repository>
// The agent gets no personal instructions, memory, skills, hooks or MCP servers. Stops at the time or turn limit.
import { execFileSync, spawn } from 'node:child_process';
import { createWriteStream, existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { createInterface } from 'node:readline';

const MODEL = process.env.COLD_MODEL || 'claude-sonnet-5-6', EFFORT = process.env.COLD_EFFORT || 'medium';
const LIMIT_MIN = 45, LIMIT_TURNS = 120, NICE = '10';
const KEEP_ENV = ['HOME', 'PATH', 'USER', 'LOGNAME', 'SHELL', 'LANG', 'TMPDIR', 'TERM'];
const REPO_DIR = 'awesome-agent-gamedev';

const [ref, taskFile, target] = process.argv.slice(2);
if (!target) { console.error('usage: node evals/cold-run.mjs <git ref> <task.txt> <new folder>'); process.exit(2); }
const out = resolve(target), work = join(out, 'work');
if (existsSync(out) && readdirSync(out).length) { console.error('folder is not empty: ' + out); process.exit(2); }
mkdirSync(join(work, REPO_DIR), { recursive: true });
execFileSync('sh', ['-c', 'git archive "$1" | tar -x -C "$2"', 'sh', ref, join(work, REPO_DIR)]);
const task = `The repository is in ./${REPO_DIR}. Build in ./game.\n\n${readFileSync(taskFile, 'utf8').trim()}`;

const env = Object.fromEntries(KEEP_ENV.filter((k) => process.env[k]).map((k) => [k, process.env[k]]));
env.CLAUDE_CODE_DISABLE_AUTO_MEMORY = '1';
const started = Date.now();
const child = spawn('nice', ['-n', NICE, 'claude', '-p', task, '--model', MODEL, '--effort', EFFORT, '--safe-mode', '--strict-mcp-config',
  '--permission-mode', 'auto', '--no-session-persistence', '--output-format', 'stream-json', '--verbose'],
{ cwd: work, env, detached: true, stdio: ['ignore', 'pipe', 'inherit'] }); // own process group, so its servers stop with it
const log = createWriteStream(join(out, 'transcript.jsonl'));
const turns = new Map(), tools = [];
let result = null, stopped = null;
const stop = (why) => { if (!stopped) { stopped = why; try { process.kill(-child.pid, 'SIGTERM'); } catch {} } };
const timer = setTimeout(() => stop('time limit'), LIMIT_MIN * 60_000);
createInterface({ input: child.stdout }).on('line', (line) => {
  log.write(line + '\n');
  let m;
  try { m = JSON.parse(line); } catch { return; }
  if (m.type === 'result') result = m;
  if (m.type !== 'assistant') return;
  turns.set(m.message.id, m.message.usage);
  for (const c of m.message.content) if (c.type === 'tool_use') tools.push({ minute: +((Date.now() - started) / 60_000).toFixed(1), tool: c.name, input: JSON.stringify(c.input).slice(0, 200) });
  if (turns.size > LIMIT_TURNS) stop('turn limit');
});
child.on('close', (code) => {
  clearTimeout(timer);
  try { process.kill(-child.pid, 'SIGKILL'); } catch {}
  const sum = (k) => [...turns.values()].reduce((t, u) => t + (u?.[k] || 0), 0);
  const report = {
    ref, model: MODEL, effort: EFFORT, stopped: stopped || 'finished', exit: code, minutes: +((Date.now() - started) / 60_000).toFixed(1), turns: turns.size,
    tokens: result?.usage || { output_tokens: sum('output_tokens'), input_tokens: sum('input_tokens'), cache_read_input_tokens: sum('cache_read_input_tokens'), cache_creation_input_tokens: sum('cache_creation_input_tokens') },
    tokens_with_helpers: result?.modelUsage ?? null, cost_usd: result?.total_cost_usd ?? null, questions: tools.filter((t) => t.tool === 'AskUserQuestion').length, final: result?.result ?? null, tools,
  };
  writeFileSync(join(out, 'run.json'), JSON.stringify(report, null, 1));
  console.log(JSON.stringify({ ...report, tools: tools.length, final: undefined }));
});
