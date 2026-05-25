/** 飞宫验证页 - FlyProof

飞宫操作表单 + ValidFlyChecker验证结果。
*/

import React, { useState } from 'react';
import {
  Box, Typography, Paper, Button, FormControl, InputLabel,
  Select, MenuItem, SelectChangeEvent, Grid, CircularProgress,
} from '@mui/material';
import ValidFlyChecker from '../components/ValidFlyChecker';
import { useChartStore } from '../stores/chartStore';
import { Hua, PALACE_LIST } from '../types/index';
import { executeFly, validateFly } from '../api/flyApi';
import { FlyResponse, ValidFlyResult as ValidFlyResultType } from '../types/api';

const FlyProof: React.FC = () => {
  const { chartId, school, chart } = useChartStore();
  const [sourcePalace, setSourcePalace] = useState('');
  const [huaType, setHuaType] = useState<Hua>(Hua.LU);
  const [flyResult, setFlyResult] = useState<FlyResponse | null>(null);
  const [validResult, setValidResult] = useState<ValidFlyResultType | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleExecuteFly = async () => {
    if (!chartId || !sourcePalace) return;
    setLoading(true);
    setError(null);
    try {
      const result = await executeFly({
        chart_id: chartId,
        palace: sourcePalace,
        hua: huaType,
        school,
      });
      setFlyResult(result);

      // 自动验证
      const vResult = await validateFly({
        chart_id: chartId,
        source: sourcePalace,
        hua: huaType,
        target: result.target,
        school,
      });
      setValidResult(vResult);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || '飞宫操作失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box>
      <Typography variant="h5" sx={{ fontWeight: 700, mb: 2 }}>
        飞宫验证
      </Typography>

      {!chartId && (
        <Paper sx={{ p: 2, mb: 2, bgcolor: '#fffbeb' }}>
          请先在"命盘总览"页生成命盘
        </Paper>
      )}

      <Grid container spacing={2}>
        {/* 飞宫操作表单 */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 2 }}>
              飞宫操作
            </Typography>

            <FormControl fullWidth size="small" sx={{ mb: 2 }}>
              <InputLabel>源宫位</InputLabel>
              <Select
                value={sourcePalace}
                label="源宫位"
                onChange={(e: SelectChangeEvent) => setSourcePalace(e.target.value)}
              >
                {PALACE_LIST.map(p => (
                  <MenuItem key={p} value={p}>{p}</MenuItem>
                ))}
              </Select>
            </FormControl>

            <FormControl fullWidth size="small" sx={{ mb: 2 }}>
              <InputLabel>四化类型</InputLabel>
              <Select
                value={huaType}
                label="四化类型"
                onChange={(e: SelectChangeEvent) => setHuaType(e.target.value as Hua)}
              >
                <MenuItem value="禄">化禄（顺行1宫）</MenuItem>
                <MenuItem value="权">化权（顺行3宫）</MenuItem>
                <MenuItem value="科">化科（顺行6宫）</MenuItem>
                <MenuItem value="忌">化忌（逆行2宫）</MenuItem>
              </Select>
            </FormControl>

            <Button
              variant="contained"
              fullWidth
              onClick={handleExecuteFly}
              disabled={loading || !chartId || !sourcePalace}
              sx={{ bgcolor: '#4f46e5' }}
            >
              {loading ? <CircularProgress size={20} color="inherit" /> : '执行飞宫并验证'}
            </Button>

            {error && (
              <Box sx={{ mt: 1, p: 1, bgcolor: '#fef2f2', color: '#991b1b', borderRadius: 1, fontSize: '13px' }}>
                {error}
              </Box>
            )}

            {/* 飞宫结果 */}
            {flyResult && (
              <Box sx={{ mt: 2, p: 1.5, bgcolor: '#f0fdf4', borderRadius: 1, border: '1px solid #bbf7d0' }}>
                <Typography variant="body2" sx={{ fontWeight: 600 }}>
                  {flyResult.source} → 化{flyResult.hua} → {flyResult.target}
                </Typography>
                <Typography variant="caption" color="text.secondary">
                  步长偏移: {flyResult.stepOffset > 0 ? '+' : ''}{flyResult.stepOffset}
                </Typography>
              </Box>
            )}
          </Paper>
        </Grid>

        {/* ValidFly验证结果 */}
        <Grid item xs={12} md={6}>
          <ValidFlyChecker result={validResult} />
        </Grid>
      </Grid>
    </Box>
  );
};

export default FlyProof;
