# 术数AI飞宫形式化系统 — 系统设计文档

> 项目：shushu_ai_flying_palace  
> 架构师：高见远（Gao）  
> 版本：v1.0  

---

## Part A：系统设计

### 1. 实现方案与框架选型

#### 1.1 核心技术挑战

| 挑战 | 说明 | 应对策略 |
|------|------|----------|
| 飞宫算子的形式化验证 | ValidFly 三条件须严格判定，步长随流派变化 | 用 Python dataclass + `@property` 做运行时类型检查，`Step` 函数参数化 |
| 紫微斗数安星算法 | 十四正曜安星规则复杂，涉及纳音、五行局等 | 按传统规则逐一实现，用查表法（Lookup Table）处理映射关系 |
| 非结合叠加算子 ⊕ | 列表追加语义，需保留来源顺序 | 用 `flyingHua` 列表追加实现，前端按序渲染 |
| 证明树动态构建与可视化 | 树节点随飞宫操作递归生成，前端需交互式展示 | 后端生成证明树 JSON，前端用递归 React 组件 + D3-like 布局渲染 |
| 流派参数化 | 五大流派对 Step 步长、安星细节有差异 | `SchoolContext` 枚举 + 流派配置字典，Step 函数接收流派参数 |

#### 1.2 框架选型

| 层次 | 技术 | 理由 |
|------|------|------|
| 前端框架 | Vite + React 18 + TypeScript | PRD 指定，Vite 构建快，React 生态丰富 |
| UI 组件库 | MUI v5 + Tailwind CSS | PRD 指定，MUI 提供成熟组件，Tailwind 补充布局 |
| 状态管理 | Zustand | 轻量，适合中等复杂度应用，避免 Redux 样板代码 |
| HTTP 客户端 | Axios | 请求/响应拦截器便于统一处理 |
| 后端框架 | FastAPI | PRD 指定，自动生成 OpenAPI 文档，async 支持好 |
| 数据验证 | Pydantic v2 | FastAPI 原生集成，模型验证强 |
| 测试 | pytest + React Testing Library | Python 端 pytest，前端 RTL |

#### 1.3 架构模式

- **后端**：分层架构（Router → Service → Model），Service 层承载核心业务逻辑
- **前端**：组件化 + 状态提升，Zustand 管理全局状态（当前盘局、流派选择等）
- **前后端通信**：RESTful API，JSON 格式，统一响应结构 `{code, data, message}`

#### 1.4 系统架构总览

```
┌─────────────────────────────────────────────┐
│                   Frontend                   │
│  React + MUI + Tailwind + Zustand           │
│  ┌──────────┐ ┌──────────┐ ┌──────────────┐ │
│  │ChartView │ │FlyProof  │ │ChallengeProof│ │
│  └────┬─────┘ └────┬─────┘ └──────┬───────┘ │
│       │            │              │          │
│  ┌────┴────────────┴──────────────┴───────┐ │
│  │            API Client (Axios)          │ │
│  └────────────────┬──────────────────────┘ │
└───────────────────┼─────────────────────────┘
                    │ HTTP REST
┌───────────────────┼─────────────────────────┐
│              Backend (FastAPI)               │
│  ┌────────────────┴──────────────────────┐  │
│  │            Router Layer                │  │
│  │  /api/chart  /api/fly  /api/proof      │  │
│  └────────────────┬──────────────────────┘  │
│  ┌────────────────┴──────────────────────┐  │
│  │            Service Layer               │  │
│  │  StarPlacement  FlyOperator  ValidFly │  │
│  │  ProofTree  Conservation  Challenge    │  │
│  └────────────────┬──────────────────────┘  │
│  ┌────────────────┴──────────────────────┐  │
│  │            Model Layer                 │  │
│  │  Palace  Star  Hua  Chart  ProofTree  │  │
│  └───────────────────────────────────────┘  │
└─────────────────────────────────────────────┘
```

---

### 2. 文件列表

#### 后端文件

