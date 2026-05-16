"""
子图定义：逐文件转换

包含 code_convert 和 type_check 节点，用于单个文件的转换和类型检查。
"""
import json
import os
from typing import Any, Dict

from jinja2 import Template
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END

from graphs.state import (
    CodeConvertInput,
    CodeConvertOutput,
    TypeCheckInput,
    TypeCheckOutput
)


def code_convert_node(
    state: CodeConvertInput,
    config: dict,
    runtime: Any
) -> CodeConvertOutput:
    """
    代码转换节点（子图内）
    
    将单个 Python 文件转换为 TypeScript
    """
    from coze_coding_dev_sdk import LLMClient
    
    # 从 runtime 获取 context
    ctx = runtime.context if hasattr(runtime, 'context') else None
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH"),
        "config/code_convert_llm_cfg.json"
    )
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 提取文件信息
    file_info = state.file_info
    file_path = file_info.get("path", "")
    python_code = file_info.get("content", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render(
        file_path=file_path,
        python_code=python_code,
        dep_map_json=json.dumps(state.context.get("dep_map", {}), indent=2, ensure_ascii=False),
        type_map_json=json.dumps(state.context.get("type_map", {}), indent=2, ensure_ascii=False),
        converted_files_json=json.dumps(state.context.get("already_converted", {}), indent=2, ensure_ascii=False)
    )
    
    # 初始化 LLM 客户端
    client = LLMClient(ctx=ctx)
    
    # 构建消息
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    # 调用 LLM
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-2-0-pro-260215"),
        temperature=llm_config.get("temperature", 0.1),
        max_completion_tokens=llm_config.get("max_completion_tokens", 32000),
        thinking=llm_config.get("thinking", "enabled")
    )
    
    # 解析响应
    response_content = response.content
    if isinstance(response_content, str):
        converted_code = response_content.strip()
    elif isinstance(response_content, list):
        text_parts = []
        for item in response_content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
        converted_code = " ".join(text_parts).strip()
    else:
        converted_code = str(response_content).strip()
    
    # 移除可能的 Markdown 标记
    if converted_code.startswith("```typescript"):
        converted_code = converted_code[13:]
    if converted_code.startswith("```ts"):
        converted_code = converted_code[5:]
    if converted_code.startswith("```"):
        converted_code = converted_code[3:]
    if converted_code.endswith("```"):
        converted_code = converted_code[:-3]
    converted_code = converted_code.strip()
    
    return CodeConvertOutput(converted_code=converted_code)


def type_check_node(
    state: TypeCheckInput,
    config: dict,
    runtime: Any
) -> TypeCheckOutput:
    """
    类型检查节点（子图内）
    
    检查转换后代码的类型正确性
    """
    from coze_coding_dev_sdk import LLMClient
    
    # 从 runtime 获取 context
    ctx = runtime.context if hasattr(runtime, 'context') else None
    
    converted_code = state.converted_code
    
    # 简化的类型检查：检查是否有 any 类型
    issues: list[Dict[str, Any]] = []
    
    if ": any" in converted_code or ": any[]" in converted_code:
        lines = converted_code.split('\n')
        for i, line in enumerate(lines, 1):
            if ": any" in line:
                issues.append({
                    "line": i,
                    "severity": "warning",
                    "message": "使用了 any 类型，建议指定具体类型",
                    "fix": "将 any 替换为具体类型"
                })
    
    # 检查是否有缺失的类型注解
    lines = converted_code.split('\n')
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        # 检查函数定义是否缺少返回类型
        if (stripped.startswith("function ") or 
            stripped.startswith("async function ") or
            stripped.startswith("const ") or
            stripped.startswith("export function")):
            if "):" not in stripped and "=>" not in stripped:
                issues.append({
                    "line": i,
                    "severity": "error",
                    "message": "函数缺少返回类型注解",
                    "fix": "添加返回类型注解"
                })
    
    # 判断是否通过
    passed = len([issue for issue in issues if issue["severity"] == "error"]) == 0
    
    # 如果有问题但少于等于 3 个，自动修复
    if not passed and len(issues) <= 3:
        # 简化处理：直接返回原代码
        # 实际应用中应该调用 LLM 进行修复
        checked_code = converted_code
    else:
        checked_code = converted_code
    
    return TypeCheckOutput(
        checked_code=checked_code,
        issues=issues,
        passed=passed
    )


# 创建子图
def create_convert_subgraph():
    """
    创建文件转换子图
    """
    # 注意：子图不使用标准的 StateGraph，而是使用简化的流程
    # 这里我们直接返回一个包装函数
    return None


# 导出子图执行函数
def run_convert_subgraph(
    file_info: Dict[str, Any],
    context: Dict[str, Any],
    runtime: Any
) -> Dict[str, Any]:
    """
    执行文件转换子图
    
    Args:
        file_info: 文件信息
        context: 转换上下文
        runtime: 运行时对象
    
    Returns:
        转换结果
    """
    # 1. 代码转换
    convert_input = CodeConvertInput(
        file_info=file_info,
        context=context
    )
    convert_output = code_convert_node(convert_input, {}, runtime)
    
    # 2. 类型检查
    check_input = TypeCheckInput(
        converted_code=convert_output.converted_code
    )
    check_output = type_check_node(check_input, {}, runtime)
    
    # 3. 返回结果
    return {
        "file_path": file_info.get("path", ""),
        "ts_path": file_info.get("path", "").replace(".py", ".ts"),
        "converted_code": check_output.checked_code,
        "issues": check_output.issues,
        "status": "passed" if check_output.passed else "needs_review"
    }
