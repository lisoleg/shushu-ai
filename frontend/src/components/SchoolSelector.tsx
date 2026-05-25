/** 流派选择组件 - SchoolSelector

切换流派后触发重新计算。
*/

import React from 'react';
import { FormControl, InputLabel, Select, MenuItem, SelectChangeEvent } from '@mui/material';
import { SchoolContext } from '../types/index';

interface SchoolSelectorProps {
  value: SchoolContext;
  onChange: (school: SchoolContext) => void;
}

const SCHOOL_OPTIONS = [
  { value: SchoolContext.ZHONGZHOU, label: '中州派', desc: '默认：禄+1 权+3 科+6 忌-2' },
  { value: SchoolContext.FEIXING, label: '飞星派', desc: '禄+1 权+2 科+4 忌-1' },
  { value: SchoolContext.HUIMIN, label: '惠民派', desc: '禄+2 权+4 科+8 忌-3' },
];

const SchoolSelector: React.FC<SchoolSelectorProps> = ({ value, onChange }) => {
  const handleChange = (e: SelectChangeEvent) => {
    onChange(e.target.value as SchoolContext);
  };

  return (
    <FormControl size="small" sx={{ minWidth: 140 }}>
      <InputLabel>流派</InputLabel>
      <Select value={value} label="流派" onChange={handleChange}>
        {SCHOOL_OPTIONS.map((opt) => (
          <MenuItem key={opt.value} value={opt.value}>
            <Box sx={{ display: 'flex', flexDirection: 'column' }}>
              <span style={{ fontWeight: 600 }}>{opt.label}</span>
              <span style={{ fontSize: '10px', color: '#94a3b8' }}>{opt.desc}</span>
            </Box>
          </MenuItem>
        ))}
      </Select>
    </FormControl>
  );
};

// Need Box import
import { Box } from '@mui/material';

export default SchoolSelector;