| 相对路径 | 说明 |
|----------|------|
| `backend/pyproject.toml` | Python 项目配置 |
| `backend/requirements.txt` | Python 依赖 |
| `backend/app/__init__.py` | 包初始化 |
| `backend/app/main.py` | FastAPI 应用入口 |
| `backend/app/config.py` | 应用配置（CORS、端口等） |
| `backend/app/models/__init__.py` | 模型包初始化 |
| `backend/app/models/enums.py` | 枚举定义（Palace, Star, Hua, Tiangan, SchoolContext） |
| `backend/app/models/palace_content.py` | PalaceContent 数据类 |
| `backend/app/models/chart.py` | Chart 盘局模型 |
| `backend/app/models/proof_tree.py` | ProofTreeNode 证明树节点 |
| `backend/app/services/__init__.py` | 服务包初始化 |
| `backend/app/services/born_hua.py` | 生年四化表数据与查询 |
| `backend/app/services/star_placement.py` | 紫微斗数安星算法 |
| `backend/app/services/fly_operator.py` | 飞宫算子 Fly + Step |
| `backend/app/services/valid_fly.py` | ValidFly 合法性验证 |
| `backend/app/services/superposition.py` | 非结合叠加算子 ⊕ |
| `backend/app/services/proof_tree.py` | 飞宫证明树构建 |
| `backend/app/services/challenge.py` | 质疑回溯服务 |
| `backend/app/services/school_context.py` | 流派上下文管理 + 步长配置 |
| `backend/app/services/conservation.py` | 四化守恒验证 |
| `backend/app/services/contradiction.py` | 矛盾检测与显式化 |
| `backend/app/routers/__init__.py` | 路由包初始化 |
| `backend/app/routers/chart.py` | 排盘相关 API |
| `backend/app/routers/fly.py` | 飞宫相关 API |
| `backend/app/routers/proof.py` | 证明与质疑 API |
| `backend/app/routers/school.py` | 流派相关 API |
| `backend/app/schemas/__init__.py` | Schema 包初始化 |
| `backend/app/schemas/requests.py` | 请求/响应 Pydantic 模型 |
| `backend/tests/__init__.py` | 测试包初始化 |
| `backend/tests/test_fly_operator.py` | 飞宫算子测试 |
| `backend/tests/test_valid_fly.py` | ValidFly 验证测试 |
| `backend/tests/test_superposition.py` | 叠加算子测试 |
| `backend/tests/test_conservation.py` | 守恒验证测试 |
| `backend/tests/test_born_hua.py` | 生年四化测试 |

#### 前端文件

| 相对路径 | 说明 |
|----------|------|
| `frontend/package.json` | npm 依赖配置 |
| `frontend/vite.config.ts` | Vite 构建配置 |
| `frontend/tsconfig.json` | TypeScript 配置 |
| `frontend/tailwind.config.js` | Tailwind CSS 配置 |
| `frontend/postcss.config.js` | PostCSS 配置 |
| `frontend/index.html` | HTML 入口 |
| `frontend/src/vite-env.d.ts` | Vite 类型声明 |
| `frontend/src/main.tsx` | React 入口 |
| `frontend/src/App.tsx` | 根组件 + 路由 |
| `frontend/src/styles/globals.css` | 全局样式 + Tailwind 指令 |
| `frontend/src/types/index.ts` | 前端核心类型定义 |
| `frontend/src/types/api.ts` | API 响应类型 |
| `frontend/src/api/client.ts` | Axios 实例配置 |
| `frontend/src/api/chartApi.ts` | 排盘 API 调用 |
| `frontend/src/api/flyApi.ts` | 鞠宫 API 调用 |
| `frontend/src/api/schoolApi.ts` | 流派 API 调用 |
| `frontend/src/stores/chartStore.ts` | Zustand 全局状态 |
| `frontend/src/hooks/useChart.ts` | 排盘数据 hook |
| `frontend/src/components/PalaceGrid.tsx` | 十二宫格盘面组件 |
| `frontend/src/components/ProofTree.tsx` | 飞宫证明树组件 |
| `frontend/src/components/ValidFlyChecker.tsx` | 合法性验证组件 |
| `frontend/src/components/SchoolSelector.tsx` | 流派选择器组件 |
| `frontend/src/components/ContradictionPanel.tsx` | 矛盾面板组件 |
| `frontend/src/components/ConservationIndicator.tsx` | 守恒指示灯组件 |
| `frontend/src/pages/ChartView.tsx` | 命盘总览页 |
| `frontend/src/pages/FlyProof.tsx` | 鞠宫验证页 |
| `frontend/src/pages/ChallengeProof.tsx` | 质疑回溯页 |
| `frontend/src/pages/SchoolCompare.tsx` | 流派对比页 |

