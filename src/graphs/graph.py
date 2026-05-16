"""
AI 代码迁移助手 - 主图编排

将 Python 项目自动迁移到 TypeScript。
"""
from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    # 节点输入类型
    ProjectScanInput,
    SyntaxAnalyzeInput,
    DepMappingInput,
    TestAnalyzeInput,
    TypeInferInput,
    MigrationPlanInput,
    FileConvertLoopInput,
    ProjectAssembleInput,
    TestMigrateInput,
    ReportGenInput,
    # 节点输出类型
    ProjectScanOutput,
    SyntaxAnalyzeOutput,
    DepMappingOutput,
    TestAnalyzeOutput,
    TypeInferOutput,
    MigrationPlanOutput,
    FileConvertLoopOutput,
    ProjectAssembleOutput,
    TestMigrateOutput,
    ReportGenOutput
)

# 导入节点函数
from graphs.nodes.project_scan_node import project_scan_node
from graphs.nodes.syntax_analyze_node import syntax_analyze_node
from graphs.nodes.dep_mapping_node import dep_mapping_node
from graphs.nodes.test_analyze_node import test_analyze_node
from graphs.nodes.type_infer_node import type_infer_node
from graphs.nodes.migration_plan_node import migration_plan_node
from graphs.nodes.file_convert_loop_node import file_convert_loop_node
from graphs.nodes.project_assemble_node import project_assemble_node
from graphs.nodes.test_migrate_node import test_migrate_node
from graphs.nodes.report_gen_node import report_gen_node


# ============================================
# 节点函数 - 符合签名规范
# ============================================

def project_scan_node_wrapper(
    state: ProjectScanInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ProjectScanOutput:
    """
    title: 项目扫描
    desc: 扫描 Python 项目结构，识别文件树、入口文件和依赖
    """
    return project_scan_node(state, config, runtime)


def syntax_analyze_node_wrapper(
    state: SyntaxAnalyzeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> SyntaxAnalyzeOutput:
    """
    title: 语法分析
    desc: 分析 Python 代码语法结构，识别类、函数、装饰器等
    integrations: 大语言模型
    """
    return syntax_analyze_node(state, config, runtime)


def dep_mapping_node_wrapper(
    state: DepMappingInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> DepMappingOutput:
    """
    title: 依赖映射
    desc: 映射 Python 依赖到 TypeScript 等效包
    integrations: 大语言模型
    """
    return dep_mapping_node(state, config, runtime)


def test_analyze_node_wrapper(
    state: TestAnalyzeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> TestAnalyzeOutput:
    """
    title: 测试分析
    desc: 分析 Python 测试框架和测试模式
    integrations: 大语言模型
    """
    return test_analyze_node(state, config, runtime)


def type_infer_node_wrapper(
    state: TypeInferInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> TypeInferOutput:
    """
    title: 类型推断
    desc: 推断 Python 类型并生成 TypeScript 类型定义
    integrations: 大语言模型
    """
    return type_infer_node(state, config, runtime)


def migration_plan_node_wrapper(
    state: MigrationPlanInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> MigrationPlanOutput:
    """
    title: 迁移计划
    desc: 制定迁移计划，包括文件转换顺序、依赖安装和风险评估
    integrations: 大语言模型
    """
    return migration_plan_node(state, config, runtime)


def file_convert_loop_node_wrapper(
    state: FileConvertLoopInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FileConvertLoopOutput:
    """
    title: 文件转换循环
    desc: 按拓扑序逐文件转换，调用子图完成 Python 到 TypeScript 的转换
    """
    return file_convert_loop_node(state, config, runtime)


def project_assemble_node_wrapper(
    state: ProjectAssembleInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ProjectAssembleOutput:
    """
    title: 项目组装
    desc: 组装完整的 TypeScript 项目，生成配置文件和目录结构
    """
    return project_assemble_node(state, config, runtime)


def test_migrate_node_wrapper(
    state: TestMigrateInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> TestMigrateOutput:
    """
    title: 测试迁移
    desc: 使用 LLM 将 Python 测试代码迁移到 TypeScript (Vitest)
    integrations: 大语言模型
    """
    return test_migrate_node(state, config, runtime)


def report_gen_node_wrapper(
    state: ReportGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ReportGenOutput:
    """
    title: 报告生成
    desc: 生成迁移报告并上传到对象存储
    integrations: 文档生成
    """
    return report_gen_node(state, config, runtime)


# ============================================
# 主图编排
# ============================================

# 创建状态图
builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput
)

# 添加节点
# ① 项目扫描节点
builder.add_node("project_scan", project_scan_node_wrapper)

# ②-⑤ 4路并行分析节点
builder.add_node(
    "syntax_analyze",
    syntax_analyze_node_wrapper,
    metadata={"type": "agent", "llm_cfg": "config/syntax_analyze_llm_cfg.json"}
)
builder.add_node(
    "dep_mapping",
    dep_mapping_node_wrapper,
    metadata={"type": "agent", "llm_cfg": "config/dep_mapping_llm_cfg.json"}
)
builder.add_node(
    "test_analyze",
    test_analyze_node_wrapper,
    metadata={"type": "agent", "llm_cfg": "config/test_analyze_llm_cfg.json"}
)
builder.add_node(
    "type_infer",
    type_infer_node_wrapper,
    metadata={"type": "agent", "llm_cfg": "config/type_infer_llm_cfg.json"}
)

# ⑥ 迁移计划节点
builder.add_node(
    "migration_plan",
    migration_plan_node_wrapper,
    metadata={"type": "agent", "llm_cfg": "config/migration_plan_llm_cfg.json"}
)

# ⑦ 文件转换循环节点
builder.add_node(
    "file_convert_loop",
    file_convert_loop_node_wrapper,
    metadata={"type": "looparray"}
)

# ⑩ 项目组装节点
builder.add_node("project_assemble", project_assemble_node_wrapper)

# ⑪ 测试迁移节点
builder.add_node(
    "test_migrate",
    test_migrate_node_wrapper,
    metadata={"type": "agent", "llm_cfg": "config/test_migrate_llm_cfg.json"}
)

# ⑫ 报告生成节点
builder.add_node("report_gen", report_gen_node_wrapper)


# ============================================
# 添加边
# ============================================

# 设置入口点
builder.set_entry_point("project_scan")

# project_scan -> 4路并行分析
builder.add_edge("project_scan", "syntax_analyze")
builder.add_edge("project_scan", "dep_mapping")
builder.add_edge("project_scan", "test_analyze")
builder.add_edge("project_scan", "type_infer")

# 4路并行 -> migration_plan（汇聚）
builder.add_edge(
    ["syntax_analyze", "dep_mapping", "test_analyze", "type_infer"],
    "migration_plan"
)

# migration_plan -> file_convert_loop
builder.add_edge("migration_plan", "file_convert_loop")

# file_convert_loop -> project_assemble
builder.add_edge("file_convert_loop", "project_assemble")

# project_assemble -> test_migrate
builder.add_edge("project_assemble", "test_migrate")

# test_migrate -> report_gen
builder.add_edge("test_migrate", "report_gen")

# report_gen -> END
builder.add_edge("report_gen", END)


# ============================================
# 编译图
# ============================================

main_graph = builder.compile()
