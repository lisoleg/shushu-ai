/** useChart Hook */

import { useCallback } from 'react';
import { useChartStore } from '../stores/chartStore';
import { SchoolContext, Hua } from '../types/index';

export function useChart() {
  const store = useChartStore();

  const generateChart = useCallback(
    async (birthYear: number, birthMonth: number, birthDay: number, birthHour: number) => {
      await store.generateChart({ birthYear, birthMonth, birthDay, birthHour });
    },
    [store.generateChart]
  );

  const executeFly = useCallback(
    async (palace: string, hua: Hua) => {
      return await store.executeFly(palace, hua);
    },
    [store.executeFly]
  );

  const validateFly = useCallback(
    async (source: string, hua: Hua, target: string) => {
      await store.validateFly(source, hua, target);
    },
    [store.validateFly]
  );

  return {
    chart: store.chart,
    chartId: store.chartId,
    proofTree: store.proofTree,
    school: store.school,
    conservation: store.conservation,
    selectedPalace: store.selectedPalace,
    validFlyResult: store.validFlyResult,
    loading: store.loading,
    error: store.error,
    setSchool: store.setSchool,
    generateChart,
    selectPalace: store.selectPalace,
    executeFly,
    validateFly,
    setProofTree: store.setProofTree,
    setConservation: store.setConservation,
    clearError: store.clearError,
  };
}