---

### 3. 数据结构与接口（类图）

```mermaid
classDiagram
    direction TB

    class Palace {
        <<enum>>
        命宫 = 0
        兄弟 = 1
        夫妻 = 2
        子女 = 3
        财帛 = 4
        疾厄 = 5
        迁移 = 6
        仆役 = 7
        官禄 = 8
        田宅 = 9
        福德 = 10
        父母 = 11
    }

    class Star {
        <<enum>>
        紫微 天府 太阳 太阴 武曲 天机
        天同 天梁 七杀 破军 廉贞 贪狼
        左辅 右弼 文昌 文曲 禄存 擎羊
        陀罗 火星 铃星 地空 地劫 天魁 天钺
    }

    class Hua {
        <<enum>>
        禄 = 0
        权 = 1
        科 = 2
        忌 = 3
    }

    class Tiangan {
        <<enum>>
        甲 乙 丙 丁 戊 己 庚 辛 壬 癸
    }

    class SchoolContext {
        <<enum>>
        三合派 = 0
        飞星派 = 1
        钦天监 = 2
        中州派 = 3
        河洛派 = 4
    }

    class PalaceContent {
        +List~Star~ mainStars
        +Optional~Hua~ selfHua
        +List~Tuple~Hua, Palace~~ flyingHua
        +tiangan: Tiangan
    }

    class Chart {
        +Dict~Palace, PalaceContent~ palaces
        +school: SchoolContext
        +bornTiangan: Tiangan
        +get_palace(palace: Palace) PalaceContent
        +set_palace(palace: Palace, content: PalaceContent) void
    }

    class ProofTreeNode {
        +id: str
        +source: Palace
        +hua: Hua
        +target: Palace
        +valid: bool
        +children: List~ProofTreeNode~
        +step_offset: int
        +validation_detail: ValidFlyResult
    }

    class ValidFlyResult {
        +source_has_hua: bool
        +target_neq_source: bool
        +step_matches: bool
        +is_valid: bool
        +detail: str
    }

    class BornHuaService {
        -born_hua_table: Dict~Tiangan, Dict~Hua, Star~~
        +get_born_hua(tiangan: Tiangan) Dict~Hua, Star~
        +find_hua_star(tiangan: Tiangan, hua: Hua) Star
    }

    class StarPlacementService {
        +place_stars(birth_info: BirthInfo) Dict~Palace, PalaceContent~
        -_calc_ziwei_position(lunar_month: int, hour: int) int
        -_place_main_stars(ziwei_pos: int) Dict~int, List~Star~~
        -_assign_tiangan(year_tiangan: Tiangan) Dict~int, Tiangan~
    }

    class FlyOperator {
        +fly(src: Palace, hua: Hua, school: SchoolContext) Palace
        +step(hua: Hua, school: SchoolContext) int
        -_step_rules: Dict~SchoolContext, Dict~Hua, int~~
    }

    class ValidFlyChecker {
        +check(chart: Chart, src: Palace, hua: Hua, tgt: Palace, school: SchoolContext) ValidFlyResult
        -_source_has_hua(chart: Chart, src: Palace, hua: Hua) bool
        -_target_neq_source(src: Palace, tgt: Palace) bool
        -_step_matches(hua: Hua, src: Palace, tgt: Palace, school: SchoolContext) bool
    }

    class SuperpositionOperator {
        +superpose(pc1: PalaceContent, pc2: PalaceContent) PalaceContent
    }

    class ProofTreeBuilder {
        +build(chart: Chart, school: SchoolContext) ProofTreeNode
        +build_from_palace(chart: Chart, palace: Palace, school: SchoolContext) ProofTreeNode
        -_recursive_build(chart: Chart, src: Palace, hua: Hua, school: SchoolContext, visited: Set) ProofTreeNode
    }

    class ChallengeService {
        +challenge(chart: Chart, node_id: str, proof_tree: ProofTreeNode) ChallengeResult
        +backtrack(node: ProofTreeNode) List~ProofTreeNode~
    }

    class SchoolContextManager {
        -_configs: Dict~SchoolContext, SchoolConfig~
        +get_step_rules(school: SchoolContext) Dict~Hua, int~
        +get_school_names() List~str~
        +compare(schools: List~SchoolContext~, chart: Chart) Dict~
    }

    class ConservationChecker {
        +check(chart: Chart, school: SchoolContext) ConservationResult
        -_count_hua(chart: Chart) Dict~Hua, int~
    }

    class ContradictionDetector {
        +detect(chart: Chart, school: SchoolContext) List~Contradiction~
        +check_local_consistency(chart: Chart, palace: Palace) bool
    }

    Palace --> PalaceContent : contains
    Chart --> Palace : maps to
    Chart --> PalaceContent : contains
    Chart --> SchoolContext : uses
    ProofTreeNode --> Palace : source/target
    ProofTreeNode --> Hua : carries
    ProofTreeNode --> ValidFlyResult : validated by
    ProofTreeNode --> ProofTreeNode : children
    BornHuaService --> Tiangan : lookup
    BornHuaService --> Hua : returns
    BornHuaService --> Star : maps to
    StarPlacementService --> Palace : places into
    StarPlacementService --> Star : assigns
    StarPlacementService --> Tiangan : assigns
    FlyOperator --> Palace : computes target
    FlyOperator --> Hua : depends on
    FlyOperator --> SchoolContext : parameterized
    ValidFlyChecker --> Chart : reads
    ValidFlyChecker --> FlyOperator : uses Step
    ProofTreeBuilder --> Chart : reads
    ProofTreeBuilder --> FlyOperator : uses
    ProofTreeBuilder --> ValidFlyChecker : validates
    ChallengeService --> ProofTreeNode : traverses
    SchoolContextManager --> SchoolContext : manages
    SchoolContextManager --> FlyOperator : provides config
    ConservationChecker --> Chart : verifies
    ContradictionDetector --> Chart : inspects
```

