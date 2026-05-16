"""
⑤ 类型推断节点

使用 LLM 推断类型并生成 TypeScript 类型定义。
"""
import json
import os
from jinja2 import Template

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_dev_sdk import LLMClient
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import TypeInferInput, TypeInferOutput


def type_infer_node(
    state: TypeInferInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> TypeInferOutput:
    """
    title: 类型推断
    desc: 使用 LLM 推断 Python 类型并生成 TypeScript 类型定义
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
        text_parts = []
        for item in response_content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
        content_str = " ".join(text_parts).strip()
    else:
        content_str = str(response_content).strip()
    
    # 移除 Markdown 标记
    if content_str.startswith("```json"):
        content_str = content_str[7:]
    if content_str.startswith("```"):
        content_str = content_str[3:]
    if content_str.endswith("```"):
        content_str = content_str[:-3]
    content_str = content_str.strip()
    
    # 解析 JSON
    try:
        type_map = json.loads(content_str)
    except json.JSONDecodeError:
        type_map = {
            "type_map": {
                "interfaces": [],
                "type_aliases": [],
                "generics": [],
                "enum_candidates": [],
                "inference_issues": []
            }
        }
    
    return TypeInferOutput(type_map=type_map)
