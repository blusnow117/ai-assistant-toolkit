#!/usr/bin/env python3
"""
AI Assistant Toolkit - 自动化任务
自动执行重复性任务
"""

import os
import json
import time
import shutil
import argparse
from datetime import datetime, timedelta
from pathlib import Path
import subprocess

class Automation:
    """自动化任务管理器"""

    def __init__(self, config_dir='~/.ai-toolkit/automation'):
        self.config_dir = Path(config_dir).expanduser()
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.config_file = self.config_dir / 'tasks.json'
        self.log_file = self.config_dir / 'automation.log'
        self.load_tasks()

    def load_tasks(self):
        """加载任务配置"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                self.tasks = json.load(f)
        else:
            self.tasks = {}

    def save_tasks(self):
        """保存任务配置"""
        with open(self.config_file, 'w') as f:
            json.dump(self.tasks, f, indent=2)

    def log(self, message):
        """记录日志"""
        timestamp = datetime.now().isoformat()
        log_message = f"[{timestamp}] {message}\n"
        with open(self.log_file, 'a') as f:
            f.write(log_message)
        print(log_message.strip())

    def backup(self, source, destination, schedule='daily'):
        """创建备份任务"""
        task_id = f"backup_{datetime.now().strftime('%Y%m%d%H%M%S')}"

        task = {
            'id': task_id,
            'type': 'backup',
            'source': os.path.abspath(source),
            'destination': os.path.abspath(destination),
            'schedule': schedule,
            'created': datetime.now().isoformat(),
            'last_run': None,
            'next_run': self._calculate_next_run(schedule)
        }

        self.tasks[task_id] = task
        self.save_tasks()

        self.log(f"✅ 创建备份任务: {task_id}")
        self.log(f"   源: {task['source']}")
        self.log(f"   目标: {task['destination']}")
        self.log(f"   计划: {schedule}")

        return task_id

    def execute_backup(self, task_id):
        """执行备份任务"""
        if task_id not in self.tasks:
            print(f"❌ 任务不存在: {task_id}")
            return False

        task = self.tasks[task_id]
        self.log(f"🔄 开始备份: {task_id}")

        try:
            source = task['source']
            destination = task['destination']
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = os.path.join(destination, f"backup_{timestamp}")

            if os.path.isdir(source):
                shutil.copytree(source, backup_path)
            else:
                os.makedirs(destination, exist_ok=True)
                shutil.copy2(source, backup_path)

            task['last_run'] = datetime.now().isoformat()
            task['next_run'] = self._calculate_next_run(task['schedule'])
            self.save_tasks()

            self.log(f"✅ 备份完成: {backup_path}")
            return True

        except Exception as e:
            self.log(f"❌ 备份失败: {e}")
            return False

    def monitor(self, directory, action='log', patterns=['*']):
        """文件监控"""
        self.log(f"👀 开始监控目录: {directory}")
        self.log(f"   动作: {action}")
        self.log(f"   模式: {patterns}")
        self.log(f"   按 Ctrl+C 停止")

        # 记录初始文件列表
        seen_files = set()
        for pattern in patterns:
            for file in Path(directory).glob(pattern):
                seen_files.add(file)

        try:
            while True:
                time.sleep(1)  # 每秒检查一次

                current_files = set()
                for pattern in patterns:
                    for file in Path(directory).glob(pattern):
                        current_files.add(file)

                # 检测新文件
                new_files = current_files - seen_files
                if new_files:
                    for file in new_files:
                        self.log(f"📄 新文件: {file}")
                        if action == 'log':
                            pass  # 已记录日志
                        elif action == 'backup':
                            backup_dir = self.config_dir / 'monitored'
                            shutil.copy2(file, backup_dir / file.name)

                # 检测删除的文件
                deleted_files = seen_files - current_files
                if deleted_files:
                    for file in deleted_files:
                        self.log(f"🗑️ 文件删除: {file}")

                seen_files = current_files

        except KeyboardInterrupt:
            self.log("⏹️ 停止监控")

    def generate_report(self, data_source, template, output):
        """生成报告"""
        self.log(f"📊 生成报告: {output}")

        # 读取数据
        with open(data_source, 'r', encoding='utf-8') as f:
            if data_source.endswith('.json'):
                data = json.load(f)
            else:
                data = f.read()

        # 简单的报告生成（实际应用可以使用模板引擎）
        report = f"""# 自动生成报告

