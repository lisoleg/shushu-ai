/** 四化守恒状态指示灯 - ConservationIndicator

守恒=绿，违反=红。
*/

import React from 'react';
import { Box, Tooltip, Typography } from '@mui/material';

interface ConservationIndicatorProps {
  conserved: boolean | null;
  bornHuaCount: number;
  totalHuaCount: number;
}

const ConservationIndicator: React.FC<ConservationIndicatorProps> = ({
  conserved,
  bornHuaCount,
  totalHuaCount,
}) => {
  const color = conserved === null ? '#94a3b8' : conserved ? '#22c55e' : '#ef4444';
  const label = conserved === null ? '未检验' : conserved ? '守恒' : '违反';

  return (
    <Tooltip
      title={`生年四化: ${bornHuaCount}, 总计: ${totalHuaCount}, 状态: ${label}`}
      arrow
    >
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
        <Box
          sx={{
            width: 10,
            height: 10,
            borderRadius: '50%',
            bgcolor: color,
            boxShadow: conserved ? '0 0 4px #22c55e' : conserved === false ? '0 0 4px #ef4444' : 'none',
          }}
        />
        <Typography variant="caption" sx={{ color, fontWeight: 600, fontSize: '11px' }}>
          四化{label}
        </Typography>
      </Box>
    </Tooltip>
  );
};

export default ConservationIndicator;