---

### 4. 程序调用流程（时序图）

#### 4.1 排盘与飞宫证明树生成

```mermaid
sequenceDiagram
    actor User
    participant Frontend as React前端
    participant API as FastAPI Router
    participant StarSvc as StarPlacementService
    participant BornSvc as BornHuaService
    participant FlyOp as FlyOperator
    participant ValidSvc as ValidFlyChecker
    participant TreeSvc as ProofTreeBuilder
    participant ConsSvc as ConservationChecker

    User->>Frontend: 输入生辰信息 + 选择流派
    Frontend->>API: POST /api/chart/generate<br/>{birth_datetime, school}
    
    API->>StarSvc: place_stars(birth_info)
    StarSvc->>StarSvc: 计算命宫位置
    StarSvc->>StarSvc: 安十四正曜
    StarSvc->>StarSvc: 安辅曜
    StarSvc->>StarSvc: 分配宫干
    StarSvc-->>API: palaces: Dict[Palace, PalaceContent]
    
    API->>BornSvc: get_born_hua(tiangan)
    BornSvc-->>API: born_hua: Dict[Hua, Star]
    
    API->>API: 将生年四化填入Chart各宫flyingHua
    
    API->>TreeSvc: build(chart, school)
    loop 对每个含hua的宫位
        TreeSvc->>FlyOp: fly(src, hua, school)
        FlyOp->>FlyOp: step(hua, school) → offset
        FlyOp-->>TreeSvc: target: Palace
        TreeSvc->>ValidSvc: check(chart, src, hua, tgt, school)
        ValidSvc->>ValidSvc: 源宫含hua? tgt≠src? Step匹配?
        ValidSvc-->>TreeSvc: ValidFlyResult
        TreeSvc->>TreeSvc: 创建ProofTreeNode
        opt 递归：tgt宫含hua
            TreeSvc->>TreeSvc: _recursive_build(chart, tgt, ...)
        end
    end
    TreeSvc-->>API: proof_tree: ProofTreeNode
    
    API->>ConsSvc: check(chart, school)
    ConsSvc->>ConsSvc: 统计四化数量是否=4
    ConsSvc-->>API: conservation_result
    
    API-->>Frontend: {chart, proof_tree, conservation}
    Frontend->>Frontend: 渲染PalaceGrid + ProofTree
    Frontend-->>User: 显示命盘与证明树
```

