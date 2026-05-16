# 🔄 AI 代码迁移助手

> 自动化 Python 到 TypeScript 的代码迁移工具，基于 LangGraph 工作流编排

## 📋 项目简介

AI 代码迁移助手是一个智能化的代码迁移工具，能够自动将 Python 项目转换为 TypeScript 项目。通过多 Agent 协作、并行分析、类型推断等技术，实现高质量的代码迁移。

### 核心特性

- ✅ **智能代码转换**：Python → TypeScript 语法自动转换
- ✅ **4 路并行分析**：语法、依赖、测试、类型同时分析，提升效率
- ✅ **拓扑排序转换**：按依赖关系顺序处理文件，确保转换正确性
- ✅ **智能类型推断**：自动生成 TypeScript 类型定义，提升类型覆盖率
- ✅ **依赖映射**：Python 包 → npm 包自动映射（如 FastAPI → Express）
- ✅ **测试迁移**：pytest → Vitest 测试用例自动转换
- ✅ **项目配置生成**：自动生成 package.json、tsconfig.json、.eslintrc.json
- ✅ **迁移报告**：生成详细的 PDF 迁移报告，包含统计和问题清单

## 🏗️ 架构设计

```
输入: Python项目路径 + 目标配置
              │
              ▼
     ┌──────────────────────────────┐
     │ ① 项目扫描                    │
     │ • 文件树遍历                  │
     │ • 识别入口文件                │
     │ • 识别第三方依赖              │
     └─────────────┬────────────────┘
                   │
         ┌─────────┼─────────┬──────────┐
         │         │         │          │
         ▼         ▼         ▼          ▼
   ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐
   │②语法    │ │③依赖    │ │④测试    │ │⑤类型    │  ← 4路并行
   │分析     │ │映射     │ │分析     │ │推断    │
   └───┬────┘ └───┬────┘ └───┬────┘ └───┬────┘
       │         │         │          │
       └─────────┼─────────┼──────────┘
                 │ (汇聚)
                 ▼
     ┌──────────────────────────────┐
     │ ⑥ 制定迁移计划                │
     │ • 文件转换顺序(拓扑排序)       │
     │ • 依赖安装清单                │
     └─────────────┬────────────────┘
                   │
                   ▼
     ┌──────────────────────────────┐
     │ ⑦ 逐文件转换(子图循环)        │
     │ • Python → TypeScript        │
     │ • 类型检查与修复              │
     └─────────────┬────────────────┘
                   │
                   ▼
     ┌──────────────────────────────┐
     │ ⑧ 项目组装                    │
     │ • 生成配置文件                │
     │ • 安装依赖列表                │
     └─────────────┬────────────────┘
                   │
                   ▼
     ┌──────────────────────────────┐
     │ ⑨ 测试迁移                    │
     │ • pytest → Vitest            │
     └─────────────┬────────────────┘
                   │
                   ▼
     ┌──────────────────────────────┐
     │ ⑩ 生成迁移报告                │
     └─────────────┬────────────────┘
                   │
                   ▼
         输出: TS项目 + 迁移报告
```

## 🚀 快速开始

### 本地运行

```bash
# 运行完整工作流
bash scripts/local_run.sh -m flow

# 运行单个节点
bash scripts/local_run.sh -m node -n node_name
```

### HTTP 服务

```bash
# 启动 HTTP 服务
bash scripts/http_run.sh -m http -p 5000
```

### API 调用示例

```bash
curl -X POST http://localhost:5000/run \
  -H "Content-Type: application/json" \
  -d '{
    "project_path": "/path/to/python/project",
    "target_config": {
      "ts_version": "5.3",
      "module_system": "commonjs",
      "framework": "express"
    }
  }'
```

## 📦 节点说明

| 节点名称 | 类型 | 功能描述 | 配置文件 |
|---------|------|---------|---------|
| project_scan | Task | 扫描项目结构，识别文件和依赖 | - |
| syntax_analyze | Agent | 分析 Python 语法特性 | config/syntax_analyze_llm_cfg.json |
| dep_mapping | Agent | 映射 Python 依赖到 npm 包 | config/dep_mapping_llm_cfg.json |
| test_analyze | Agent | 分析测试框架和用例 | config/test_analyze_llm_cfg.json |
| type_infer | Agent | 推断类型定义 | config/type_infer_llm_cfg.json |
| migration_plan | Agent | 制定迁移计划 | config/migration_plan_llm_cfg.json |
| file_convert_loop | LoopArray | 循环转换每个文件 | - |
| project_assemble | Task | 组装 TS 项目结构 | - |
| test_migrate | Agent | 迁移测试用例 | config/test_migrate_llm_cfg.json |
| report_gen | Task | 生成迁移报告 | - |

