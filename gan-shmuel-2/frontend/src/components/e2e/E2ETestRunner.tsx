import React, { useState, useRef, useCallback } from 'react';
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Collapse,
  Divider,
  IconButton,
  LinearProgress,
  Paper,
  Tooltip,
  Typography,
} from '@mui/material';
import {
  PlayArrow,
  CheckCircle,
  Cancel,
  RadioButtonUnchecked,
  ExpandMore,
  ExpandLess,
  Refresh,
  AccessTime,
} from '@mui/icons-material';

type TestStatus = 'idle' | 'pending' | 'running' | 'passed' | 'failed' | 'timedOut';

interface TestItem {
  title: string;
  fullTitle: string;
  status: TestStatus;
  duration?: number;
  error?: string;
}

interface RunState {
  phase: 'idle' | 'running' | 'done';
  tests: TestItem[];
  startedAt?: number;
  elapsed?: number;
  passed: number;
  failed: number;
}

const INITIAL_STATE: RunState = {
  phase: 'idle',
  tests: [],
  passed: 0,
  failed: 0,
};

const StatusIcon: React.FC<{ status: TestStatus }> = ({ status }) => {
  switch (status) {
    case 'passed':
      return <CheckCircle sx={{ color: 'success.main', fontSize: 20 }} />;
    case 'failed':
    case 'timedOut':
      return <Cancel sx={{ color: 'error.main', fontSize: 20 }} />;
    case 'running':
      return <CircularProgress size={18} thickness={5} />;
    case 'pending':
      return <RadioButtonUnchecked sx={{ color: 'text.disabled', fontSize: 20 }} />;
    default:
      return <RadioButtonUnchecked sx={{ color: 'text.disabled', fontSize: 20 }} />;
  }
};

const statusColor = (s: TestStatus) =>
  s === 'passed' ? 'success.light' : s === 'failed' || s === 'timedOut' ? 'error.light' : 'transparent';

const TestRow: React.FC<{ test: TestItem; index: number }> = ({ test, index }) => {
  const [open, setOpen] = useState(false);
  const hasError = !!test.error;

  return (
    <Box>
      <Box
        sx={{
          display: 'flex',
          alignItems: 'center',
          gap: 1.5,
          px: 2,
          py: 1,
          bgcolor: test.status === 'running' ? 'action.hover' : 'transparent',
          borderLeft: '3px solid',
          borderColor: statusColor(test.status),
          transition: 'all 0.2s ease',
        }}
      >
        <Typography variant="body2" sx={{ color: 'text.disabled', minWidth: 20, textAlign: 'right' }}>
          {index + 1}
        </Typography>
        <StatusIcon status={test.status} />
        <Typography
          variant="body2"
          sx={{
            flex: 1,
            fontWeight: test.status === 'running' ? 600 : 400,
            color: test.status === 'passed'
              ? 'text.primary'
              : test.status === 'failed' || test.status === 'timedOut'
              ? 'error.dark'
              : 'text.secondary',
          }}
        >
          {test.title}
        </Typography>
        {test.duration !== undefined && (
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
            <AccessTime sx={{ fontSize: 13, color: 'text.disabled' }} />
            <Typography variant="caption" color="text.disabled">
              {(test.duration / 1000).toFixed(1)}s
            </Typography>
          </Box>
        )}
        {hasError && (
          <IconButton size="small" onClick={() => setOpen(o => !o)}>
            {open ? <ExpandLess fontSize="small" /> : <ExpandMore fontSize="small" />}
          </IconButton>
        )}
      </Box>
      {hasError && (
        <Collapse in={open}>
          <Box sx={{ px: 3, py: 1.5, bgcolor: 'error.50', borderLeft: '3px solid', borderColor: 'error.light' }}>
            <Typography
              variant="caption"
              component="pre"
              sx={{
                fontFamily: 'monospace',
                whiteSpace: 'pre-wrap',
                wordBreak: 'break-word',
                color: 'error.dark',
                m: 0,
                fontSize: '0.72rem',
              }}
            >
              {test.error}
            </Typography>
          </Box>
        </Collapse>
      )}
    </Box>
  );
};

