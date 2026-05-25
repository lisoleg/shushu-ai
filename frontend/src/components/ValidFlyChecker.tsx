/** ValidFly三条件验证面板 - ValidFlyChecker

逐条展示三条件的✓/✗状态。
*/

import React from 'react';
import { Box, Typography, Paper } from '@mui/material';
import { Check, Close } from '@mui/icons-material';
import { ValidFlyResult } from '../types/index';

interface ValidFlyCheckerProps {
  result: ValidFlyResult | null;
}

const conditions = [
  { key: 'sourceHasHua' as const, label: '源宫含化标记', desc: '源宫必须含有指定的四化标记（自化或飞入化）' },
  { key: 'targetNeqSource' as const, label: '目标宫≠源宫', desc: '飞宫目标不能是源宫自身' },
  { key: 'stepMatches' as const, label: '步长匹配', desc: 'Step(化, 流派) 计算的目标宫与传入目标一致' },
];

const ValidFlyChecker: React.FC<ValidFlyCheckerProps> = ({ result }) => {
  if (!result) {
    return (
      <Paper sx={{ p: 2, bgcolor: '#f8fafc' }}>
        <Typography variant="body2" color="text.secondary">
          请执行飞宫验证以查看结果
        </Typography>
      </Paper>
    );
  }

  return (
    <Paper sx={{ p: 2 }}>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1.5 }}>
        <Typography variant="subtitle2" sx={{ fontWeight: 700 }}>
          ValidFly 三条件验证
        </Typography>
        {result.valid ? (
          <Box sx={{ display: 'flex', alignItems: 'center', color: '#22c55e', fontWeight: 600, fontSize: '13px' }}>
            <Check sx={{ fontSize: 16 }} /> 通过
          </Box>
        ) : (
          <Box sx={{ display: 'flex', alignItems: 'center', color: '#ef4444', fontWeight: 600, fontSize: '13px' }}>
            <Close sx={{ fontSize: 16 }} /> 未通过
          </Box>
        )}
      </Box>

      {conditions.map((cond) => {
        const passed = result[cond.key];
        return (
          <Box
            key={cond.key}
            sx={{
              display: 'flex',
              alignItems: 'flex-start',
              gap: 1,
              py: 0.8,
              borderBottom: '1px solid #f1f5f9',
            }}
          >
            {passed ? (
              <Check sx={{ fontSize: 18, color: '#22c55e', mt: 0.1 }} />
            ) : (
              <Close sx={{ fontSize: 18, color: '#ef4444', mt: 0.1 }} />
            )}
            <Box>
              <Typography variant="body2" sx={{ fontWeight: 600, fontSize: '13px' }}>
                {cond.label}
              </Typography>
              <Typography variant="caption" color="text.secondary">
                {cond.desc}
              </Typography>
            </Box>
          </Box>
        );
      })}
    </Paper>
  );
};

export default ValidFlyChecker;