#### 4.2 质疑回溯验证

```mermaid
sequenceDiagram
    actor User
    participant Frontend as React前端
    participant API as FastAPI Router
    participant ChalSvc as ChallengeService
    participant ValidSvc as ValidFlyChecker
    participant FlyOp as FlyOperator

    User->>Frontend: 点击证明树节点 → 质疑
    Frontend->>API: POST /api/proof/challenge<br/>{chart, node_id, school}
    
    API->>ChalSvc: challenge(chart, node_id, proof_tree)
    ChalSvc->>ChalSvc: 在proof_tree中定位node_id
    ChalSvc->>ChalSvc: backtrace(node) → 收集路径
    
    loop 对路径上每个节点
        ChalSvc->>ValidSvc: check(chart, src, hua, tgt, school)
        ValidSvc->>ValidSvc: 条件1: 源宫含hua?
        ValidSvc->>ValidSvc: 条件2: tgt≠src?
        ValidSvc->>FlyOp: step(hua, school)
        FlyOp-->>ValidSvc: offset
        ValidSvc->>ValidSvc: 条件3: Step匹配?
        ValidSvc-->>ChalSvc: ValidFlyResult
    end
    
    ChalSvc-->>API: ChallengeResult<br/>{path, validations, all_valid}
    API-->>Frontend: 质疑回溯结果
    Frontend->>Frontend: 高亮回溯路径
    Frontend->>Frontend: 显示各条件验证结果
    Frontend-->>User: 显示回溯验证详情
```

#### 4.3 流派对比

```mermaid
sequenceDiagram
    actor User
    participant Frontend as React前端
    participant API as FastAPI Router
    participant SchoolMgr as SchoolContextManager
    participant TreeSvc as ProofTreeBuilder
    participant FlyOp as FlyOperator

    User->>Frontend: 选择两个流派对比
    Frontend->>API: POST /api/school/compare<br/>{birth_info, schools: [s1, s2]}
    
    API->>SchoolMgr: get_step_rules(s1)
    SchoolMgr-->>API: step_rules_s1
    API->>SchoolMgr: get_step_rules(s2)
    SchoolMgr-->>API: step_rules_s2
    
    par 对每个流派
        API->>FlyOp: fly(src, hua, s1)
        FlyOp-->>API: target_s1
    and
        API->>FlyOp: fly(src, hua, s2)
        FlyOp-->>API: target_s2
    end
    
    par 对每个流派生成证明树
        API->>TreeSvc: build(chart, s1)
        TreeSvc-->>API: proof_tree_s1
    and
        API->>TreeSvc: build(chart, s2)
        TreeSvc-->>API: proof_tree_s2
    end
    
    API-->>Frontend: {s1: {chart, tree}, s2: {chart, tree}}
    Frontend->>Frontend: 双栏渲染对比
    Frontend-->>User: 显示流派差异
```

---

### 5. 待明确事项

