/** 质疑回溯页 - ChallengeProof

质疑节点回溯验证详情。
*/

import React, { useState } from 'react';
import {
  Box, Typography, Paper, Button, TextField, Grid, CircularProgress,
  List, ListItem, ListItemIcon, ListItemText,
} from '@mui/material';
import { ArrowForward, CheckCircle, Cancel } from '@mui/icons-material';
import { useChartStore } from '../stores/chartStore';
import apiClient from '../api/client';

interface PathNode {
  id: string;
  source: string;
  hua: string;
  target: string;
  valid: boolean;
  stepOffset: number;
  validationDetail: {
    sourceHasHua: boolean;
    targetNeqSource: boolean;
    stepMatches: boolean;
  };
}

interface ChallengeResult {
  found: boolean;
  nodeId: string;
  node: PathNode | null;
  path: PathNode[];
  pathLength: number;
  valid: boolean | null;
  validationDetail: { sourceHasHua: boolean; targetNeqSource: boolean; stepMatches: boolean } | null;
  message: string;
}

const HUA_COLOR: Record<string, string> = {
  '禄': '#166534', '权': '#92400e', '科': '#1e40af', '忌': '#991b1b',
};

const ChallengeProof: React.FC = () => {
  const { chartId, school } = useChartStore();
  const [nodeId, setNodeId] = useState('');
  const [result, setResult] = useState<ChallengeResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleChallenge = async () => {
    if (!chartId || !nodeId) return;
    setLoading(true);
    setError(null);
    try {
      const res = await apiClient.post('/proof/challenge', {
        chart_id: chartId,
        node_id: nodeId,
        school,
      });
      setResult(res.data.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || '质疑操作失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box>
      <Typography variant="h5" sx={{ fontWeight: 700, mb: 2 }}>
        质疑回溯
      </Typography>

      {!chartId && (
        <Paper sx={{ p: 2, mb: 2, bgcolor: '#fffbeb' }}>
          请先在"命盘总览"页生成命盘
        </Paper>
      )}

      <Grid container spacing={2}>
        {/* 质疑表单 */}
        <Grid item xs={12} md={5}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 2 }}>
              质疑节点
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 1.5 }}>
              输入证明树节点ID进行质疑。节点ID格式：宫位_四化_深度
              <br />例如：命宫_禄_0
            </Typography>
            <TextField
              fullWidth
              size="small"
              label="节点ID"
              value={nodeId}
              onChange={e => setNodeId(e.target.value)}
              placeholder="例：命宫_禄_0"
              sx={{ mb: 2 }}
            />
            <Button
              variant="contained"
              fullWidth
              onClick={handleChallenge}
              disabled={loading || !chartId || !nodeId}
              sx={{ bgcolor: '#4f46e5' }}
            >
              {loading ? <CircularProgress size={20} color="inherit" /> : '质疑并回溯'}
            </Button>
            {error && (
              <Box sx={{ mt: 1, p: 1, bgcolor: '#fef2f2', color: '#991b1b', borderRadius: 1, fontSize: '13px' }}>
                {error}
              </Box>
            )}
          </Paper>
        </Grid>

        {/* 回溯结果 */}
        <Grid item xs={12} md={7}>
          <Paper sx={{ p: 2 }}>
            <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 2 }}>
              回溯路径
            </Typography>

            {result && !result.found && (
              <Box sx={{ p: 2, textAlign: 'center', color: '#94a3b8' }}>
                {result.message}
              </Box>
            )}

            {result && result.found && (
              <>
                {/* 目标节点状态 */}
                <Box sx={{ p: 1.5, mb: 2, borderRadius: 1, bgcolor: result.valid ? '#f0fdf4' : '#fef2f2', border: `1px solid ${result.valid ? '#bbf7d0' : '#fecaca'}` }}>
                  <Typography variant="body2" sx={{ fontWeight: 600 }}>
                    节点 {result.nodeId}：{result.valid ? '验证通过 ✓' : '验证未通过 ✗'}
                  </Typography>
                  {result.validationDetail && (
                    <Box sx={{ mt: 0.5, fontSize: '12px', color: '#64748b' }}>
                      <span>源宫含化: {result.validationDetail.sourceHasHua ? '✓' : '✗'}</span>
                      {' | '}
                      <span>目标≠源: {result.validationDetail.targetNeqSource ? '✓' : '✗'}</span>
                      {' | '}
                      <span>步长匹配: {result.validationDetail.stepMatches ? '✓' : '✗'}</span>
                    </Box>
                  )}
                </Box>

                {/* 回溯路径 */}
                <Typography variant="body2" sx={{ fontWeight: 600, mb: 1 }}>
                  回溯路径（长度: {result.pathLength}）
                </Typography>
                <List dense>
                  {result.path.map((node, idx) => (
                    <ListItem key={node.id} sx={{ py: 0.3 }}>
                      <ListItemIcon sx={{ minWidth: 28 }}>
                        {node.valid ? (
                          <CheckCircle sx={{ fontSize: 16, color: '#22c55e' }} />
                        ) : (
                          <Cancel sx={{ fontSize: 16, color: '#ef4444' }} />
                        )}
                      </ListItemIcon>
                      <ListItemText
                        primary={
                          <span style={{ fontSize: '12px' }}>
                            {node.source}
                            <ArrowForward sx={{ fontSize: 12, mx: 0.3, verticalAlign: 'middle' }} />
                            <span style={{ color: HUA_COLOR[node.hua] || '#333', fontWeight: 600 }}>
                              化{node.hua}
                            </span>
                            <ArrowForward sx={{ fontSize: 12, mx: 0.3, verticalAlign: 'middle' }} />
                            {node.target}
                            <span style={{ color: '#94a3b8', marginLeft: 4 }}>
                              (step:{node.stepOffset > 0 ? '+' : ''}{node.stepOffset})
                            </span>
                          </span>
                        }
                      />
                    </ListItem>
                  ))}
                </List>
              </>
            )}

            {!result && (
              <Box sx={{ p: 2, textAlign: 'center', color: '#94a3b8' }}>
                请输入节点ID进行质疑
              </Box>
            )}
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default ChallengeProof;
