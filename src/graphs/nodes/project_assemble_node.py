"""
⑩ 项目组装节点

组装完整的 TypeScript 项目结构。
"""
import json
from typing import Any, Dict, List

from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import ProjectAssembleInput, ProjectAssembleOutput


def _generate_package_json(dep_map: Dict[str, Any], project_name: str) -> str:
    """
    生成 package.json
    """
    npm_packages = dep_map.get("npm_packages", [])
    
    # 分离 dependencies 和 devDependencies
    dependencies: Dict[str, str] = {}
    dev_dependencies: Dict[str, str] = {}
    
    # 常见的运行时依赖
    runtime_packages = {
        "express", "zod", "typeorm", "reflect-metadata", "pg",
        "cors", "helmet", "swagger-ui-express", "date-fns", "lodash",
        "axios"
    }
    
    # 常见的开发依赖
    dev_packages = {
        "typescript", "vitest", "ts-node-dev", "eslint",
        "@types/express", "@types/node", "@types/cors", "@types/lodash",
        "@typescript-eslint/parser"
    }
    
    for pkg in npm_packages:
        pkg_name = pkg.split("@")[0] if "@" in pkg else pkg
        version = "^5.3.0" if pkg_name == "typescript" else "^1.0.0"
        
        if pkg_name in runtime_packages:
            dependencies[pkg_name] = version
        elif pkg_name in dev_packages or pkg_name.startswith("@types/"):
            dev_dependencies[pkg_name] = version
        else:
            # 默认作为运行时依赖
            dependencies[pkg_name] = version
    
    package_json = {
        "name": project_name.replace("_", "-").lower(),
        "version": "1.0.0",
        "scripts": {
            "dev": "ts-node-dev src/index.ts",
            "build": "tsc",
            "start": "node dist/index.js",
            "test": "vitest run",
            "test:watch": "vitest",
            "lint": "eslint src/",
            "typecheck": "tsc --noEmit"
        },
        "dependencies": dependencies,
        "devDependencies": dev_dependencies
    }
    
    return json.dumps(package_json, indent=2)


def _generate_tsconfig_json() -> str:
    """
    生成 tsconfig.json
    """
    tsconfig = {
        "compilerOptions": {
            "target": "ES2022",
            "module": "commonjs",
            "lib": ["ES2022"],
            "outDir": "./dist",
            "rootDir": "./src",
            "strict": True,
            "esModuleInterop": True,
            "experimentalDecorators": True,
            "emitDecoratorMetadata": True,
            "skipLibCheck": True,
            "forceConsistentCasingInFileNames": True,
            "resolveJsonModule": True,
            "declaration": True,
            "declarationMap": True,
            "sourceMap": True
        },
        "include": ["src/**/*"],
        "exclude": ["node_modules", "dist", "tests"]
    }
    
    return json.dumps(tsconfig, indent=2)


def _generate_eslintrc() -> str:
    """
    生成 .eslintrc.json
    """
    eslintrc = {
        "env": {
            "node": True,
            "es2022": True
        },
        "extends": [
            "eslint:recommended",
            "plugin:@typescript-eslint/recommended"
        ],
        "parser": "@typescript-eslint/parser",
        "parserOptions": {
            "ecmaVersion": 2022,
            "sourceType": "module"
        },
        "plugins": [
            "@typescript-eslint"
        ],
        "rules": {}
    }
    
    return json.dumps(eslintrc, indent=2)


def _organize_project_structure(converted_files: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    组织项目结构
    """
    project_structure: Dict[str, Any] = {
        "src": {},
        "tests": {},
        "config_files": {}
    }
    
    for file_info in converted_files:
        file_path = file_info.get("ts_path", "")
        code = file_info.get("converted_code", "")
        
        # 组织到 src 目录
        if "test" not in file_path.lower():
            parts = file_path.split("/")
            if len(parts) > 1:
                # 创建目录结构
                current = project_structure["src"]
                for part in parts[:-1]:
                    if part not in current:
                        current[part] = {}
                    current = current[part]
                current[parts[-1]] = code
            else:
                project_structure["src"][file_path] = code
        else:
            # 测试文件
            project_structure["tests"][file_path] = code
    
    return project_structure


def project_assemble_node(
    state: ProjectAssembleInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ProjectAssembleOutput:
    """
    title: 项目组装
    desc: 组装完整的 TypeScript 项目，生成配置文件和目录结构
    """
    ctx = runtime.context
    
    # 从迁移计划中获取项目名称
    project_name = state.migration_plan.get("project_name", "ts_project")
    
    # 生成配置文件
    package_json = _generate_package_json(state.dep_map, project_name)
    tsconfig_json = _generate_tsconfig_json()
    eslintrc = _generate_eslintrc()
    
    # 组织项目结构
    project_structure = _organize_project_structure(state.converted_files)
    
    # 组装完整项目
    ts_project = {
        "name": project_name,
        "config_files": {
            "package.json": package_json,
            "tsconfig.json": tsconfig_json,
            ".eslintrc.json": eslintrc
        },
        "structure": project_structure,
        "converted_files": state.converted_files,
        "dependency_installation": state.migration_plan.get("dependency_installation", {})
    }
    
    return ProjectAssembleOutput(ts_project=ts_project)