| 编号 | 事项 | 假设 |
|------|------|------|
| U1 | 紫微斗数安星算法的具体流派差异（如纳音取法） | 默认使用三合派安星规则，其他流派仅影响 Step 步长 |
| U2 | 五大流派的 Step 步长具体数值 | 先实现默认步长（禄顺1权顺3科顺6忌逆2），其余流派配置暂用默认值 |
| U3 | 非结合叠加算子 ⊕ 在 UI 中的呈现方式 | 在 PalaceGrid 中对叠加结果做高亮标注，点击查看叠加来源 |
| U4 | 安星算法需要的完整输入（农历/公历、闰月处理） | 暂假设前端传入农历日期，后端做公历→农历转换 |
| U5 | 证明树的最大递归深度 | 限制为 12 层（十二宫位最大循环），检测环路即停止 |
| U6 | 丁干四化中"巨门"不在 Star 枚举中 | 在 Star 枚举中追加"巨门" |
| U7 | 数据持久化需求 | 当前不持久化，纯内存计算，后续可扩展 |

---

## Part B：任务分解

### 6. 依赖包列表

#### Python 后端

```
fastapi==0.115.0
uvicorn[standard]==0.30.0
pydantic==2.9.0
python-dateutil==2.9.0
lunarcalendar==0.0.9       # 农历计算
pytest==8.3.0
httpx==0.27.0               # 测试用异步HTTP客户端
```

#### Node.js 前端

```
react@^18.3.0: UI框架
react-dom@^18.3.0: DOM渲染
react-router-dom@^6.26.0: 路由
@mui/material@^5.16.0: MUI组件库
@mui/icons-material@^5.16.0: MUI图标
@emotion/react@^11.13.0: CSS-in-JS引擎
@emotion/styled@^11.13.0: styled组件
axios@^1.7.0: HTTP客户端
zustand@^4.5.0: 状态管理
tailwindcss@^3.4.0: 原子化CSS
postcss@^8.4.0: CSS处理
autoprefixer@^10.4.0: CSS前缀
typescript@^5.5.0: 类型系统
vite@^5.4.0: 构建工具
@vitejs/plugin-react@^4.3.0: Vite React插件
```

---

### 7. 任务列表

#### T01：项目基础设施

- **说明**：搭建前后端项目骨架，包含所有配置文件、入口文件、依赖声明
- **源文件**：
  - `backend/pyproject.toml`
  - `backend/requirements.txt`
  - `backend/app/__init__.py`
  - `backend/app/main.py`
  - `backend/app/config.py`
  - `backend/app/models/__init__.py`
  - `backend/app/routers/__init__.py`
  - `backend/app/services/__init__.py`
  - `backend/app/schemas/__init__.py`
  - `backend/tests/__init__.py`
  - `frontend/package.json`
  - `frontend/vite.config.ts`
  - `frontend/tsconfig.json`
  - `frontend/tailwind.config.js`
  - `frontend/postcss.config.js`
  - `frontend/index.html`
  - `frontend/src/vite-env.d.ts`
  - `frontend/src/main.tsx`
  - `frontend/src/App.tsx`
  - `frontend/src/styles/globals.css`
- **依赖**：无
- **优先级**：P0

#### T02：数据层与核心算子

- **说明**：实现所有枚举定义、数据模型、生年四化表、飞宫算子、ValidFly验证、叠加算子⊕
- **源文件**：
  - `backend/app/models/enums.py`
  - `backend/app/models/palace_content.py`
  - `backend/app/models/chart.py`
  - `backend/app/models/proof_tree.py`
  - `backend/app/services/born_hua.py`
  - `backend/app/services/fly_operator.py`
  - `backend/app/services/valid_fly.py`
  - `backend/app/services/superposition.py`
  - `backend/app/services/school_context.py`
  - `frontend/src/types/index.ts`
  - `frontend/src/types/api.ts`
- **依赖**：T01
- **优先级**：P0

#### T03：业务服务与API层

