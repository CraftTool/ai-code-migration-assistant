"""
② 语法分析节点

使用 LLM 分析 Python 项目的语法结构。
"""
import json
import os
from jinja2 import Template

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_dev_sdk import LLMClient
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import SyntaxAnalyzeInput, SyntaxAnalyzeOutput


def syntax_analyze_node(
    state: SyntaxAnalyzeInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> SyntaxAnalyzeOutput:
    """
    title: 语法分析
    desc: 使用 LLM 分析 Python 项目的语法结构，识别类、函数、装饰器等模式
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH"),
        config['metadata']['llm_cfg']
    )
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render(
        project_map_json=json.dumps(state.project_map, indent=2, ensure_ascii=False)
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
        max_completion_tokens=llm_config.get("max_completion_tokens", 16000),
        thinking=llm_config.get("thinking", "enabled")
    )
    
    # 解析响应
    response_content = response.content
    if isinstance(response_content, str):
        content_str = response_content.strip()
    elif isinstance(response_content, list):
        # 处理多模态响应
        text_parts = []
        for item in response_content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
        content_str = " ".join(text_parts).strip()
    else:
        content_str = str(response_content).strip()
    
    # 移除可能的 Markdown 代码块标记
    if content_str.startswith("```json"):
        content_str = content_str[7:]
    if content_str.startswith("```"):
        content_str = content_str[3:]
    if content_str.endswith("```"):
        content_str = content_str[:-3]
    content_str = content_str.strip()
    
    # 解析 JSON
    try:
        syntax_map = json.loads(content_str)
    except json.JSONDecodeError:
        # 如果解析失败，返回默认结构
        syntax_map = {
            "patterns_found": {
                "classes": [],
                "decorators": [],
                "async_patterns": {
                    "async_def": 0,
                    "await_calls": 0,
                    "async_with": 0,
                    "async_generators": 0
                },
                "python_specific": {
                    "list_comprehensions": 0,
                    "dict_comprehensions": 0,
                    "generator_expressions": 0,
                    "lambda_functions": 0,
                    "kwargs_usage": 0,
                    "duck_typing": "none"
                },
                "ts_equivalent_suggestions": {}
            }
        }
    
    return SyntaxAnalyzeOutput(syntax_map=syntax_map)
