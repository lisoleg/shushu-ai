/** API响应类型定义 */

import { Chart, ProofTreeNode } from './index';
export type { ValidFlyResult } from './index';

/** 统一API响应格式 */
export interface ApiResponse<T = unknown> {
  code: number;
  data: T;
  message: string;
}

/** 宫位内容响应 */
export interface PalaceContentResponse {
  mainStars: string[];
  selfHua: string[];
  flyingHua: { source: string; hua: string }[];
  tiangan: string | null;
}

/** 命盘响应 */
export interface ChartResponse {
  chartId: string;
  palaces: Record<string, PalaceContentResponse>;
  school: string;
  bornTiangan: string | null;
  mingDizhi: number;
}

/** 飞宫响应 */
export interface FlyResponse {
  source: string;
  hua: string;
  target: string;
  stepOffset: number;
}

/** 证明树响应 */
export interface ProofResponse {
  trees: ProofTreeNode[];
}

/** 质疑响应 */
export interface ChallengeResponse {
  found: boolean;
  nodeId: string;
  node: ProofTreeNode | null;
  path: ProofTreeNode[];
  pathLength: number;
  valid: boolean | null;
  validationDetail: { sourceHasHua: boolean; targetNeqSource: boolean; stepMatches: boolean } | null;
  message: string;
}

/** 守恒检查响应 */
export interface ConservationResponse {
  conserved: boolean;
  bornHuaCount: number;
  flyingHuaCount: number;
  totalHuaCount: number;
  bornConserved: boolean;
  totalConserved: boolean;
  huaByType: Record<string, number>;
  palaceDetails: { palace: string; selfHuaCount: number; flyingHuaCount: number; totalCount: number }[];
}

/** 流派对比响应 */
export interface SchoolCompareResponse {
  charts: Record<string, ChartResponse>;
  contradictions: {
    hasContradiction: boolean;
    contradictionCount: number;
    contradictions: { palace: string; type: string; school1: string; school1Value: string[]; school2: string; school2Value: string[] }[];
    comparedSchools: string[];
  };
  stepRuleComparison: {
    schools: Record<string, Record<string, number>>;
    differences: { hua: string; details: Record<string, number> }[];
  };
}

/** 流派列表响应 */
export interface SchoolListResponse {
  schools: string[];
  stepRules: Record<string, Record<string, number>>;
}