生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 数据源
{data_source}

## 内容
{json.dumps(data, ensure_ascii=False, indent=2) if isinstance(data, (dict, list)) else data}
"""

        with open(output, 'w', encoding='utf-8') as f:
            f.write(report)

        self.log(f"✅ 报告已生成: {output}")
        return output

    def run_command(self, command, schedule='once'):
        """运行命令"""
        task_id = f"cmd_{datetime.now().strftime('%Y%m%d%H%M%S')}"

        task = {
            'id': task_id,
            'type': 'command',
            'command': command,
            'schedule': schedule,
            'created': datetime.now().isoformat(),
            'last_run': None
        }

        self.tasks[task_id] = task

        self.log(f"🔄 执行命令: {command}")

        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True)

            task['last_run'] = datetime.now().isoformat()
            task['output'] = result.stdout
            task['error'] = result.stderr
            task['return_code'] = result.returncode

            self.save_tasks()

            self.log(f"✅ 命令完成 (返回码: {result.returncode})")
            if result.stdout:
                print(result.stdout)
            if result.stderr:
                print(result.stderr)

            return result.returncode == 0

        except Exception as e:
            self.log(f"❌ 命令执行失败: {e}")
            return False

    def list_tasks(self):
        """列出所有任务"""
        print("\n📋 任务列表:\n")

        if not self.tasks:
            print("  无任务")
            return

        for task_id, task in self.tasks.items():
            print(f"  {task_id}:")
            print(f"    类型: {task['type']}")
            print(f"    创建: {task['created']}")
            print(f"    最后运行: {task.get('last_run', '从未运行')}")
            print()

    def _calculate_next_run(self, schedule):
        """计算下次运行时间"""
        now = datetime.now()

        if schedule == 'hourly':
            return (now + timedelta(hours=1)).isoformat()
        elif schedule == 'daily':
            return (now + timedelta(days=1)).isoformat()
        elif schedule == 'weekly':
            return (now + timedelta(weeks=1)).isoformat()
        else:
            return None


def main():
    parser = argparse.ArgumentParser(description='自动化任务管理器')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    # backup
    backup = subparsers.add_parser('backup', help='创建备份任务')
    backup.add_argument('source', help='源目录/文件')
    backup.add_argument('destination', help='目标目录')
    backup.add_argument('--schedule', '-s', default='daily',
                        choices=['hourly', 'daily', 'weekly'],
                        help='执行计划')

    # monitor
    monitor = subparsers.add_parser('monitor', help='文件监控')
    monitor.add_argument('directory', help='监控目录')
    monitor.add_argument('--action', '-a', default='log',
                        choices=['log', 'backup'],
                        help='动作')
    monitor.add_argument('--pattern', '-p', action='append', default=['*'],
                        help='文件模式')

    # report
    report = subparsers.add_parser('report', help='生成报告')
    report.add_argument('data', help='数据源文件')
    report.add_argument('template', help='模板文件')
    report.add_argument('output', help='输出文件')

    # run
    run = subparsers.add_parser('run', help='运行命令')
    run.add_argument('command', help='要执行的命令')

    # list
    subparsers.add_parser('list', help='列出所有任务')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    automation = Automation()

    if args.command == 'backup':
        automation.backup(args.source, args.destination, args.schedule)
    elif args.command == 'monitor':
        automation.monitor(args.directory, args.action, args.pattern)
    elif args.command == 'report':
        automation.generate_report(args.data, args.template, args.output)
    elif args.command == 'run':
        automation.run_command(args.command)
    elif args.command == 'list':
        automation.list_tasks()


if __name__ == '__main__':
    main()
