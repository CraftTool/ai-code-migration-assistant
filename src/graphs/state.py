"""
AI 代码迁移助手 - 状态定义

定义工作流的全局状态、图的输入输出以及各节点的输入输出数据结构。
"""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# ============================================
# 全局状态定义
# ============================================
class GlobalState(BaseModel):
    """全局状态：存储整个工作流的中间数据"""
    # 输入参数
    project_path: str = Field(default="", description="Python 项目路径或 Git 仓库 URL")
    target_config: Dict[str, Any] = Field(
        default_factory=lambda: {
            "ts_version": "5.3",
            "module_system": "commonjs",
            "framework": "express"
        },
        description="目标配置（TS 版本、模块系统等）"
    )
    
    # 项目扫描结果
    project_map: Dict[str, Any] = Field(default_factory=dict, description="项目结构映射")
    
    # 4 路并行分析结果
    syntax_map: Dict[str, Any] = Field(default_factory=dict, description="语法分析结果")
    dep_map: Dict[str, Any] = Field(default_factory=dict, description="依赖映射结果")
    test_strategy: Dict[str, Any] = Field(default_factory=dict, description="测试分析结果")
    type_map: Dict[str, Any] = Field(default_factory=dict, description="类型推断结果")
    
    # 迁移计划
    migration_plan: Dict[str, Any] = Field(default_factory=dict, description="迁移计划")
    
    # 转换结果
    converted_files: List[Dict[str, Any]] = Field(default_factory=list, description="已转换的文件列表")
    
    # 最终产物
    ts_project: Dict[str, Any] = Field(default_factory=dict, description="TypeScript 项目结构")
    test_files: Dict[str, Any] = Field(default_factory=dict, description="迁移后的测试文件")
    
    # 报告与统计
    report_url: str = Field(default="", description="迁移报告 URL")
    stats: Dict[str, Any] = Field(default_factory=dict, description="迁移统计信息")


# ============================================
# 图的输入输出定义
# ============================================
class GraphInput(BaseModel):
    """工作流输入"""
    project_path: str = Field(..., description="Python 项目路径或 Git 仓库 URL")
    target_config: Dict[str, Any] = Field(
        default_factory=lambda: {
            "ts_version": "5.3",
            "module_system": "commonjs",
            "framework": "express"
        },
        description="目标配置（TS 版本、模块系统等）"
    )


class GraphOutput(BaseModel):
    """工作流输出"""
    ts_project: Dict[str, Any] = Field(default_factory=dict, description="TypeScript 项目结构")
    report_url: str = Field(default="", description="迁移报告下载 URL")
    stats: Dict[str, Any] = Field(default_factory=dict, description="迁移统计信息")


# ============================================
# 节点输入输出定义 - 按节点顺序
# ============================================

# ① 项目扫描节点
class ProjectScanInput(BaseModel):
    """项目扫描节点输入"""
    project_path: str = Field(..., description="Python 项目路径或 Git 仓库 URL")


class ProjectScanOutput(BaseModel):
    """项目扫描节点输出"""
    project_map: Dict[str, Any] = Field(..., description="项目结构映射")


# ② 语法分析节点
class SyntaxAnalyzeInput(BaseModel):
    """语法分析节点输入"""
    project_map: Dict[str, Any] = Field(..., description="项目结构映射")


class SyntaxAnalyzeOutput(BaseModel):
    """语法分析节点输出"""
    syntax_map: Dict[str, Any] = Field(..., description="语法分析结果")


# ③ 依赖映射节点
class DepMappingInput(BaseModel):
    """依赖映射节点输入"""
    project_map: Dict[str, Any] = Field(..., description="项目结构映射")


class DepMappingOutput(BaseModel):
    """依赖映射节点输出"""
    dep_map: Dict[str, Any] = Field(..., description="依赖映射结果")


# ④ 测试分析节点
class TestAnalyzeInput(BaseModel):
    """测试分析节点输入"""
    project_map: Dict[str, Any] = Field(..., description="项目结构映射")


class TestAnalyzeOutput(BaseModel):
    """测试分析节点输出"""
    test_strategy: Dict[str, Any] = Field(..., description="测试分析结果")


