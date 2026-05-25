import React, { useState } from 'react';
import { Box, Tab, Tabs, Typography } from '@mui/material';
import { AddBusiness, ManageAccounts } from '@mui/icons-material';
import CandidateRegistrationForm from '@/components/marketplace/CandidateRegistrationForm';
import CandidateList from '@/components/marketplace/CandidateList';

const MarketplaceDashboard: React.FC = () => {
  const [tab, setTab] = useState(0);

  return (
    <Box>
      <Typography variant="h3" gutterBottom>Provider Marketplace</Typography>
      <Typography variant="subtitle1" color="text.secondary" sx={{ mb: 3 }}>
        Register new fruit suppliers and manage approval pipeline
      </Typography>

      <Tabs
        value={tab}
        onChange={(_, v) => setTab(v)}
        sx={{ mb: 3, borderBottom: 1, borderColor: 'divider' }}
      >
        <Tab icon={<AddBusiness />} label="Register Supplier" iconPosition="start" sx={{ gap: 1 }} />
        <Tab icon={<ManageAccounts />} label="Manage Candidates" iconPosition="start" sx={{ gap: 1 }} />
      </Tabs>

      {tab === 0 && <CandidateRegistrationForm />}
      {tab === 1 && <CandidateList />}
    </Box>
  );
};

export { MarketplaceDashboard };
export default MarketplaceDashboard;
