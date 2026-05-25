/** 流派API */

import apiClient from './client';
import { ApiResponse, SchoolListResponse, SchoolCompareResponse } from '../types/api';

export interface SchoolCompareParams {
  birth_year: number;
  birth_month: number;
  birth_day: number;
  birth_hour: number;
  schools: string[];
}

/** 获取流派列表 */
export async function listSchools(): Promise<SchoolListResponse> {
  const res = await apiClient.get<ApiResponse<SchoolListResponse>>('/school/list');
  return res.data.data;
}

/** 流派对比 */
export async function compareSchools(params: SchoolCompareParams): Promise<SchoolCompareResponse> {
  const res = await apiClient.post<ApiResponse<SchoolCompareResponse>>('/school/compare', params);
  return res.data.data;
}