# ⑤ 类型推断节点
class TypeInferInput(BaseModel):
    """类型推断节点输入"""
    project_map: Dict[str, Any] = Field(..., description="项目结构映射")


class TypeInferOutput(BaseModel):
    """类型推断节点输出"""
    type_map: Dict[str, Any] = Field(..., description="类型推断结果")


# ⑥ 迁移计划节点
class MigrationPlanInput(BaseModel):
    """迁移计划节点输入"""
    project_map: Dict[str, Any] = Field(..., description="项目结构映射")
    syntax_map: Dict[str, Any] = Field(..., description="语法分析结果")
    dep_map: Dict[str, Any] = Field(..., description="依赖映射结果")
    test_strategy: Dict[str, Any] = Field(..., description="测试分析结果")
    type_map: Dict[str, Any] = Field(..., description="类型推断结果")


class MigrationPlanOutput(BaseModel):
    """迁移计划节点输出"""
    migration_plan: Dict[str, Any] = Field(..., description="迁移计划")


# ⑦ 文件转换循环节点
class FileConvertLoopInput(BaseModel):
    """文件转换循环节点输入"""
    migration_plan: Dict[str, Any] = Field(..., description="迁移计划")
    project_map: Dict[str, Any] = Field(..., description="项目结构映射")
    dep_map: Dict[str, Any] = Field(..., description="依赖映射结果")
    type_map: Dict[str, Any] = Field(..., description="类型推断结果")


class FileConvertLoopOutput(BaseModel):
    """文件转换循环节点输出"""
    converted_files: List[Dict[str, Any]] = Field(..., description="已转换的文件列表")


# ⑧ 代码转换节点（子图内）
class CodeConvertInput(BaseModel):
    """代码转换节点输入"""
    file_info: Dict[str, Any] = Field(..., description="文件信息")
    context: Dict[str, Any] = Field(..., description="转换上下文")


class CodeConvertOutput(BaseModel):
    """代码转换节点输出"""
    converted_code: str = Field(..., description="转换后的 TypeScript 代码")


# ⑨ 类型检查节点（子图内）
class TypeCheckInput(BaseModel):
    """类型检查节点输入"""
    converted_code: str = Field(..., description="转换后的 TypeScript 代码")


class TypeCheckOutput(BaseModel):
    """类型检查节点输出"""
    checked_code: str = Field(..., description="检查后的代码")
    issues: List[Dict[str, Any]] = Field(default_factory=list, description="类型问题列表")
    passed: bool = Field(default=False, description="是否通过检查")


# ⑩ 项目组装节点
class ProjectAssembleInput(BaseModel):
    """项目组装节点输入"""
    converted_files: List[Dict[str, Any]] = Field(..., description="已转换的文件列表")
    dep_map: Dict[str, Any] = Field(..., description="依赖映射结果")
    migration_plan: Dict[str, Any] = Field(..., description="迁移计划")


class ProjectAssembleOutput(BaseModel):
    """项目组装节点输出"""
    ts_project: Dict[str, Any] = Field(..., description="TypeScript 项目结构")


# ⑪ 测试迁移节点
class TestMigrateInput(BaseModel):
    """测试迁移节点输入"""
    ts_project: Dict[str, Any] = Field(..., description="TypeScript 项目结构")
    test_strategy: Dict[str, Any] = Field(..., description="测试分析结果")


class TestMigrateOutput(BaseModel):
    """测试迁移节点输出"""
    test_files: Dict[str, Any] = Field(..., description="迁移后的测试文件")


# ⑫ 报告生成节点
class ReportGenInput(BaseModel):
    """报告生成节点输入"""
    project_map: Dict[str, Any] = Field(..., description="项目结构映射")
    converted_files: List[Dict[str, Any]] = Field(..., description="已转换的文件列表")
    ts_project: Dict[str, Any] = Field(..., description="TypeScript 项目结构")
    migration_plan: Dict[str, Any] = Field(..., description="迁移计划")


class ReportGenOutput(BaseModel):
    """报告生成节点输出"""
    report_url: str = Field(..., description="迁移报告 URL")
    stats: Dict[str, Any] = Field(..., description="迁移统计信息")
