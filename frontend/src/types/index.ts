/** 前端核心类型定义 */

export enum Palace {
  MING = '命宫',
  XIONGDI = '兄弟宫',
  FUCI = '夫妻宫',
  ZINV = '子女宫',
  CAIBO = '财帛宫',
  JIE = '疾厄宫',
  QIANYI = '迁移宫',
  JIAOYOU = '交友宫',
  GUANLU = '官禄宫',
  TIANZHAI = '田宅宫',
  FUDE = '福德宫',
  FUMU = '父母宫',
}

/** 宫位列表（按索引顺序） */
export const PALACE_LIST: Palace[] = [
  Palace.MING, Palace.XIONGDI, Palace.FUCI, Palace.ZINV,
  Palace.CAIBO, Palace.JIE, Palace.QIANYI, Palace.JIAOYOU,
  Palace.GUANLU, Palace.TIANZHAI, Palace.FUDE, Palace.FUMU,
];

/** 宫位索引映射 */
export const PALACE_INDEX: Record<Palace, number> = {
  [Palace.MING]: 0,
  [Palace.XIONGDI]: 1,
  [Palace.FUCI]: 2,
  [Palace.ZINV]: 3,
  [Palace.CAIBO]: 4,
  [Palace.JIE]: 5,
  [Palace.QIANYI]: 6,
  [Palace.JIAOYOU]: 7,
  [Palace.GUANLU]: 8,
  [Palace.TIANZHAI]: 9,
  [Palace.FUDE]: 10,
  [Palace.FUMU]: 11,
};

export enum Star {
  ZIWEI = '紫微',
  TIANJI = '天机',
  TAIYANG = '太阳',
  WUQU = '武曲',
  TIANTONG = '天同',
  LIANZHEN = '廉贞',
  TIANFU = '天府',
  TAIYIN = '太阴',
  TANLANG = '贪狼',
  JUMEN = '巨门',
  TIANXIANG = '天相',
  TIANLIANG = '天梁',
  QISHA = '七杀',
  POJUN = '破军',
  ZUOFU = '左辅',
  YOUBI = '右弼',
  WENCHANG = '文昌',
  WENQU = '文曲',
  LUCUN = '禄存',
  QINGYANG = '擎羊',
  TUOLUO = '陀罗',
}

export enum Hua {
  LU = '禄',
  QUAN = '权',
  KE = '科',
  JI = '忌',
}

export enum Tiangan {
  JIA = '甲',
  YI = '乙',
  BING = '丙',
  DING = '丁',
  WU = '戊',
  JI = '己',
  GENG = '庚',
  XIN = '辛',
  REN = '壬',
  GUI = '癸',
}

export enum SchoolContext {
  ZHONGZHOU = '中州派',
  FEIXING = '飞星派',
  HUIMIN = '惠民派',
}

/** 飞宫化记录 */
export interface FlyingHuaRecord {
  source: string;
  hua: Hua;
}

/** 宫位内容 */
export interface PalaceContent {
  mainStars: string[];
  selfHua: Hua[];
  flyingHua: FlyingHuaRecord[];
  tiangan: string | null;
}

/** 命盘 */
export interface Chart {
  palaces: Record<string, PalaceContent>;
  school: string;
  bornTiangan: string | null;
  mingDizhi: number;
}

/** 验证详情 */
export interface ValidationDetail {
  sourceHasHua: boolean;
  targetNeqSource: boolean;
  stepMatches: boolean;
}

/** 证明树节点 */
export interface ProofTreeNode {
  id: string;
  source: string;
  hua: Hua;
  target: string;
  valid: boolean;
  children: ProofTreeNode[];
  stepOffset: number;
  validationDetail: ValidationDetail;
}

/** ValidFly验证结果 */
export interface ValidFlyResult {
  valid: boolean;
  sourceHasHua: boolean;
  targetNeqSource: boolean;
  stepMatches: boolean;
}
