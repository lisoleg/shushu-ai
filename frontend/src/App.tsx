import React from 'react';
import { BrowserRouter, Routes, Route, Link as RouterLink } from 'react-router-dom';
import { AppBar, Toolbar, Typography, Container, Box, Link } from '@mui/material';
import ChartView from './pages/ChartView';
import FlyProof from './pages/FlyProof';
import ChallengeProof from './pages/ChallengeProof';
import SchoolCompare from './pages/SchoolCompare';

const navItems = [
  { label: '命盘总览', path: '/' },
  { label: '飞宫验证', path: '/fly' },
  { label: '质疑回溯', path: '/challenge' },
  { label: '流派对比', path: '/compare' },
];

const App: React.FC = () => {
  return (
    <BrowserRouter>
      <AppBar position="static" sx={{ bgcolor: '#4f46e5' }}>
        <Toolbar>
          <Typography variant="h6" component="div" sx={{ flexGrow: 0, mr: 4, fontWeight: 700 }}>
            数数AI
          </Typography>
          <Box sx={{ display: 'flex', gap: 2 }}>
            {navItems.map((item) => (
              <Link
                key={item.path}
                component={RouterLink}
                to={item.path}
                color="inherit"
                underline="hover"
                sx={{
                  fontSize: '0.9rem',
                  opacity: 0.85,
                  '&:hover': { opacity: 1 },
                }}
              >
                {item.label}
              </Link>
            ))}
          </Box>
        </Toolbar>
      </AppBar>
      <Container maxWidth="xl" sx={{ mt: 3, mb: 6 }}>
        <Routes>
          <Route path="/" element={<ChartView />} />
          <Route path="/fly" element={<FlyProof />} />
          <Route path="/challenge" element={<ChallengeProof />} />
          <Route path="/compare" element={<SchoolCompare />} />
        </Routes>
      </Container>
    </BrowserRouter>
  );
};

export default App;