- **说明**：实现安星排盘算法、证明树构建、质疑回溯、守恒验证、矛盾检测，以及所有API路由和Pydantic请求/响应模型，以及后端单元测试
- **源文件**：
  - `backend/app/services/star_placement.py`
  - `backend/app/services/proof_tree.py`
  - `backend/app/services/challenge.py`
  - `backend/app/services/conservation.py`
  - `backend/app/services/contradiction.py`
  - `backend/app/schemas/requests.py`
  - `backend/app/routers/chart.py`
  - `backend/app/routers/fly.py`
  - `backend/app/routers/proof.py`
  - `backend/app/routers/school.py`
  - `backend/tests/test_fly_operator.py`
  - `backend/tests/test_valid_fly.py`
  - `backend/tests/test_superposition.py`
  - `backend/tests/test_conservation.py`
  - `backend/tests/test_born_hua.py`
- **依赖**：T02
- **优先级**：P0

#### T04：前端组件与页面

- **说明**：实现所有React组件、页面、API客户端、状态管理、自定义Hooks
- **源文件**：
  - `frontend/src/api/client.ts`
  - `frontend/src/api/chartApi.ts`
  - `frontend/src/api/flyApi.ts`
  - `frontend/src/api/schoolApi.ts`
  - `frontend/src/stores/chartStore.ts`
  - `frontend/src/hooks/useChart.ts`
  - `frontend/src/components/PalaceGrid.tsx`
  - `frontend/src/components/ProofTree.tsx`
  - `frontend/src/components/ValidFlyChecker.tsx`
  - `frontend/src/components/SchoolSelector.tsx`
  - `frontend/src/components/ContradictionPanel.tsx`
  - `frontend/src/components/ConservationIndicator.tsx`
  - `frontend/src/pages/ChartView.tsx`
  - `frontend/src/pages/FlyProof.tsx`
  - `frontend/src/pages/ChallengeProof.tsx`
  - `frontend/src/pages/SchoolCompare.tsx`
- **依赖**：T01
- **优先级**：P0

#### T05：集成联调与样式完善

- **说明**：前后端联调、路由集成、全局样式微调、CORS配置验证、端到端流程测试
- **源文件**：
  - `frontend/src/App.tsx`（路由集成）
  - `frontend/src/styles/globals.css`（样式微调）
  - `backend/app/main.py`（CORS确认）
  - `backend/app/config.py`（配置确认）
- **依赖**：T03, T04
- **优先级**：P1

---

### 8. 共享知识

```
- 所有API响应统一格式：{code: int, data: Any, message: str}
- 认证：当前阶段无需认证，后续可扩展JWT
- 日期时间：统一使用ISO 8601 UTC格式传输
- 宫位编号：Palace枚举值0-11，对应地支序，模12运算
- 四化编号：Hua枚举值0-3（禄权科忌）
- 流派配置：Step步长存储在school_context.py的字典中，key为SchoolContext枚举
- 前端状态：Zustand store管理chart、proofTree、school等全局状态
- 枚举序列化：Palace/Star/Hua/Tiangan/SchoolContext在API中以字符串传输（非数字）
- 错误处理：FastAPI用HTTPException，前端用Axios拦截器统一处理
- 证明树ID：使用 "{palace}_{hua}_{depth}" 格式，如 "命宫_禄_0"
```

---

### 9. 任务依赖图

```mermaid
graph TD
    T01[T01: 项目基础设施]
    T02[T02: 数据层与核心算子]
    T03[T03: 业务服务与API层]
    T04[T04: 前端组件与页面]
    T05[T05: 集成联调与样式完善]

    T01 --> T02
    T01 --> T04
    T02 --> T03
    T03 --> T05
    T04 --> T05

    style T01 fill:#4CAF50,color:#fff
    style T02 fill:#2196F3,color:#fff
    style T03 fill:#2196F3,color:#fff
    style T04 fill:#2196F3,color:#fff
    style T05 fill:#FF9800,color:#fff
```

**关键路径**：T01 → T02 → T03 → T05  
**可并行**：T02 与 T04 可并行开发（T04 仅依赖 T01 的项目骨架）
