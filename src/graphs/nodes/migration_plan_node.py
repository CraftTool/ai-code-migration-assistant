"""
⑥ 迁移计划节点

基于 4 路并行分析结果，使用 LLM 制定迁移计划。
"""
import json
import os
from jinja2 import Template

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_dev_sdk import LLMClient
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import MigrationPlanInput, MigrationPlanOutput


def migration_plan_node(
    state: MigrationPlanInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> MigrationPlanOutput:
    """
    title: 迁移计划制定
    desc: 基于 4 路分析结果，使用 LLM 制定完整的迁移计划，包括转换顺序和风险评估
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
        syntax_map_json=json.dumps(state.syntax_map, indent=2, ensure_ascii=False),
        dep_map_json=json.dumps(state.dep_map, indent=2, ensure_ascii=False),
        test_strategy_json=json.dumps(state.test_strategy, indent=2, ensure_ascii=False),
        type_map_json=json.dumps(state.type_map, indent=2, ensure_ascii=False)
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
        temperature=llm_config.get("temperature", 0.2),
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
        migration_plan = json.loads(content_str)
    except json.JSONDecodeError:
        migration_plan = {
            "conversion_order": [],
            "dependency_installation": {
                "npm_packages": [],
                "dev_packages": [],
                "config_files": []
            },
            "manual_handling": [],
            "risk_assessment": {
                "overall_risk": "medium",
                "high_risk_files": [],
                "key_challenges": [],
                "recommendations": []
            }
        }
    
    return MigrationPlanOutput(migration_plan=migration_plan)
