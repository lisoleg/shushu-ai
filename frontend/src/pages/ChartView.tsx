/** 命盘总览页 - ChartView

布局：顶部（流派选择器+守恒指示灯）+ 左侧（PalaceGrid盘面）+ 右侧（ProofTree证明树）
*/

import React, { useEffect, useState } from 'react';
import {
  Box, Typography, Paper, Button, TextField, Grid, CircularProgress,
} from '@mui/material';
import PalaceGrid from '../components/PalaceGrid';
import ProofTree from '../components/ProofTree';
import SchoolSelector from '../components/SchoolSelector';
import ConservationIndicator from '../components/ConservationIndicator';
import { useChartStore } from '../stores/chartStore';
import { SchoolContext, ProofTreeNode } from '../types/index';
import apiClient from '../api/client';

const ChartView: React.FC = () => {
  const {
    chart, chartId, proofTree, school, conservation, selectedPalace,
    loading, error, setSchool, generateChart, selectPalace, setProofTree, setConservation,
  } = useChartStore();

  const [birthYear, setBirthYear] = useState(1990);
  const [birthMonth, setBirthMonth] = useState(6);
  const [birthDay, setBirthDay] = useState(15);
  const [birthHour, setBirthHour] = useState(12);

  const handleGenerate = async () => {
    await generateChart({ birthYear, birthMonth, birthDay, birthHour });
  };

  // 生成命盘后自动获取证明树和守恒检查
  useEffect(() => {
    if (chartId) {
      // 获取证明树
      apiClient.post('/proof/tree', { chart_id: chartId, school })
        .then(res => {
          if (res.data?.data?.trees) {
            setProofTree(res.data.data.trees);
          }
        })
        .catch(console.error);

      // 守恒检查
      apiClient.get(`/proof/conservation/${chartId}`)
        .then(res => {
          if (res.data?.data) {
            setConservation(res.data.data);
          }
        })
        .catch(console.error);
    }
  }, [chartId, school]);

  const handleNodeClick = (node: ProofTreeNode) => {
    selectPalace(node.source);
  };

  return (
    <Box>
      {/* 顶部控制栏 */}
      <Paper sx={{ p: 2, mb: 2, display: 'flex', alignItems: 'center', gap: 2, flexWrap: 'wrap' }}>
        <Typography variant="h6" sx={{ fontWeight: 700, mr: 1 }}>
          命盘总览
        </Typography>
        <SchoolSelector value={school} onChange={setSchool} />
        <ConservationIndicator
          conserved={conservation?.conserved ?? null}
          bornHuaCount={conservation?.bornHuaCount ?? 0}
          totalHuaCount={conservation?.totalHuaCount ?? 0}
        />
        <Box sx={{ display: 'flex', gap: 1, ml: 'auto', alignItems: 'center' }}>
          <TextField
            label="年" type="number" size="small" value={birthYear}
            onChange={e => setBirthYear(Number(e.target.value))}
            sx={{ width: 80 }}
          />
          <TextField
            label="月" type="number" size="small" value={birthMonth}
            onChange={e => setBirthMonth(Number(e.target.value))}
            sx={{ width: 64 }}
            inputProps={{ min: 1, max: 12 }}
          />
          <TextField
            label="日" type="number" size="small" value={birthDay}
            onChange={e => setBirthDay(Number(e.target.value))}
            sx={{ width: 64 }}
            inputProps={{ min: 1, max: 31 }}
          />
          <TextField
            label="时" type="number" size="small" value={birthHour}
            onChange={e => setBirthHour(Number(e.target.value))}
            sx={{ width: 64 }}
            inputProps={{ min: 0, max: 23 }}
          />
          <Button
            variant="contained"
            onClick={handleGenerate}
            disabled={loading}
            sx={{ bgcolor: '#4f46e5' }}
          >
            {loading ? <CircularProgress size={20} color="inherit" /> : '生成命盘'}
          </Button>
        </Box>
      </Paper>

      {error && (
        <Paper sx={{ p: 1.5, mb: 2, bgcolor: '#fef2f2', color: '#991b1b' }}>
          {error}
        </Paper>
      )}

      {/* 主内容区 */}
      <Grid container spacing={2}>
        {/* 左侧：盘面 */}
        <Grid item xs={12} md={7}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="subtitle2" sx={{ mb: 1, fontWeight: 600 }}>
              紫微斗数命盘
              {chart?.bornTiangan && (
                <span style={{ color: '#64748b', fontWeight: 400, marginLeft: 8 }}>
                  生年天干：{chart.bornTiangan}
                </span>
              )}
            </Typography>
            {chart ? (
              <PalaceGrid
                palaces={chart.palaces}
                selectedPalace={selectedPalace}
                onPalaceClick={selectPalace}
              />
            ) : (
              <Box sx={{ p: 4, textAlign: 'center', color: '#94a3b8' }}>
                请输入出生信息并点击"生成命盘"
              </Box>
            )}
          </Paper>
        </Grid>

        {/* 右侧：证明树 */}
        <Grid item xs={12} md={5}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="subtitle2" sx={{ mb: 1, fontWeight: 600 }}>
              飞宫证明树
              <span style={{ color: '#94a3b8', fontWeight: 400, marginLeft: 8 }}>
                ({proofTree.length} 条飞宫链)
              </span>
            </Typography>
            <ProofTree trees={proofTree} onNodeClick={handleNodeClick} />
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default ChartView;
