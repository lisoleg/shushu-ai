/** 飞宫证明树组件 - ProofTree

递归渲染树节点，支持折叠/展开。
每个节点显示"源宫→四化→目标宫"+ ValidFly验证状态。
*/

import React, { useState } from 'react';
import { Box, Typography, IconButton, Collapse } from '@mui/material';
import { ExpandMore, ExpandLess, CheckCircle, Cancel } from '@mui/icons-material';
import { ProofTreeNode, Hua } from '../types/index';

interface ProofTreeProps {
  trees: ProofTreeNode[];
  onNodeClick?: (node: ProofTreeNode) => void;
}

const HUA_COLOR: Record<string, string> = {
  '禄': '#166534',
  '权': '#92400e',
  '科': '#1e40af',
  '忌': '#991b1b',
};

const HUA_BG: Record<string, string> = {
  '禄': '#dcfce7',
  '权': '#fef3c7',
  '科': '#dbeafe',
  '忌': '#fee2e2',
};

const ProofTreeNodeComponent: React.FC<{
  node: ProofTreeNode;
  depth: number;
  onNodeClick?: (node: ProofTreeNode) => void;
}> = ({ node, depth, onNodeClick }) => {
  const [expanded, setExpanded] = useState(depth < 2);

  return (
    <Box
      sx={{
        ml: depth > 0 ? 2 : 0,
        mt: 0.5,
        borderLeft: `2px solid ${node.valid ? '#22c55e' : '#ef4444'}`,
        pl: 1.5,
      }}
    >
      {/* 节点头部 */}
      <Box
        sx={{
          display: 'flex',
          alignItems: 'center',
          gap: 0.5,
          cursor: 'pointer',
          py: 0.3,
          '&:hover': { bgcolor: '#f1f5f9', borderRadius: 0.5 },
        }}
        onClick={() => onNodeClick?.(node)}
      >
        {/* 展开/折叠按钮 */}
        {node.children.length > 0 && (
          <IconButton size="small" onClick={(e) => { e.stopPropagation(); setExpanded(!expanded); }}>
            {expanded ? <ExpandLess fontSize="small" /> : <ExpandMore fontSize="small" />}
          </IconButton>
        )}

        {/* 源宫 → 四化 → 目标宫 */}
        <Typography variant="body2" sx={{ fontSize: '12px' }}>
          {node.source}
        </Typography>
        <Box
          sx={{
            px: 0.5,
            py: 0.1,
            borderRadius: 0.3,
            fontSize: '10px',
            fontWeight: 700,
            color: HUA_COLOR[node.hua] || '#333',
            bgcolor: HUA_BG[node.hua] || '#f1f5f9',
          }}
        >
          化{node.hua}
        </Box>
        <Typography variant="body2" sx={{ fontSize: '12px' }}>
          → {node.target}
        </Typography>

        {/* 验证状态图标 */}
        {node.valid ? (
          <CheckCircle sx={{ fontSize: 14, color: '#22c55e' }} />
        ) : (
          <Cancel sx={{ fontSize: 14, color: '#ef4444' }} />
        )}

        {/* 步长信息 */}
        <Typography variant="caption" sx={{ color: '#94a3b8', fontSize: '9px' }}>
          (step:{node.stepOffset > 0 ? '+' : ''}{node.stepOffset})
        </Typography>
      </Box>

      {/* 子节点 */}
      {node.children.length > 0 && (
        <Collapse in={expanded}>
          {node.children.map((child) => (
            <ProofTreeNodeComponent
              key={child.id}
              node={child}
              depth={depth + 1}
              onNodeClick={onNodeClick}
            />
          ))}
        </Collapse>
      )}
    </Box>
  );
};

const ProofTree: React.FC<ProofTreeProps> = ({ trees, onNodeClick }) => {
  if (trees.length === 0) {
    return (
      <Box sx={{ p: 2, textAlign: 'center', color: '#94a3b8' }}>
        暂无证明树数据，请先生成命盘
      </Box>
    );
  }

  return (
    <Box sx={{ maxHeight: 600, overflow: 'auto' }}>
      {trees.map((tree) => (
        <ProofTreeNodeComponent
          key={tree.id}
          node={tree}
          depth={0}
          onNodeClick={onNodeClick}
        />
      ))}
    </Box>
  );
};

export default ProofTree;
