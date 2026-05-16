"""
⑪ 测试迁移节点

将 Python 测试代码迁移到 TypeScript。
"""
import json
import os
from jinja2 import Template
from typing import Any, Dict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_dev_sdk import LLMClient
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import TestMigrateInput, TestMigrateOutput


def test_migrate_node(
    state: TestMigrateInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> TestMigrateOutput:
    """
    title: 测试迁移
    desc: 使用 LLM 将 Python 测试代码迁移到 TypeScript (Vitest)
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
    
    # 提取测试文件
    test_files = {}
    
    # 从项目结构中查找测试文件
    project_structure = state.ts_project.get("structure", {})
    tests_dir = project_structure.get("tests", {})
    
    # 如果没有测试文件，返回空结果
    if not tests_dir:
        return TestMigrateOutput(test_files={})
    
    # 初始化 LLM 客户端
    client = LLMClient(ctx=ctx)
    
    # 遍历测试文件并转换
    for file_path, test_code in tests_dir.items():
        # 渲染用户提示词
        up_tpl = Template(up)
        user_prompt = up_tpl.render(
            test_code=test_code,
            test_strategy_json=json.dumps(state.test_strategy, indent=2, ensure_ascii=False),
            ts_project_json=json.dumps(state.ts_project, indent=2, ensure_ascii=False)
        )
        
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
        
        # 移除 Markdown 标记
        if converted_code.startswith("```typescript"):
            converted_code = converted_code[13:]
        if converted_code.startswith("```ts"):
            converted_code = converted_code[5:]
        if converted_code.startswith("```"):
            converted_code = converted_code[3:]
        if converted_code.endswith("```"):
            converted_code = converted_code[:-3]
        converted_code = converted_code.strip()
        
        test_files[file_path] = converted_code
    
    return TestMigrateOutput(test_files=test_files)