const E2ETestRunner: React.FC = () => {
  const [state, setState] = useState<RunState>(INITIAL_STATE);
  const [connectionError, setConnectionError] = useState<string | null>(null);
  const esRef = useRef<EventSource | null>(null);
  const startTimeRef = useRef<number>(0);

  const handleRun = useCallback(() => {
    if (esRef.current) {
      esRef.current.close();
    }
    setConnectionError(null);
    startTimeRef.current = Date.now();
    setState({ phase: 'running', tests: [], passed: 0, failed: 0, startedAt: Date.now() });

    const es = new EventSource('/api/e2e/run');
    esRef.current = es;

    es.addEventListener('begin', (e) => {
      const data = JSON.parse(e.data);
      setState(prev => ({
        ...prev,
        tests: data.tests.map((t: { title: string; fullTitle: string }) => ({
          ...t,
          status: 'pending' as TestStatus,
        })),
      }));
    });

    es.addEventListener('test_begin', (e) => {
      const { title } = JSON.parse(e.data);
      setState(prev => ({
        ...prev,
        tests: prev.tests.map(t => t.title === title ? { ...t, status: 'running' } : t),
      }));
    });

    es.addEventListener('test_end', (e) => {
      const { title, status, duration, error } = JSON.parse(e.data);
      setState(prev => ({
        ...prev,
        passed: prev.passed + (status === 'passed' ? 1 : 0),
        failed: prev.failed + (status !== 'passed' ? 1 : 0),
        tests: prev.tests.map(t =>
          t.title === title ? { ...t, status, duration, error: error ?? undefined } : t,
        ),
      }));
    });

    es.addEventListener('done', () => {
      setState(prev => ({
        ...prev,
        phase: 'done',
        elapsed: Date.now() - startTimeRef.current,
      }));
    });

    es.addEventListener('close', () => {
      es.close();
      esRef.current = null;
      setState(prev => ({ ...prev, phase: 'done', elapsed: Date.now() - startTimeRef.current }));
    });

    es.onerror = () => {
      if (es.readyState === EventSource.CLOSED) return;
      setConnectionError('Cannot connect to E2E runner. Is the e2e-runner service up?');
      es.close();
      esRef.current = null;
      setState(prev => ({ ...prev, phase: 'idle' }));
    };
  }, []);

  const handleReset = useCallback(() => {
    if (esRef.current) {
      esRef.current.close();
      esRef.current = null;
    }
    setState(INITIAL_STATE);
    setConnectionError(null);
  }, []);

  const { phase, tests, passed, failed, elapsed } = state;
  const total = tests.length;
  const done = passed + failed;
  const allPassed = phase === 'done' && failed === 0 && total > 0;

  return (
    <Paper sx={{ p: 3 }}>
      <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
        <Box>
          <Typography variant="h6">Playwright E2E Test Suite</Typography>
          <Typography variant="body2" color="text.secondary">
            Provider Marketplace — {total || 7} tests • Chromium
          </Typography>
        </Box>
        <Box sx={{ display: 'flex', gap: 1 }}>
          {phase !== 'idle' && (
            <Tooltip title="Reset">
              <IconButton onClick={handleReset} size="small">
                <Refresh />
              </IconButton>
            </Tooltip>
          )}
          <Button
            variant="contained"
            startIcon={phase === 'running' ? <CircularProgress size={16} color="inherit" /> : <PlayArrow />}
            onClick={handleRun}
            disabled={phase === 'running'}
            color={allPassed ? 'success' : 'primary'}
          >
            {phase === 'running' ? 'Running…' : phase === 'done' ? 'Run Again' : 'Run Tests'}
          </Button>
        </Box>
      </Box>

      {connectionError && (
        <Alert severity="error" sx={{ mb: 2 }} onClose={() => setConnectionError(null)}>
          {connectionError}
        </Alert>
      )}

      {/* Summary chips */}
      {(phase === 'running' || phase === 'done') && total > 0 && (
        <Box sx={{ display: 'flex', gap: 1.5, mb: 2, flexWrap: 'wrap', alignItems: 'center' }}>
          <Chip
            label={`${passed} passed`}
            color="success"
            size="small"
            variant={passed > 0 ? 'filled' : 'outlined'}
            icon={<CheckCircle />}
          />
          {failed > 0 && (
            <Chip
              label={`${failed} failed`}
              color="error"
              size="small"
              icon={<Cancel />}
            />
          )}
          {phase === 'running' && (
            <Chip
              label={`${total - done} pending`}
              size="small"
              variant="outlined"
            />
          )}
          {phase === 'done' && elapsed !== undefined && (
            <Chip
              label={`${(elapsed / 1000).toFixed(1)}s total`}
              size="small"
              variant="outlined"
              icon={<AccessTime />}
            />
          )}
        </Box>
      )}

      {/* Progress bar */}
      {phase === 'running' && total > 0 && (
        <LinearProgress
          variant="determinate"
          value={(done / total) * 100}
          sx={{ mb: 2, borderRadius: 1, height: 6 }}
        />
      )}

      {/* Final banner */}
      {phase === 'done' && (
        <Alert severity={allPassed ? 'success' : 'error'} sx={{ mb: 2 }}>
          {allPassed
            ? `All ${total} tests passed in ${((elapsed ?? 0) / 1000).toFixed(1)}s`
            : `${failed} of ${total} tests failed`}
        </Alert>
      )}

      {/* Test list */}
      {tests.length > 0 ? (
        <Paper variant="outlined" sx={{ overflow: 'hidden' }}>
          {tests.map((test, i) => (
            <React.Fragment key={test.fullTitle}>
              {i > 0 && <Divider />}
              <TestRow test={test} index={i} />
            </React.Fragment>
          ))}
        </Paper>
      ) : phase === 'idle' ? (
        <Box
          sx={{
            border: '2px dashed',
            borderColor: 'divider',
            borderRadius: 2,
            p: 6,
            textAlign: 'center',
          }}
        >
          <PlayArrow sx={{ fontSize: 48, color: 'text.disabled', mb: 1 }} />
          <Typography variant="body1" color="text.secondary" fontWeight={500}>
            Press "Run Tests" to execute the Playwright suite live
          </Typography>
          <Typography variant="body2" color="text.disabled" mt={0.5}>
            Results stream in real time as each test completes
          </Typography>
        </Box>
      ) : null}
    </Paper>
  );
};

export default E2ETestRunner;
