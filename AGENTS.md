# AI 代码迁移助手

## 项目概述
- **名称**: AI Code Migration Assistant
- **功能**: 自动将 Python 项目迁移到 TypeScript，包括代码转换、依赖映射、测试迁移和报告生成

## 节点清单

| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| project_scan | `nodes/project_scan_node.py` | task | 扫描 Python 项目结构 | - | - |
| syntax_analyze | `nodes/syntax_analyze_node.py` | agent | 分析语法结构（类、函数、装饰器等） | - | `config/syntax_analyze_llm_cfg.json` |
| dep_mapping | `nodes/dep_mapping_node.py` | agent | 映射 Python 依赖到 TypeScript | - | `config/dep_mapping_llm_cfg.json` |
| test_analyze | `nodes/test_analyze_node.py` | agent | 分析测试框架和模式 | - | `config/test_analyze_llm_cfg.json` |
| type_infer | `nodes/type_infer_node.py` | agent | 推断类型并生成 TS 类型定义 | - | `config/type_infer_llm_cfg.json` |
| migration_plan | `nodes/migration_plan_node.py` | agent | 制定迁移计划（拓扑排序、风险评估） | - | `config/migration_plan_llm_cfg.json` |
| file_convert_loop | `nodes/file_convert_loop_node.py` | looparray | 循环转换每个文件 | - | - |
| project_assemble | `nodes/project_assemble_node.py` | task | 组装 TS 项目结构 | - | - |
| test_migrate | `nodes/test_migrate_node.py` | agent | 迁移测试代码到 Vitest | - | `config/test_migrate_llm_cfg.json` |
| report_gen | `nodes/report_gen_node.py` | task | 生成迁移报告并上传 | - | - |

**类型说明**: task(普通任务) / agent(大模型) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 子图清单

| 子图名 | 文件位置 | 功能描述 | 被调用节点 |
|-------|---------|------|---------|
| convert_one_file | `loop_graph.py` | 单文件转换（code_convert + type_check） | file_convert_loop |

## 技能使用

- **大语言模型**: 所有 Agent 节点使用 `doubao-seed-2-0-pro-260215` 模型
- **文档生成**: 报告生成节点使用文档生成技能生成 PDF 报告
- **对象存储**: 最终产物上传到对象存储

## 工作流程

```
输入: Python 项目路径
  │
  ├─→ project_scan (扫描项目结构)
  │
  ├─→ [并行] syntax_analyze (语法分析)
  │         dep_mapping (依赖映射)
  │         test_analyze (测试分析)
  │         type_infer (类型推断)
  │
  ├─→ migration_plan (制定迁移计划)
  │
  ├─→ file_convert_loop [循环] (逐文件转换)
  │     └─→ code_convert (Python → TypeScript)
  │     └─→ type_check (类型检查)
  │
  ├─→ project_assemble (组装项目)
  │
  ├─→ test_migrate (迁移测试)
  │
  └─→ report_gen (生成报告)
  │
输出: TypeScript 项目 + 迁移报告
```

## 配置文件

| 文件 | 用途 | 模型 | 温度 |
|-----|------|------|------|
| `syntax_analyze_llm_cfg.json` | 语法分析 | doubao-seed-2-0-pro-260215 | 0.1 |
| `dep_mapping_llm_cfg.json` | 依赖映射 | doubao-seed-2-0-pro-260215 | 0.2 |
| `test_analyze_llm_cfg.json` | 测试分析 | doubao-seed-2-0-pro-260215 | 0.2 |
| `type_infer_llm_cfg.json` | 类型推断 | doubao-seed-2-0-pro-260215 | 0.1 |
| `migration_plan_llm_cfg.json` | 迁移计划 | doubao-seed-2-0-pro-260215 | 0.2 |
| `code_convert_llm_cfg.json` | 代码转换 | doubao-seed-2-0-pro-260215 | 0.1 |
| `test_migrate_llm_cfg.json` | 测试迁移 | doubao-seed-2-0-pro-260215 | 0.2 |

## 使用方法

### 输入参数

```python
{
    "project_path": "/path/to/python/project",  # Python 项目路径
    "target_config": {
        "ts_version": "5.3",          # TypeScript 版本
        "module_system": "commonjs",   # 模块系统
        "framework": "express"         # 目标框架
    }
}
```

### 输出结果

```python
{
    "ts_project_url": "https://...",  # TypeScript 项目下载 URL
    "report_url": "https://...",      # 迁移报告下载 URL
    "stats": {
        "files_converted": 22,
        "files_manual": 2,
        "auto_conversion_rate": "91.7%",
        "type_coverage_after": "92%"
    }
}
```

## 关键特性

1. **4 路并行分析**: 语法、依赖、测试、类型同时分析
2. **拓扑排序转换**: 按依赖关系顺序转换文件
3. **智能类型推断**: 自动推断并生成 TypeScript 类型定义
4. **测试迁移**: pytest/unittest 自动转换为 Vitest
5. **完整报告**: 生成详细的迁移报告和统计信息

## 限制说明

- 需要手动处理复杂的 Python 特性（如元类、动态代码）
- Git 仓库克隆功能需额外实现
- 大型项目可能需要较长时间（约 2 分钟/100 文件）
