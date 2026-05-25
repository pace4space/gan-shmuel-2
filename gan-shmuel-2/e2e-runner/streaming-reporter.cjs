/** Playwright reporter that writes one JSON line per event to stdout for SSE streaming. */
class StreamingReporter {
  onBegin(_config, suite) {
    const tests = suite.allTests().map(t => ({
      title: t.title,
      fullTitle: t.titlePath().filter(Boolean).join(' › '),
    }));
    this._write({ event: 'begin', tests });
  }

  onTestBegin(test) {
    this._write({ event: 'test_begin', title: test.title });
  }

  onTestEnd(test, result) {
    this._write({
      event: 'test_end',
      title: test.title,
      status: result.status,
      duration: result.duration,
      error: result.error?.message ?? null,
    });
  }

  onEnd(result) {
    this._write({ event: 'done', status: result.status, duration: result.duration ?? 0 });
  }

  _write(data) {
    process.stdout.write(JSON.stringify(data) + '\n');
  }
}

module.exports = StreamingReporter;
