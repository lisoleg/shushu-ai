/** Zustand状态管理 - ChartStore */

import { create } from 'zustand';
import {
  Chart, ProofTreeNode, ValidFlyResult, Hua, SchoolContext,
  PalaceContent, Palace, PALACE_LIST,
} from '../types/index';
import { ChartResponse, ConservationResponse, FlyResponse } from '../types/api';
import { generateChart as apiGenerateChart } from '../api/chartApi';
import { executeFly as apiExecuteFly, validateFly as apiValidateFly } from '../api/flyApi';

interface ChartState {
  chart: Chart | null;
  chartId: string | null;
  proofTree: ProofTreeNode[];
  school: SchoolContext;
  conservation: ConservationResponse | null;
  selectedPalace: string | null;
  validFlyResult: ValidFlyResult | null;
  loading: boolean;
  error: string | null;

  // Actions
  setSchool: (school: SchoolContext) => void;
  generateChart: (params: { birthYear: number; birthMonth: number; birthDay: number; birthHour: number }) => Promise<void>;
  selectPalace: (palace: string | null) => void;
  executeFly: (palace: string, hua: Hua) => Promise<FlyResponse | undefined>;
  validateFly: (source: string, hua: Hua, target: string) => Promise<void>;
  setProofTree: (trees: ProofTreeNode[]) => void;
  setConservation: (data: ConservationResponse) => void;
  clearError: () => void;
}

function mapChartResponse(resp: ChartResponse): Chart {
  const palaces: Record<string, PalaceContent> = {};
  for (const [name, pc] of Object.entries(resp.palaces)) {
    palaces[name] = {
      mainStars: pc.mainStars,
      selfHua: pc.selfHua.map(h => h as Hua),
      flyingHua: pc.flyingHua.map(fh => ({ source: fh.source, hua: fh.hua as Hua })),
      tiangan: pc.tiangan,
    };
  }
  return {
    palaces,
    school: resp.school,
    bornTiangan: resp.bornTiangan,
    mingDizhi: resp.mingDizhi,
  };
}

export const useChartStore = create<ChartState>((set, get) => ({
  chart: null,
  chartId: null,
  proofTree: [],
  school: SchoolContext.ZHONGZHOU,
  conservation: null,
  selectedPalace: null,
  validFlyResult: null,
  loading: false,
  error: null,

  setSchool: (school) => {
    set({ school });
    // 切换流派后重新生成命盘
    const state = get();
    if (state.chart) {
      // 触发重新生成
    }
  },

  generateChart: async (params) => {
    set({ loading: true, error: null });
    try {
      const resp = await apiGenerateChart({
        birth_year: params.birthYear,
        birth_month: params.birthMonth,
        birth_day: params.birthDay,
        birth_hour: params.birthHour,
        school: get().school,
      });
      const chart = mapChartResponse(resp);
      set({
        chart,
        chartId: resp.chartId,
        proofTree: [],
        conservation: null,
        selectedPalace: null,
        validFlyResult: null,
        loading: false,
      });
    } catch (err: any) {
      set({ error: err.message || '生成命盘失败', loading: false });
    }
  },

  selectPalace: (palace) => {
    set({ selectedPalace: palace });
  },

  executeFly: async (palace, hua) => {
    const { chartId, school } = get();
    if (!chartId) return;
    set({ loading: true, error: null });
    try {
      const resp = await apiExecuteFly({
        chart_id: chartId,
        palace,
        hua,
        school,
      });
      set({ loading: false });
      return resp;
    } catch (err: any) {
      set({ error: err.message || '飞宫操作失败', loading: false });
    }
  },

  validateFly: async (source, hua, target) => {
    const { chartId, school } = get();
    if (!chartId) return;
    set({ loading: true, error: null });
    try {
      const result = await apiValidateFly({
        chart_id: chartId,
        source,
        hua,
        target,
        school,
      });
      set({ validFlyResult: result, loading: false });
    } catch (err: any) {
      set({ error: err.message || '验证失败', loading: false });
    }
  },

  setProofTree: (trees) => set({ proofTree: trees }),
  setConservation: (data) => set({ conservation: data }),
  clearError: () => set({ error: null }),
}));
