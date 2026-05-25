/** 十二宫格盘面组件 - PalaceGrid

传统紫微斗数4x4网格布局，每个宫格显示宫名+主星+四化标记。
*/

import React, { useState } from 'react';
import { Box, Tooltip } from '@mui/material';
import { PalaceContent, Hua } from '../types/index';

interface PalaceGridProps {
  palaces: Record<string, PalaceContent>;
  selectedPalace: string | null;
  onPalaceClick: (palaceName: string) => void;
}

/** 地支到网格位置的映射 (row, col) */
const DIZHI_GRID: Record<number, [number, number]> = {
  5: [0, 0],   // 巳
  6: [0, 1],   // 午
  7: [0, 2],   // 未
  8: [0, 3],   // 申
  4: [1, 0],   // 辰
  9: [1, 3],   // 酉
  3: [2, 0],   // 卯
  10: [2, 3],  // 戌
  2: [3, 0],   // 寅
  1: [3, 1],   // 丑
  0: [3, 2],   // 子
  11: [3, 3],  // 亥
};

/** 地支名称 */
const DIZHI_NAMES = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥'];

/** 宫位列表（按传统顺序） */
const PALACE_ORDER = [
  '命宫', '兄弟宫', '夫妻宫', '子女宫',
  '财帛宫', '疾厄宫', '迁移宫', '交友宫',
  '官禄宫', '田宅宫', '福德宫', '父母宫',
];

/** 宫位名到地支的映射（默认命宫在寅） */
function getPalaceDizhi(mingDizhi: number): Record<string, number> {
  const result: Record<string, number> = {};
  PALACE_ORDER.forEach((name, idx) => {
    result[name] = (mingDizhi - idx + 120) % 12;
  });
  return result;
}

const HUA_CLASS: Record<string, string> = {
  '禄': 'hua-lu',
  '权': 'hua-quan',
  '科': 'hua-ke',
  '忌': 'hua-ji',
};

const PalaceGrid: React.FC<PalaceGridProps> = ({ palaces, selectedPalace, onPalaceClick }) => {
  const [hoverPalace, setHoverPalace] = useState<string | null>(null);
  const mingDizhi = 2; // 默认命宫在寅

  const palaceDizhi = getPalaceDizhi(mingDizhi);

  // 构建地支到宫位的反向映射
  const dizhiToPalace: Record<number, string> = {};
  for (const [palaceName, dizhi] of Object.entries(palaceDizhi)) {
    dizhiToPalace[dizhi] = palaceName;
  }

  // 渲染单个宫格
  const renderCell = (row: number, col: number) => {
    // 中间区域（4个格子）
    if (row >= 1 && row <= 2 && col >= 1 && col <= 2) {
      return (
        <Box
          key={`${row}-${col}`}
          sx={{
            gridRow: row + 1,
            gridColumn: col + 1,
            bgcolor: '#f8fafc',
            border: '1px solid #e2e8f0',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: '14px',
            color: '#64748b',
            fontWeight: 600,
          }}
        >
          {row === 1 && col === 1 ? '紫微斗数' : ''}
        </Box>
      );
    }

    // 找到该网格位置对应的地支
    let dizhiIdx: number | null = null;
    for (const [dz, pos] of Object.entries(DIZHI_GRID)) {
      if (pos[0] === row && pos[1] === col) {
        dizhiIdx = Number(dz);
        break;
      }
    }

    if (dizhiIdx === null) {
      return <Box key={`${row}-${col}`} sx={{ gridRow: row + 1, gridColumn: col + 1 }} />;
    }

    const palaceName = dizhiToPalace[dizhiIdx];
    const pc = palaceName ? palaces[palaceName] : null;
    const isSelected = palaceName === selectedPalace;
    const isHovered = palaceName === hoverPalace;

    return (
      <Tooltip
        key={`${row}-${col}`}
        title={pc ? `${palaceName} - 天干:${pc.tiangan || '?'}` : DIZHI_NAMES[dizhiIdx]}
        arrow
      >
        <Box
          onClick={() => palaceName && onPalaceClick(palaceName)}
          onMouseEnter={() => palaceName && setHoverPalace(palaceName)}
          onMouseLeave={() => setHoverPalace(null)}
          sx={{
            gridRow: row + 1,
            gridColumn: col + 1,
            border: '1px solid #e2e8f0',
            p: 0.5,
            minHeight: 80,
            cursor: palaceName ? 'pointer' : 'default',
            bgcolor: isSelected ? '#eff6ff' : isHovered ? '#f1f5f9' : '#ffffff',
            borderColor: isSelected ? '#3b82f6' : '#e2e8f0',
            transition: 'all 0.2s ease',
            '&:hover': {
              borderColor: '#6366f1',
              boxShadow: isSelected ? '0 0 0 1px #3b82f6' : '0 0 0 1px #6366f1',
            },
            overflow: 'hidden',
          }}
        >
          {/* 宫名 */}
          <Box sx={{ fontSize: '10px', color: '#64748b', fontWeight: 600, mb: 0.3 }}>
            {palaceName || DIZHI_NAMES[dizhiIdx]}
          </Box>

          {/* 地支标识 */}
          <Box sx={{ fontSize: '9px', color: '#94a3b8', mb: 0.3 }}>
            {DIZHI_NAMES[dizhiIdx]}{pc?.tiangan ? ` ${pc.tiangan}` : ''}
          </Box>

          {/* 主星 */}
          {pc && pc.mainStars.length > 0 && (
            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.3 }}>
              {pc.mainStars.map((star, i) => (
                <Box
                  key={i}
                  sx={{
                    fontSize: '10px',
                    px: 0.3,
                    bgcolor: '#f1f5f9',
                    borderRadius: 0.3,
                    fontWeight: 500,
                  }}
                >
                  {star}
                </Box>
              ))}
            </Box>
          )}

          {/* 四化标记 */}
          {pc && (pc.selfHua.length > 0 || pc.flyingHua.length > 0) && (
            <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.3, mt: 0.3 }}>
              {pc.selfHua.map((h, i) => (
                <Box
                  key={`s${i}`}
                  className={HUA_CLASS[h] || ''}
                  sx={{ fontSize: '9px', fontWeight: 700, px: 0.3, borderRadius: 0.3 }}
                >
                  化{h}
                </Box>
              ))}
              {pc.flyingHua.map((fh, i) => (
                <Box
                  key={`f${i}`}
                  className={HUA_CLASS[fh.hua] || ''}
                  sx={{ fontSize: '9px', fontWeight: 600, px: 0.3, borderRadius: 0.3, opacity: 0.8 }}
                >
                  飞{fh.hua}
                </Box>
              ))}
            </Box>
          )}
        </Box>
      </Tooltip>
    );
  };

  return (
    <Box
      sx={{
        display: 'grid',
        gridTemplateColumns: 'repeat(4, 1fr)',
        gridTemplateRows: 'repeat(4, 1fr)',
        gap: 0,
        width: '100%',
        maxWidth: 560,
        aspectRatio: '1 / 1',
        border: '2px solid #334155',
        borderRadius: 1,
        overflow: 'hidden',
      }}
    >
      {Array.from({ length: 4 }, (_, row) =>
        Array.from({ length: 4 }, (_, col) => renderCell(row, col))
      )}
    </Box>
  );
};

export default PalaceGrid;
