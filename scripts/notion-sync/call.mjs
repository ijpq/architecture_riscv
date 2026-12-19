// Call one Notion MCP tool through a throwaway local `codex app-server`.
//
//   echo '{"id":"<page-id>"}' | node scripts/notion-sync/call.mjs notion-fetch --text
//   node scripts/notion-sync/call.mjs notion-update-page < args.json
//
// stdin : JSON object with the tool arguments.
// stdout: the tool result as JSON, or only its `text` field with --text.
//
// Needs the Codex CLI with a logged-in `notion` MCP server (`codex mcp list`).
// It does not need a running HAPI/Codex session, unlike bridge.mjs.
// Only a failure to start the MCP client is retried, because then the tool
// was never invoked. Anything else, including a timeout, is reported as is:
// read the page back before repeating a write.
import { spawn } from 'node:child_process';
import readline from 'node:readline';

const [tool, ...flags] = process.argv.slice(2);
if (!tool || tool.startsWith('-')) {
    console.error('usage: call.mjs <notion-tool> [--text] < arguments.json');
    process.exit(2);
}
const textOnly = flags.includes('--text');

let input = '';
for await (const chunk of process.stdin) input += chunk;
const args = JSON.parse(input);

const NOT_STARTED = /MCP startup failed|OAuth metadata discovery failed/;

async function attempt() {
    const server = spawn('codex', ['app-server'], { stdio: ['pipe', 'pipe', 'ignore'] });
    const lines = readline.createInterface({ input: server.stdout });
    const pending = new Map();
    let sequence = 0;
    lines.on('line', line => {
        if (!line.trim()) return;
        let message;
        try { message = JSON.parse(line); } catch { return; }
        const entry = pending.get(message.id);
        if (!entry) return;
        pending.delete(message.id);
        clearTimeout(entry.timer);
        if (message.error) entry.reject(new Error(message.error.message || JSON.stringify(message.error)));
        else entry.resolve(message.result);
    });
    const request = (method, params) => new Promise((resolve, reject) => {
        const id = ++sequence;
        const timer = setTimeout(() => {
            pending.delete(id);
            reject(new Error(`${method} timed out; read the page back before repeating a write`));
        }, 60000);
        pending.set(id, { resolve, reject, timer });
        server.stdin.write(JSON.stringify({ id, method, params }) + '\n');
    });
    try {
        await request('initialize', {
            clientInfo: { name: 'cs152-notes', title: 'CS152 Notes', version: '1' },
            capabilities: { experimentalApi: true },
        });
        server.stdin.write(JSON.stringify({ method: 'initialized', params: {} }) + '\n');
        const started = await request('thread/start', { cwd: process.cwd(), ephemeral: true });
        const threadId = started.thread?.id || started.threadId || started.id;
        const result = await request('mcpServer/tool/call', {
            threadId, server: 'notion', tool, arguments: args,
        });
        if (result.isError) throw new Error(JSON.stringify(result.content));
        const text = (result.content || []).filter(item => item.type === 'text')
            .map(item => item.text).join('\n');
        try { return JSON.parse(text); } catch { return { text }; }
    } finally {
        server.kill();
    }
}

let lastError;
for (let round = 1; round <= 3; round++) {
    try {
        const data = await attempt();
        process.stdout.write(textOnly && typeof data.text === 'string'
            ? data.text
            : JSON.stringify(data, null, 2));
        process.stdout.write('\n');
        process.exit(0);
    } catch (error) {
        lastError = error;
        if (!NOT_STARTED.test(error.message)) break;
        await new Promise(resolve => setTimeout(resolve, 2000));
    }
}
console.error(lastError.message);
process.exit(1);
