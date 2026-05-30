"""
共享 LLM 初始化模块

所有章节统一通过此模块获取 LLM 实例，确保配置一致。
使用方式：
    from shared import get_llm
    llm = get_llm()
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# 加载项目根目录的 .env 文件
_project_root = Path(__file__).resolve().parent.parent
_env_file = _project_root / ".env"
if _env_file.exists():
    load_dotenv(_env_file)


def get_llm(**kwargs) -> ChatOpenAI:
    """
    获取 LLM 实例。

    默认使用 gpt-4o-mini，可通过环境变量 OPENAI_MODEL 覆盖。
    额外的 kwargs 会传递给 ChatOpenAI 构造函数。

    Returns:
        ChatOpenAI: 初始化好的 LLM 实例
    """
    api_base = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
    model = os.getenv("OPENAI_API_MODEL", "gpt-4o-mini")
    
    # 智谱 AI 特殊处理
    if "open.bigmodel.cn" in api_base:
        model = os.getenv("OPENAI_API_MODEL", "glm-4")
    
    return ChatOpenAI(
        model=model,
        base_url=api_base,
        api_key=os.getenv("OPENAI_API_KEY"),
        **kwargs
    )


def get_llm_with_tools(tools: list, **kwargs) -> ChatOpenAI:
    """
    获取绑定了工具的 LLM 实例。

    Args:
        tools: 要绑定到 LLM 的工具列表
        **kwargs: 传递给 ChatOpenAI 的额外参数

    Returns:
        ChatOpenAI: 绑定了工具的 LLM 实例
    """
    llm = get_llm(**kwargs)
    return llm.bind_tools(tools)


if __name__ == "__main__":
    """测试当前环境配置是否正常"""
    print("=== 测试环境配置 ===")
    
    # 测试环境变量
    print(f"OPENAI_API_KEY: {'已设置' if os.getenv('OPENAI_API_KEY') else '未设置'}")
    print(f"OPENAI_API_BASE: {os.getenv('OPENAI_API_BASE', '默认: https://api.openai.com/v1')}")
    print(f"OPENAI_API_MODEL: {os.getenv('OPENAI_API_MODEL', '默认: gpt-4o-mini')}")
    
    try:
        # 测试 LLM 初始化
        print("\n正在初始化 LLM...")
        llm = get_llm()
        print("LLM 初始化成功")
        
        # 测试模型调用
        print("正在调用模型...")
        response = llm.invoke("你好，请用一句话介绍你自己")
        print(f"模型响应: {response.content}")
        
        print("\n=== 测试完成 ===")
        
    except Exception as e:
        print(f"错误: {e}")
        print("\n请检查：")
        print("1. .env 文件是否存在且配置正确")
        print("2. API Key 是否有效")
        print("3. 网络连接是否正常")
        print("4. 端点地址是否正确")
        print("5. 模型名称是否匹配（智谱 AI 可能需要 glm-4）")
