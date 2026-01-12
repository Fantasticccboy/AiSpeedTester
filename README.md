# AI 模型响应速度测试工具

一个用于测试和对比多个 AI 模型响应速度的桌面应用程序，支持 TTFT（首字耗时）和总耗时的测量，并提供可视化分析功能。

## 功能特性

- **多平台支持**：支持 OpenAI、豆包等多个 AI 平台的模型测试
- **实时测速**：实时显示首字耗时（TTFT）和总响应时间
- **批量测试**：可同时勾选多个模型进行批量测试
- **数据持久化**：使用 SQLite 数据库存储测试记录
- **可视化分析**：生成模型性能对比图表
- **模型管理**：灵活添加和管理 AI 模型配置
- **平台管理**：自定义平台 API 地址和适配器类型

## 项目结构

```
ai_speed_tester/
├── main.py                # 程序入口
├── core/                  # 核心功能模块
│   ├── __init__.py
│   ├── database.py        # 数据库连接与 SQLAlchemy 配置
│   ├── models.py          # 数据库表模型定义
│   ├── adapters.py        # 平台适配器逻辑
│   └── engine.py          # 测试引擎与工作线程
├── ui/                    # 用户界面模块
│   ├── __init__.py
│   ├── main_window.py     # 主界面逻辑
│   └── widgets/           # 自定义 UI 组件
│       ├── chart_view.py      # 图表展示
│       ├── log_viewer.py      # 日志查看器
│       ├── log_list_view.py   # 日志列表
│       ├── model_mgr.py       # 模型管理
│       └── platform_mgr.py    # 平台管理
├── utils/                 # 工具函数
│   └── helpers.py         # 辅助函数
└── requirements.txt       # 项目依赖
```

## 安装步骤

### 环境要求

- Python 3.10 或更高版本
- Windows / macOS / Linux

### 安装依赖

1. 克隆项目到本地：
```bash
git clone https://github.com/Fantasticccboy/AiSpeedTester.git
cd AiSpeedTester
```

2. 创建虚拟环境（推荐）：
```bash
python -m venv .venv
```

3. 激活虚拟环境：

**Windows:**
```bash
.venv\Scripts\activate
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

4. 安装依赖包：
```bash
pip install -r ai_speed_tester/requirements.txt
```

注意：如果遇到 PyQt6 导入错误，可以使用 PyQt5 代替：
```bash
pip install PyQt5
```

## 使用方法

### 启动程序

```bash
cd ai_speed_tester
python main.py
```

### 基本操作

1. **配置平台**：点击"平台管理"按钮，添加 AI 平台的 API 地址和认证信息
2. **添加模型**：点击"模型管理"按钮，添加要测试的 AI 模型
3. **设置参数**：在顶部输入 Role 和 Prompt
4. **执行测试**：勾选要测试的模型，点击"执行勾选的模型"按钮
5. **查看结果**：点击"查看结果"按钮查看详细的响应内容
6. **性能分析**：通过图表功能对比不同模型的性能

## 技术栈

- **GUI 框架**：PyQt5 / PyQt6
- **数据库**：SQLite + SQLAlchemy
- **HTTP 客户端**：httpx
- **数据可视化**：matplotlib
- **并发处理**：QThread

## 核心功能说明

### TTFT（Time To First Token）

TTFT 是指从发送请求到收到第一个 token 的时间，是衡量 AI 模型响应速度的重要指标。

### 数据库模型

- **Platform**：存储平台配置信息（API 地址、适配器类型等）
- **AIModel**：存储模型信息（名称、所属平台、价格等）
- **TestLog**：存储测试记录（TTFT、总耗时、Token 数量、成本等）

### 平台适配器

项目采用适配器模式，支持扩展不同的 AI 平台：
- `OpenAIAdapter`：OpenAI 兼容平台
- `DoubaoAdapter`：豆包平台

## 配置说明

### 添加平台

1. 点击"平台管理"
2. 填写平台名称和 API 地址
3. 选择适配器类型
4. 填写 API Key（如需要）

### 添加模型

1. 点击"模型管理"
2. 选择所属平台
3. 输入模型名称（如：gpt-4、claude-3 等）
4. 设置价格（可选，用于成本计算）

## 注意事项

- 数据库文件 `ai_test.db` 会在首次运行时自动创建
- 测试记录会持久化保存，可随时查看历史数据
- API Key 等敏感信息存储在本地数据库中，请妥善保管
- 建议定期备份数据库文件

## 开发计划

- [ ] 支持更多 AI 平台
- [ ] 导出测试报告（PDF/Excel）
- [ ] 自动化测试调度
- [ ] 性能趋势分析
- [ ] 多语言支持

## 贡献指南

欢迎提交 Issue 和 Pull Request！

## 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 作者

Fantasticccboy

## 致谢

感谢所有为本项目做出贡献的开发者

## 联系方式

- Email: 1982143380@qq.com
- GitHub: https://github.com/Fantasticccboy/AiSpeedTester
