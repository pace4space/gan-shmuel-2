import React from 'react';
import {
  Box,
  Typography,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Chip,
  Alert,
  Skeleton,
  Accordion,
  AccordionSummary,
  AccordionDetails,
} from '@mui/material';
import {
  Warning,
  Info,
  LocalShipping,
  ExpandMore,
  Assignment,
} from '@mui/icons-material';
import { useShiftHandoff } from '@/hooks';

export const HandoffInfo: React.FC = () => {
  const { data: handoff, isLoading, error } = useShiftHandoff();

  if (isLoading) {
    return (
      <Box>
        <Skeleton variant="text" width="60%" height={24} />
        <Skeleton variant="rectangular" width="100%" height={120} sx={{ mt: 1, borderRadius: 1 }} />
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error">
        Failed to load handoff information
      </Alert>
    );
  }

  if (!handoff) {
    return (
      <Typography variant="body2" color="text.secondary">
        No handoff information available
      </Typography>
    );
  }

  return (
    <Box>
      {/* System Alerts */}
      {handoff.system_alerts && handoff.system_alerts.length > 0 && (
        <Accordion defaultExpanded sx={{ mb: 2 }}>
          <AccordionSummary expandIcon={<ExpandMore />}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <Warning color="warning" />
              <Typography variant="subtitle2">
                System Alerts ({handoff.system_alerts.length})
              </Typography>
            </Box>
          </AccordionSummary>
          <AccordionDetails>
            <List dense>
              {handoff.system_alerts.map((alert, index) => (
                <ListItem key={index}>
                  <ListItemIcon>
                    <Warning color="warning" fontSize="small" />
                  </ListItemIcon>
                  <ListItemText primary={alert} />
                </ListItem>
              ))}
            </List>
          </AccordionDetails>
        </Accordion>
      )}

      {/* Pending Issues */}
      {handoff.pending_issues && handoff.pending_issues.length > 0 && (
        <Accordion sx={{ mb: 2 }}>
          <AccordionSummary expandIcon={<ExpandMore />}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <Assignment color="error" />
              <Typography variant="subtitle2">
                Pending Issues ({handoff.pending_issues.length})
              </Typography>
            </Box>
          </AccordionSummary>
          <AccordionDetails>
            <List dense>
              {handoff.pending_issues.map((issue, index) => (
                <ListItem key={index}>
                  <ListItemIcon>
                    <Assignment color="error" fontSize="small" />
                  </ListItemIcon>
                  <ListItemText primary={issue} />
                </ListItem>
              ))}
            </List>
          </AccordionDetails>
        </Accordion>
      )}

      {/* Active Sessions */}
      {handoff.active_sessions && handoff.active_sessions.length > 0 && (
        <Accordion sx={{ mb: 2 }}>
          <AccordionSummary expandIcon={<ExpandMore />}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <LocalShipping color="info" />
              <Typography variant="subtitle2">
                Active Sessions ({handoff.active_sessions.length})
              </Typography>
            </Box>
          </AccordionSummary>
          <AccordionDetails>
            <List dense>
              {handoff.active_sessions.map((session) => (
                <ListItem key={session.session_id}>
                  <ListItemIcon>
                    <LocalShipping color="info" fontSize="small" />
                  </ListItemIcon>
                  <ListItemText
                    primary={`Truck: ${session.truck}`}
                    secondary={
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mt: 0.5 }}>
                        <Typography variant="caption" color="text.secondary">
                          Started: {new Date(session.started).toLocaleString()}
                        </Typography>
                        <Chip
                          label={session.status}
                          size="small"
                          variant="outlined"
                          color="info"
                        />
                      </Box>
                    }
                  />
                </ListItem>
              ))}
            </List>
          </AccordionDetails>
        </Accordion>
      )}

      {/* Previous Shift Info */}
      {handoff.previous_shift && (
        <Accordion>
          <AccordionSummary expandIcon={<ExpandMore />}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <Info color="primary" />
              <Typography variant="subtitle2">
                Previous Shift
              </Typography>
            </Box>
          </AccordionSummary>
          <AccordionDetails>
            <Typography variant="body2" color="text.secondary">
              {JSON.stringify(handoff.previous_shift, null, 2)}
            </Typography>
          </AccordionDetails>
        </Accordion>
      )}

      {/* Current Status */}
      <Box sx={{ mt: 2 }}>
        <Typography variant="subtitle2" gutterBottom>
          Current Status
        </Typography>
        <Box sx={{ p: 2, bgcolor: 'grey.50', borderRadius: 1 }}>
          <Typography variant="body2" color="text.secondary">
            {JSON.stringify(handoff.current_status, null, 2)}
          </Typography>
        </Box>
      </Box>

      {/* Show message if no important information */}
      {(!handoff.system_alerts || handoff.system_alerts.length === 0) &&
       (!handoff.pending_issues || handoff.pending_issues.length === 0) &&
       (!handoff.active_sessions || handoff.active_sessions.length === 0) && (
        <Alert severity="success" sx={{ mt: 2 }}>
          <Typography variant="body2">
            All clear - no alerts, issues, or active sessions to report
          </Typography>
        </Alert>
      )}
    </Box>
  );
};