## 🔄 Python → TypeScript 转换对照

| Python | TypeScript | 说明 |
|--------|-----------|------|
| `def foo(x: int) -> str:` | `function foo(x: number): string` | 函数定义 |
| `class User(BaseModel):` | `interface User { ... }` + `z.object({...})` | 数据模型 |
| `Optional[str]` | `string \| undefined` | 可选类型 |
| `Union[str, int]` | `string \| number` | 联合类型 |
| `List[User]` | `User[]` | 数组类型 |
| `Dict[str, Any]` | `Record<string, any>` | 字典类型 |
| `@app.get("/")` | `app.get("/", handler)` | 装饰器 → 函数调用 |
| `async def` | `async function` | 异步函数 |
| `pytest` | `Vitest` | 测试框架 |

## 📊 输出示例

### 1. TypeScript 项目结构

```
ts-project/
├── package.json              # 依赖声明
├── tsconfig.json             # TypeScript 配置
├── .eslintrc.json            # Lint 配置
├── src/
│   ├── index.ts              # 入口文件
│   ├── models/               # 数据模型
│   ├── routes/               # 路由处理
│   └── services/             # 业务逻辑
├── tests/                    # 测试文件
└── README.md                 # 迁移说明
```

### 2. 迁移报告

生成的 PDF 报告包含：
- 📊 迁移统计（文件数、代码行数、转换率）
- 📦 依赖替换清单
- ⚠️ 需手动处理的问题
- 🏷️ 类型覆盖率对比
- 🚀 运行命令说明

### 3. 统计信息

```json
{
  "files_converted": 22,
  "files_manual": 2,
  "total_files": 28,
  "source_lines": 8500,
  "target_lines": 9200,
  "auto_conversion_rate": "91.7%",
  "tests_migrated": 18,
  "type_coverage_before": "65%",
  "type_coverage_after": "92%"
}
```

## 🛠️ 技术栈

- **工作流引擎**: LangGraph 1.0
- **LLM 模型**: Doubao-Seed-2.0-Pro
- **文档生成**: PDF/DOCX 生成
- **对象存储**: S3 兼容存储

## 📁 项目结构

```
.
├── config/                   # LLM 配置文件
│   ├── syntax_analyze_llm_cfg.json
│   ├── dep_mapping_llm_cfg.json
│   ├── test_analyze_llm_cfg.json
│   ├── type_infer_llm_cfg.json
│   ├── migration_plan_llm_cfg.json
│   ├── code_convert_llm_cfg.json
│   └── test_migrate_llm_cfg.json
├── src/
│   ├── graphs/              # 工作流编排
│   │   ├── state.py        # 状态定义
│   │   ├── graph.py        # 主图编排
│   │   ├── loop_graph.py   # 子图实现
│   │   └── nodes/          # 节点实现
│   │       ├── project_scan_node.py
│   │       ├── syntax_analyze_node.py
│   │       ├── dep_mapping_node.py
│   │       ├── test_analyze_node.py
│   │       ├── type_infer_node.py
│   │       ├── migration_plan_node.py
│   │       ├── file_convert_loop_node.py
│   │       ├── project_assemble_node.py
│   │       ├── test_migrate_node.py
│   │       └── report_gen_node.py
│   ├── tools/              # 工具函数
│   ├── utils/              # 业务封装
│   └── main.py             # 运行入口
├── scripts/                 # 运行脚本
├── assets/                  # 资源文件
├── AGENTS.md               # Agent 规范文档
└── README.md               # 本文件
```

## 🎯 使用场景

1. **项目重构**: 将遗留 Python 项目迁移到 TypeScript
2. **技术栈升级**: 从 Python 生态迁移到 Node.js 生态
3. **团队协作**: 统一团队技术栈，降低维护成本
4. **学习参考**: 对比 Python 和 TypeScript 的实现差异

## ⚠️ 注意事项

1. **复杂特性**: 部分 Python 特性（如 metaclass、contextmanager）需要手动处理
2. **动态类型**: 动态类型代码可能无法完全推断，需要人工补充类型
3. **第三方库**: 部分 Python 特有库可能没有对应的 npm 包
4. **测试验证**: 迁移后需要运行测试验证功能正确性

## 📈 性能指标

- **转换速度**: 约 4-5 秒/文件
- **自动转换率**: > 90%（简单项目）
- **类型覆盖率**: 平均提升 20-30%
- **报告生成**: < 3 秒

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License
