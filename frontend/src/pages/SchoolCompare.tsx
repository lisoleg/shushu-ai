/** 流派对比页 - SchoolCompare

左右双栏对比 + 矛盾面板。
*/

import React, { useState } from 'react';
import {
  Box, Typography, Paper, Button, TextField, Grid, CircularProgress,
  FormControl, InputLabel, Select, MenuItem, SelectChangeEvent, Chip,
} from '@mui/material';
import PalaceGrid from '../components/PalaceGrid';
import ContradictionPanel from '../components/ContradictionPanel';
import { useChartStore } from '../stores/chartStore';
import { SchoolContext } from '../types/index';
import { compareSchools } from '../api/schoolApi';
import { SchoolCompareResponse as CompareResult } from '../types/api';

const SCHOOL_OPTIONS = [SchoolContext.ZHONGZHOU, SchoolContext.FEIXING, SchoolContext.HUIMIN];

const SchoolCompare: React.FC = () => {
  const { school } = useChartStore();
  const [birthYear, setBirthYear] = useState(1990);
  const [birthMonth, setBirthMonth] = useState(6);
  const [birthDay, setBirthDay] = useState(15);
  const [birthHour, setBirthHour] = useState(12);
  const [school1, setSchool1] = useState(SchoolContext.ZHONGZHOU);
  const [school2, setSchool2] = useState(SchoolContext.FEIXING);
  const [result, setResult] = useState<CompareResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedPalace, setSelectedPalace] = useState<string | null>(null);

  const handleCompare = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await compareSchools({
        birth_year: birthYear,
        birth_month: birthMonth,
        birth_day: birthDay,
        birth_hour: birthHour,
        schools: [school1, school2],
      });
      setResult(res);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || '对比失败');
    } finally {
      setLoading(false);
    }
  };

  // 将API响应中的chart转换为PalaceGrid所需的格式
  const mapPalaces = (chart: any) => {
    const palaces: Record<string, any> = {};
    if (chart?.palaces) {
      for (const [name, pc] of Object.entries(chart.palaces)) {
        const p = pc as any;
        palaces[name] = {
          mainStars: p.mainStars || [],
          selfHua: (p.selfHua || []).map((h: string) => h),
          flyingHua: (p.flyingHua || []).map((fh: any) => ({ source: fh.source, hua: fh.hua })),
          tiangan: p.tiangan,
        };
      }
    }
    return palaces;
  };

  const chart1 = result?.charts?.[school1];
  const chart2 = result?.charts?.[school2];

  return (
    <Box>
      <Typography variant="h5" sx={{ fontWeight: 700, mb: 2 }}>
        流派对比
      </Typography>

      {/* 控制面板 */}
      <Paper sx={{ p: 2, mb: 2 }}>
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={6} md={2}>
            <TextField
              fullWidth size="small" label="年" type="number"
              value={birthYear} onChange={e => setBirthYear(Number(e.target.value))}
            />
          </Grid>
          <Grid item xs={6} md={2}>
            <TextField
              fullWidth size="small" label="月" type="number"
              value={birthMonth} onChange={e => setBirthMonth(Number(e.target.value))}
              inputProps={{ min: 1, max: 12 }}
            />
          </Grid>
          <Grid item xs={6} md={2}>
            <TextField
              fullWidth size="small" label="日" type="number"
              value={birthDay} onChange={e => setBirthDay(Number(e.target.value))}
              inputProps={{ min: 1, max: 31 }}
            />
          </Grid>
          <Grid item xs={6} md={2}>
            <TextField
              fullWidth size="small" label="时" type="number"
              value={birthHour} onChange={e => setBirthHour(Number(e.target.value))}
              inputProps={{ min: 0, max: 23 }}
            />
          </Grid>
          <Grid item xs={6} md={2}>
            <FormControl fullWidth size="small">
              <InputLabel>流派A</InputLabel>
              <Select value={school1} label="流派A" onChange={(e: SelectChangeEvent) => setSchool1(e.target.value as SchoolContext)}>
                {SCHOOL_OPTIONS.map(s => <MenuItem key={s} value={s}>{s}</MenuItem>)}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={6} md={2}>
            <FormControl fullWidth size="small">
              <InputLabel>流派B</InputLabel>
              <Select value={school2} label="流派B" onChange={(e: SelectChangeEvent) => setSchool2(e.target.value as SchoolContext)}>
                {SCHOOL_OPTIONS.map(s => <MenuItem key={s} value={s}>{s}</MenuItem>)}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12}>
            <Button
              variant="contained"
              onClick={handleCompare}
              disabled={loading || school1 === school2}
              sx={{ bgcolor: '#4f46e5' }}
            >
              {loading ? <CircularProgress size={20} color="inherit" /> : '对比流派'}
            </Button>
          </Grid>
        </Grid>
      </Paper>

      {error && (
        <Paper sx={{ p: 1.5, mb: 2, bgcolor: '#fef2f2', color: '#991b1b' }}>
          {error}
        </Paper>
      )}

      {/* 步长规则对比 */}
      {result?.stepRuleComparison && (
        <Paper sx={{ p: 2, mb: 2 }}>
          <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1 }}>
            步长规则对比
          </Typography>
          <Box sx={{ display: 'flex', gap: 2 }}>
            {Object.entries(result.stepRuleComparison.schools).map(([name, rules]) => (
              <Box key={name} sx={{ flex: 1 }}>
                <Typography variant="body2" fontWeight={600}>{name}</Typography>
                <Box sx={{ display: 'flex', gap: 1, mt: 0.5 }}>
                  {Object.entries(rules as Record<string, number>).map(([hua, offset]) => (
                    <Chip key={hua} label={`${hua}:${offset > 0 ? '+' : ''}${offset}`} size="small" variant="outlined" />
                  ))}
                </Box>
              </Box>
            ))}
          </Box>
          {result.stepRuleComparison.differences.length > 0 && (
            <Box sx={{ mt: 1, color: '#f59e0b', fontSize: '12px' }}>
              ⚠ 存在 {result.stepRuleComparison.differences.length} 处步长差异
            </Box>
          )}
        </Paper>
      )}

      {/* 双栏对比 */}
      {result && (
        <Grid container spacing={2}>
          <Grid item xs={12} md={6}>
            <Paper sx={{ p: 2 }}>
              <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1 }}>
                <Chip label={school1} size="small" color="primary" sx={{ mr: 1 }} />
                {school1}命盘
              </Typography>
              {chart1 && (
                <PalaceGrid
                  palaces={mapPalaces(chart1)}
                  selectedPalace={selectedPalace}
                  onPalaceClick={setSelectedPalace}
                />
              )}
            </Paper>
          </Grid>
          <Grid item xs={12} md={6}>
            <Paper sx={{ p: 2 }}>
              <Typography variant="subtitle2" sx={{ fontWeight: 600, mb: 1 }}>
                <Chip label={school2} size="small" color="secondary" sx={{ mr: 1 }} />
                {school2}命盘
              </Typography>
              {chart2 && (
                <PalaceGrid
                  palaces={mapPalaces(chart2)}
                  selectedPalace={selectedPalace}
                  onPalaceClick={setSelectedPalace}
                />
              )}
            </Paper>
          </Grid>
        </Grid>
      )}

      {/* 矛盾面板 */}
      {result?.contradictions && (
        <ContradictionPanel
          contradictions={result.contradictions.contradictions || []}
          comparedSchools={result.contradictions.comparedSchools || [school1, school2]}
        />
      )}
    </Box>
  );
};

export default SchoolCompare;
