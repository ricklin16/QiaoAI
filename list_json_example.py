import json

# 定义一个列表
my_list = ["苹果", "香蕉", 3.14, 42, True, [1, 2, 3]]

# 1. 将列表保存为JSON文件
def save_list_to_json(lst, file_path):
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            # ensure_ascii=False 确保中文正常显示
            json.dump(lst, f, ensure_ascii=False, indent=2)
        print(f"列表已成功保存到 {file_path}")
    except Exception as e:
        print(f"保存文件出错：{e}")

# 2. 从JSON文件读取列表
def load_list_from_json(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lst = json.load(f)
        print(f"已从 {file_path} 读取列表")
        return lst
    except FileNotFoundError:
        print(f"错误：文件 {file_path} 不存在")
    except Exception as e:
        print(f"读取文件出错：{e}")
    return None

# 使用示例
save_list_to_json(my_list, "my_list.json")
new_list = load_list_from_json("my_list.json")

if new_list:
    print("读取到的列表：", new_list)
    print("类型验证：", isinstance(new_list, list))  # 确认是列表类型
