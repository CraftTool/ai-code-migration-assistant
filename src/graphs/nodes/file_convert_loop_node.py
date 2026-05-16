"""
⑦ 文件转换循环节点

按拓扑序逐文件转换，调用子图。
"""
import os
from pathlib import Path
from typing import Any, Dict, List

from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import FileConvertLoopInput, FileConvertLoopOutput
from graphs.loop_graph import run_convert_subgraph


def _collect_python_files(file_tree: Dict[str, Any], base_path: str = "") -> List[Dict[str, Any]]:
    """
    递归收集所有 Python 文件
    
    Args:
        file_tree: 文件树
        base_path: 基础路径
    
    Returns:
        文件信息列表
    """
    files: List[Dict[str, Any]] = []
    
    for name, info in file_tree.items():
        current_path = f"{base_path}/{name}" if base_path else name
        
        if info.get("type") == "file" and name.endswith(".py"):
            # 读取文件内容
            file_path = Path(current_path)
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception:
                content = ""
            
            files.append({
                "path": current_path,
                "name": name,
                "content": content,
                "lines": info.get("lines", 0),
                "imports": info.get("imports", [])
            })
        elif info.get("type") == "dir":
            children = info.get("children", {})
            files.extend(_collect_python_files(children, current_path))
    
    return files


def _sort_files_by_dependency(
    files: List[Dict[str, Any]],
    migration_plan: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    按依赖关系排序文件
    
    Args:
        files: 文件列表
        migration_plan: 迁移计划
    
    Returns:
        排序后的文件列表
    """
    # 从迁移计划中获取转换顺序
    conversion_order = migration_plan.get("conversion_order", [])
    
    if not conversion_order:
        # 如果没有转换顺序，返回原始顺序
        return files
    
    # 创建文件路径到文件的映射
    file_map = {file_info["path"]: file_info for file_info in files}
    
    # 按转换顺序重新排列
    sorted_files: List[Dict[str, Any]] = []
    for item in conversion_order:
        file_path = item.get("file", "")
        if file_path in file_map:
            sorted_files.append(file_map[file_path])
    
    # 添加未在转换顺序中的文件
    for file_info in files:
        if file_info not in sorted_files:
            sorted_files.append(file_info)
    
    return sorted_files


def file_convert_loop_node(
    state: FileConvertLoopInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FileConvertLoopOutput:
    """
    title: 文件转换循环
    desc: 按拓扑序逐文件转换，调用子图完成 Python 到 TypeScript 的转换
    """
    ctx = runtime.context
    
    # 从项目结构中收集所有 Python 文件
    file_tree = state.project_map.get("file_tree", {})
    all_files = _collect_python_files(file_tree)
    
    # 按依赖关系排序
    sorted_files = _sort_files_by_dependency(all_files, state.migration_plan)
    
    # 准备转换上下文
    context = {
        "dep_map": state.dep_map,
        "type_map": state.type_map,
        "already_converted": {}  # 已转换文件缓存
    }
    
    # 逐文件转换
    converted_files: List[Dict[str, Any]] = []
    
    for file_info in sorted_files:
        # 调用子图转换文件
        result = run_convert_subgraph(file_info, context, runtime)
        
        # 添加到已转换列表
        converted_files.append(result)
        
        # 更新已转换文件缓存
        context["already_converted"][file_info["path"]] = result["converted_code"]
    
    return FileConvertLoopOutput(converted_files=converted_files)
