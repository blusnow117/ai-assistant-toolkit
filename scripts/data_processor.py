#!/usr/bin/env python3
"""
AI Assistant Toolkit - 数据处理器
批量处理和转换数据
"""

import os
import json
import csv
import argparse
from pathlib import Path
import re

class DataProcessor:
    """数据处理器"""

    def __init__(self, output_dir='./output'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def csv_to_json(self, input_file, output_file=None):
        """CSV转JSON"""
        if not output_file:
            output_file = Path(input_file).stem + '.json'

        output_path = os.path.join(self.output_dir, output_file)

        data = []
        with open(input_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append(row)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"✅ CSV→JSON: {output_path}")
        print(f"   处理了 {len(data)} 条记录")
        return output_path

    def json_to_csv(self, input_file, output_file=None):
        """JSON转CSV"""
        if not output_file:
            output_file = Path(input_file).stem + '.csv'

        output_path = os.path.join(self.output_dir, output_file)

        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        if not data:
            print("❌ 数据为空")
            return

        # 确保数据是列表
        if isinstance(data, dict):
            data = [data]

        keys = data[0].keys()

        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(data)

        print(f"✅ JSON→CSV: {output_path}")
        print(f"   处理了 {len(data)} 条记录")
        return output_path

    def clean_data(self, input_file, output_file=None):
        """数据清洗"""
        if not output_file:
            output_file = 'cleaned_' + Path(input_file).name

        output_path = os.path.join(self.output_dir, output_file)

        # 读取数据
        if input_file.endswith('.csv'):
            with open(input_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                data = list(reader)
        elif input_file.endswith('.json'):
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, dict):
                    data = [data]
        else:
            print(f"❌ 不支持的文件格式: {input_file}")
            return

        cleaned = []
        for row in data:
            # 清洗规则
            cleaned_row = {}
            for key, value in row.items():
                # 去除空白字符
                if isinstance(value, str):
                    value = value.strip()
                    # 去除空值
                    if value:
                        cleaned_row[key] = value
                else:
                    if value is not None:
                        cleaned_row[key] = value

            if cleaned_row:  # 只保留非空行
                cleaned.append(cleaned_row)

        # 保存
        if output_file.endswith('.csv'):
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                if cleaned:
                    writer = csv.DictWriter(f, fieldnames=cleaned[0].keys())
                    writer.writeheader()
                    writer.writerows(cleaned)
        else:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(cleaned, f, ensure_ascii=False, indent=2)

        print(f"✅ 数据清洗完成: {output_path}")
        print(f"   原数据: {len(data)} 条")
        print(f"   清洗后: {len(cleaned)} 条")
        print(f"   移除: {len(data) - len(cleaned)} 条空数据")
        return output_path

    def batch_rename(self, pattern, replace, directory='.'):
        """批量重命名文件"""
        renamed = []
        for filename in os.listdir(directory):
            if re.search(pattern, filename):
                new_name = re.sub(pattern, replace, filename)
                old_path = os.path.join(directory, filename)
                new_path = os.path.join(directory, new_name)

                os.rename(old_path, new_path)
                renamed.append((filename, new_name))
                print(f"  {filename} → {new_name}")

        print(f"\n✅ 重命名完成: {len(renamed)} 个文件")
        return renamed

    def analyze(self, input_file):
        """数据分析"""
        # 读取数据
        if input_file.endswith('.csv'):
            with open(input_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                data = list(reader)
        elif input_file.endswith('.json'):
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, dict):
                    data = [data]
        else:
            print(f"❌ 不支持的文件格式: {input_file}")
            return

        print("\n📊 数据分析报告:\n")
        print(f"总记录数: {len(data)}")

        if data:
            print(f"字段数: {len(data[0])}")
            print(f"\n字段统计:")

            for key in data[0].keys():
                values = [row.get(key) for row in data if row.get(key)]
                unique_values = set(values)

                print(f"  {key}:")
                print(f"    - 非空值: {len(values)}/{len(data)}")
                print(f"    - 唯一值: {len(unique_values)}")


def main():
    parser = argparse.ArgumentParser(description='数据处理器')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    # csv2json
    csv2json = subparsers.add_parser('csv2json', help='CSV转JSON')
    csv2json.add_argument('input', help='输入CSV文件')
    csv2json.add_argument('--output', '-o', help='输出JSON文件')

    # json2csv
    json2csv = subparsers.add_parser('json2csv', help='JSON转CSV')
    json2csv.add_argument('input', help='输入JSON文件')
    json2csv.add_argument('--output', '-o', help='输出CSV文件')

    # clean
    clean = subparsers.add_parser('clean', help='数据清洗')
    clean.add_argument('input', help='输入文件')
    clean.add_argument('--output', '-o', help='输出文件')

    # rename
    rename = subparsers.add_parser('rename', help='批量重命名')
    rename.add_argument('pattern', help='匹配模式（正则表达式）')
    rename.add_argument('replace', help='替换字符串')
    rename.add_argument('--dir', '-d', default='.', help='目标目录')

    # analyze
    analyze = subparsers.add_parser('analyze', help='数据分析')
    analyze.add_argument('input', help='输入文件')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    processor = DataProcessor()

    if args.command == 'csv2json':
        processor.csv_to_json(args.input, args.output)
    elif args.command == 'json2csv':
        processor.json_to_csv(args.input, args.output)
    elif args.command == 'clean':
        processor.clean_data(args.input, args.output)
    elif args.command == 'rename':
        processor.batch_rename(args.pattern, args.replace, args.dir)
    elif args.command == 'analyze':
        processor.analyze(args.input)


if __name__ == '__main__':
    main()
