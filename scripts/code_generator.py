#!/usr/bin/env python3
"""
AI Assistant Toolkit - 代码生成器
"""

import os
import json
import argparse
from datetime import datetime

class CodeGenerator:
    """代码生成器"""

    TEMPLATES = {
        'api': {
            'name': 'REST API',
            'files': {
                'app.py': '''"""Flask REST API模板"""
from flask import Flask, jsonify, request

app = Flask(__name__)

@app.route('/{name}', methods=['GET'])
def get_{name}():
    return jsonify({{"data": []}})

@app.route('/{name}', methods=['POST'])
def create_{name}():
    data = request.json
    return jsonify({{"id": 1, **data}}), 201

@app.route('/<int:id>', methods=['GET'])
def get_{name}_by_id(id):
    return jsonify({{"id": id}})

@app.route('/<int:id>', methods=['PUT'])
def update_{name}(id):
    return jsonify({{"id": id}})

@app.route('/<int:id>', methods=['DELETE'])
def delete_{name}(id):
    return "", 204

if __name__ == '__main__':
    app.run(debug=True)
''',
                'requirements.txt': '''flask==2.3.0
flask-cors==4.0.0
''',
                'README.md': '''# {name} API

REST API服务

## 运行

```bash
pip install -r requirements.txt
python app.py
```

## API端点

| 方法 | 端点 | 描述 |
|------|------|------|
| GET | /{name} | 获取列表 |
| POST | /{name} | 创建 |
| GET | /<id> | 获取详情 |
| PUT | /<id> | 更新 |
| DELETE | /<id> | 删除 |
'''
            }
        },
        'cli': {
            'name': 'CLI工具',
            'files': {
                '{name}.py': '''#!/usr/bin/env python3
"""CLI工具模板"""
import argparse
import sys

def main():
    parser = argparse.ArgumentParser(description='{name}工具')
    parser.add_argument('--version', action='version', version='%(prog)s 1.0.0')
    parser.add_argument('command', nargs='*', help='子命令')
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    print(f"执行: {{' '.join(args.command)}}")

if __name__ == '__main__':
    main()
''',
                'setup.py': '''from setuptools import setup, find_packages

setup(
    name='{name}',
    version='1.0.0',
    py_modules=['{name}'],
    entry_points={{
        'console_scripts': [
            '{name}={name}:main',
        ],
    }},
)
'''
            }
        },
        'web': {
            'name': 'Web应用',
            'files': {
                'index.html': '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{name}</title>
    <style>
        body {{ font-family: system-ui, sans-serif; margin: 0; padding: 20px; }}
        .container {{ max-width: 800px; margin: 0 auto; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{name}</h1>
        <p>欢迎使用{name}!</p>
    </div>
</body>
</html>
''',
                'app.js': '''// 应用逻辑
console.log('{name} 已启动');

function init() {{
    console.log('初始化完成');
}}

document.addEventListener('DOMContentLoaded', init);
''',
                'style.css': '''* {{
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}}

body {{
    font-family: system-ui, sans-serif;
    line-height: 1.6;
}}

.container {{
    max-width: 800px;
    margin: 0 auto;
    padding: 20px;
}}
'''
            }
        },
        'test': {
            'name': '测试用例',
            'files': {
                'test_{name}.py': '''"""测试用例"""
import unittest

class Test{name(unittest.TestCase):
    def setUp(self):
        """测试前准备"""
        self.app = {name.capitalize()}()

    def test_example(self):
        """示例测试"""
        result = self.app.process()
        self.assertIsNotNone(result)

if __name__ == '__main__':
    unittest.main()
''',
                'conftest.py': '''"""pytest配置"""
import pytest

@pytest.fixture
def app():
    from app import app
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client
'''
            }
        }
    }

    def __init__(self, output_dir='./output'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def generate(self, template_type, name, **options):
        """生成代码"""
        if template_type not in self.TEMPLATES:
            print(f"❌ 不支持的模板类型: {template_type}")
            print(f"支持的类型: {', '.join(self.TEMPLATES.keys())}")
            return False

        template = self.TEMPLATES[template_type]
        project_dir = os.path.join(self.output_dir, name)
        os.makedirs(project_dir, exist_ok=True)

        print(f"📦 生成 {template['name']}: {name}")
        print(f"   输出目录: {project_dir}")

        files_generated = []

        for filename, content in template['files'].items():
            # 替换占位符
            filename = filename.replace('{name}', name)
            content = content.replace('{name}', name)

            filepath = os.path.join(project_dir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)

            files_generated.append(filename)
            print(f"   ✅ {filename}")

        # 生成元数据
        metadata = {
            'template': template_type,
            'name': name,
            'created': datetime.now().isoformat(),
            'files': files_generated
        }

        with open(os.path.join(project_dir, '.metadata.json'), 'w') as f:
            json.dump(metadata, f, indent=2)

        print(f"\n🎉 完成! 生成了 {len(files_generated)} 个文件")
        return True

    def list_templates(self):
        """列出所有模板"""
        print("\n📋 可用的代码模板:\n")
        for key, template in self.TEMPLATES.items():
            print(f"  {key:15} - {template['name']}")
        print()


def main():
    parser = argparse.ArgumentParser(description='AI代码生成器')
    parser.add_argument('--type', '-t', choices=['api', 'cli', 'web', 'test'],
                        default='api', help='代码类型')
    parser.add_argument('--name', '-n', required=True, help='项目名称')
    parser.add_argument('--output', '-o', default='./output', help='输出目录')
    parser.add_argument('--list', '-l', action='store_true', help='列出所有模板')

    args = parser.parse_args()

    if args.list:
        CodeGenerator().list_templates()
        return

    generator = CodeGenerator(args.output)
    generator.generate(args.type, args.name)


if __name__ == '__main__':
    main()
