const express = require('express');
const cors = require('cors');
const { spawn } = require('child_process');

const app = express();
app.use(cors());

let isRunning = false;
let lastResult = null;

app.get('/health', (_req, res) => {
  res.json({ status: 'healthy', service: 'e2e-runner', version: '1.0.0' });
});

app.get('/status', (_req, res) => {
  res.json({ running: isRunning, lastResult });
});

app.get('/run', (req, res) => {
  if (isRunning) {
    res.status(409).json({ error: 'Tests already running' });
    return;
  }

  res.setHeader('Content-Type', 'text/event-stream');
  res.setHeader('Cache-Control', 'no-cache');
  res.setHeader('Connection', 'keep-alive');
  res.setHeader('X-Accel-Buffering', 'no');
  res.flushHeaders();

  const send = (eventName, data) => {
    res.write(`event: ${eventName}\ndata: ${JSON.stringify(data)}\n\n`);
    if (typeof res.flush === 'function') res.flush();
  };

  isRunning = true;

  const proc = spawn('npx', [
    'playwright', 'test',
    '--reporter=./streaming-reporter.cjs',
    '--config=./playwright.config.js',
  ], {
    cwd: '/app',
    env: { ...process.env, FORCE_COLOR: '0' },
  });

  let buffer = '';

  proc.stdout.on('data', chunk => {
    buffer += chunk.toString();
    const lines = buffer.split('\n');
    buffer = lines.pop();
    for (const line of lines) {
      const trimmed = line.trim();
      if (!trimmed) continue;
      try {
        const event = JSON.parse(trimmed);
        send(event.event, event);
        if (event.event === 'done') {
          lastResult = event;
        }
      } catch {
        // non-JSON line (playwright warnings etc.) — ignore
      }
    }
  });

  proc.on('close', code => {
    isRunning = false;
    send('close', { code });
    res.end();
  });

  req.on('close', () => {
    if (isRunning) {
      proc.kill('SIGTERM');
      isRunning = false;
    }
  });
});

app.listen(5005, () => {
  console.log('E2E runner listening on port 5005');
});
