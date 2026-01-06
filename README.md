# 数据库表结构导出工具

## 简介
这是一个 Python 工具，旨在从 Kingbase (人大金仓) 或 PostgreSQL 数据库中提取表结构信息（包括表名、列名、数据类型、注释等），并自动生成格式优美的 Word 格式数据库设计文档。程序提供了图形用户界面 (GUI)，操作简单直观。

## 功能特性
- 支持 Kingbase 和 PostgreSQL 数据库。
- 导出内容包含：表名、表注释、列名、数据类型、长度、是否为空、默认值、主键信息及列注释。
- 提供图形化配置界面。
- 支持一键打包为 Windows 可执行文件 (.exe)。

## 环境要求
- Windows 操作系统 (推荐)
- Python 3.8 或更高版本
- 目标数据库 (Kingbase 或 PostgreSQL) 可访问

## 安装与配置

### 1. 安装依赖
在项目根目录下打开终端或命令提示符，运行以下命令安装所需 Python 库：
```bash
pip install -r requirements.txt
```

### 2. 配置文件 (可选)
程序支持通过 `.env` 文件预加载数据库配置。
1. 将项目根目录下的 `.env.example` 文件复制一份，并重命名为 `.env`。
2. 使用文本编辑器打开 `.env` 文件，填入默认的数据库连接信息：
   ```ini
   DB_HOST=127.0.0.1
   DB_PORT=54321
   DB_NAME=your_database_name
   DB_USER=your_username
   DB_PASSWORD=your_password
   OUTPUT_FILE=database_schema.docx
   ```
   *注意：你也可以直接在 GUI 界面中填写这些信息。*

## 使用说明

### 方式一：源码运行 (推荐开发使用)
运行 `src/gui.py` 启动程序：
```bash
python src/gui.py
```
启动后，在界面中确认或修改数据库配置，点击“开始导出 Word”按钮即可。完成后，Word 文档将生成在指定的输出路径。

### 方式二：打包为 EXE (推荐分发使用)
如果你需要将工具分发给未安装 Python 环境的用户，可以使用项目自带的脚本将其打包为 EXE 文件。
1. 在项目根目录下双击运行 `build_exe.bat` 脚本。
2. 等待脚本执行完毕。
3. 打包生成的可执行文件 `KingbaseToWord.exe` 将位于 `dist` 文件夹中。
4. 双击 `dist/KingbaseToWord.exe` 即可直接运行。

## 常见问题
- **连接失败**：请检查数据库地址、端口、用户名和密码是否正确，以及防火墙是否允许连接。
- **导出报错**：请确保当前用户对目标数据库拥有读取权限 (SELECT)。
