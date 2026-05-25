/** 矛盾展示面板 - ContradictionPanel

展示多流派对比中发现的矛盾。
*/

import React from 'react';
import { Box, Typography, Paper, Chip, Alert } from '@mui/material';
import { Warning } from '@mui/icons-material';

interface Contradiction {
  palace: string;
  type: string;
  school1: string;
  school1Value: string[];
  school2: string;
  school2Value: string[];
}

interface ContradictionPanelProps {
  contradictions: Contradiction[];
  comparedSchools: string[];
}

const ContradictionPanel: React.FC<ContradictionPanelProps> = ({ contradictions, comparedSchools }) => {
  if (contradictions.length === 0) {
    return (
      <Alert severity="success" sx={{ mt: 2 }}>
        各流派无矛盾：{comparedSchools.join(' vs ')}
      </Alert>
    );
  }

  return (
    <Paper sx={{ p: 2, mt: 2 }}>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1.5 }}>
        <Warning sx={{ color: '#f59e0b' }} />
        <Typography variant="subtitle2" sx={{ fontWeight: 700 }}>
          发现 {contradictions.length} 处矛盾
        </Typography>
      </Box>

      {contradictions.map((c, idx) => (
        <Box
          key={idx}
          sx={{
            p: 1.5,
            mb: 1,
            bgcolor: '#fffbeb',
            borderRadius: 1,
            border: '1px solid #fde68a',
          }}
        >
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 0.5 }}>
            <Chip label={c.palace} size="small" color="primary" variant="outlined" />
            <Chip label={c.type === 'selfHua_difference' ? '自化差异' : '飞宫化差异'} size="small" color="warning" />
          </Box>
          <Box sx={{ display: 'flex', gap: 2, mt: 0.5 }}>
            <Box>
              <Typography variant="caption" fontWeight={600}>{c.school1}</Typography>
              <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap', mt: 0.3 }}>
                {c.school1Value.map((v, i) => (
                  <Chip key={i} label={v} size="small" variant="filled" sx={{ fontSize: '10px' }} />
                ))}
              </Box>
            </Box>
            <Typography variant="body2" sx={{ color: '#ef4444', fontWeight: 700 }}>≠</Typography>
            <Box>
              <Typography variant="caption" fontWeight={600}>{c.school2}</Typography>
              <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap', mt: 0.3 }}>
                {c.school2Value.map((v, i) => (
                  <Chip key={i} label={v} size="small" variant="filled" sx={{ fontSize: '10px' }} />
                ))}
              </Box>
            </Box>
          </Box>
        </Box>
      ))}
    </Paper>
  );
};

export default ContradictionPanel;
