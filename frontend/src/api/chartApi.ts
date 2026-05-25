/** 命盘API */

import apiClient from './client';
import { ApiResponse, ChartResponse } from '../types/api';

export interface GenerateChartParams {
  birth_year: number;
  birth_month: number;
  birth_day: number;
  birth_hour: number;
  school: string;
}

/** 生成命盘 */
export async function generateChart(params: GenerateChartParams): Promise<ChartResponse> {
  const res = await apiClient.post<ApiResponse<ChartResponse>>('/chart/generate', params);
  return res.data.data;
}

/** 获取命盘 */
export async function getChart(chartId: string): Promise<ChartResponse> {
  const res = await apiClient.get<ApiResponse<ChartResponse>>(`/chart/${chartId}`);
  return res.data.data;
}
