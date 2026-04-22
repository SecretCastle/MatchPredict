#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一配置加载器
支持三层优先级: 环境变量 > config.yaml > 代码内默认值
"""

import os
import logging
from pathlib import Path
from typing import Any, Optional

import yaml

logger = logging.getLogger(__name__)

_CONFIG: Optional[dict] = None
_CONFIG_PATH = os.environ.get("APP_CONFIG", "config.yaml")

# 环境变量映射表: config路径 -> 环境变量名
_ENV_MAP = {
    "llm.gemini_api_key": "GEMINI_API_KEY",
    "llm.gemini_api_secret": "GEMINI_API_SECRET",
    "llm.gemini_model": "GEMINI_MODEL",
    "llm.base_url": "GEMINI_BASE_URL",
    "llm.timeout": "GEMINI_TIMEOUT",
    "llm.max_retries": "GEMINI_MAX_RETRIES",
    "database.host": "DB_HOST",
    "database.port": "DB_PORT",
    "database.name": "DB_NAME",
    "database.user": "DB_USER",
    "database.password": "DB_PASS",
    "flask.secret_key": "SECRET_KEY",
    "flask.session_cookie_samesite": "SESSION_COOKIE_SAMESITE",
    "flask.session_cookie_domain": "SESSION_COOKIE_DOMAIN",
    "flask.debug": "FLASK_DEBUG",
}


def _load_yaml() -> dict:
    """加载 YAML 配置文件"""
    path = Path(_CONFIG_PATH)
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    logger.info(f"配置文件 {path} 不存在，使用环境变量和默认值")
    return {}


def _get_config() -> dict:
    """获取已加载的配置（单例）"""
    global _CONFIG
    if _CONFIG is None:
        _CONFIG = _load_yaml()
    return _CONFIG


def reload_config():
    """强制重新加载配置"""
    global _CONFIG
    _CONFIG = None
    return _get_config()


def get(key: str, default: Any = None) -> Any:
    """
    按点号路径获取配置值。

    优先级: 环境变量 > config.yaml > default

    Args:
        key: 点号分隔的配置路径，如 "llm.gemini_api_key"
        default: 找不到时的默认值

    Returns:
        配置值
    """
    cfg = _get_config()

    # 第一优先级：环境变量
    env_key = _ENV_MAP.get(key)
    if env_key:
        env_val = os.environ.get(env_key)
        if env_val is not None:
            return env_val

    # 第二优先级：config.yaml（支持点号路径嵌套）
    keys = key.split(".")
    val = cfg
    for k in keys:
        if isinstance(val, dict):
            val = val.get(k)
        else:
            val = None
            break
    if val is not None:
        return val

    # 第三优先级：默认值
    return default


# ---- 便捷方法 ----

def get_llm_config() -> dict:
    """获取完整的 LLM 配置"""
    return {
        "api_key": get("llm.gemini_api_key"),
        "api_secret": get("llm.gemini_api_secret", ""),
        "model": get("llm.gemini_model", "gemini-2.5-flash-lite-preview-06-17"),
        "base_url": get("llm.base_url",
                        "https://generativelanguage.googleapis.com/v1beta/models"),
        "timeout": int(get("llm.timeout", 30)),
        "max_retries": int(get("llm.max_retries", 3)),
    }


def get_db_config() -> dict:
    """获取完整的数据库连接参数"""
    return {
        "host": get("database.host", "localhost"),
        "port": int(get("database.port", 5432)),
        "database": get("database.name", "postgres"),
        "user": get("database.user", "postgres"),
        "password": get("database.password", ""),
        "sslmode": get("database.sslmode", "prefer"),
    }


def get_flask_config() -> dict:
    """获取 Flask 配置"""
    return {
        "secret_key": get("flask.secret_key", "change-me-in-production"),
        "session_cookie_samesite": get("flask.session_cookie_samesite", "None"),
        "session_cookie_domain": get("flask.session_cookie_domain"),
        "debug": get("flask.debug", False),
    }
