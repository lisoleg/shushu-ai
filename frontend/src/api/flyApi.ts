/** 飞宫API */

import apiClient from './client';
import { ApiResponse, FlyResponse, ValidFlyResult } from '../types/api';

export interface FlyParams {
  chart_id: string;
  palace: string;
  hua: string;
  school: string;
}

export interface ValidFlyParams {
  chart_id: string;
  source: string;
  hua: string;
  target: string;
  school: string;
}

/** 执行飞宫 */
export async function executeFly(params: FlyParams): Promise<FlyResponse> {
  const res = await apiClient.post<ApiResponse<FlyResponse>>('/fly/execute', params);
  return res.data.data;
}

/** 验证飞宫 */
export async function validateFly(params: ValidFlyParams): Promise<ValidFlyResult> {
  const res = await apiClient.post<ApiResponse<ValidFlyResult>>('/fly/validate', params);
  return res.data.data;
}
