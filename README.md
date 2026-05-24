<p align="center">
  <a href="https://github.com/gitstq/MarkPilot-CLI"><img src="https://img.shields.io/badge/MarkPilot--CLI-v1.0.0-blue?style=for-the-badge" alt="Version"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.8%2B-green?style=flat-square&logo=python&logoColor=white" alt="Python Version"></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-yellow?style=flat-square" alt="License"></a>
  <a href="https://github.com/gitstq/MarkPilot-CLI/actions"><img src="https://img.shields.io/badge/Tests-111%20passed-success?style=flat-square" alt="Tests"></a>
  <a href="https://pypi.org/project/markpilot-cli/"><img src="https://img.shields.io/badge/PyPI-markpilot--cli-blue?style=flat-square&logo=pypi&logoColor=white" alt="PyPI"></a>
</p>

<h1 align="center">🦞 MarkPilot-CLI</h1>

<p align="center">
  <strong>轻量级终端 AI Markdown 智能处理引擎</strong>
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> |
  <a href="#繁體中文">繁體中文</a> |
  <a href="#english">English</a>
</p>

---

<a id="简体中文"></a>

# 🦞 MarkPilot-CLI

> 轻量级终端 AI Markdown 智能处理引擎 —— 让 Markdown 处理变得简单、高效、智能。

## 🎉 项目介绍

MarkPilot-CLI 是一款面向开发者和技术写作者的命令行 Markdown 处理工具。它将 **智能分析、格式转换、批量处理、文档增强、模板生成、本地预览** 六大核心能力集于一身，旨在成为你终端里最得力的 Markdown 助手。

**解决的痛点：**
- Markdown 文档缺乏结构化分析，难以快速评估文档质量
- 格式转换工具分散，缺少一个统一的终端解决方案
- 批量处理 Markdown 文件时效率低下，缺乏并行能力
- 文档格式不规范（标题层级混乱、缺少目录等），手动修复耗时
- 常用文档模板（README、CHANGELOG 等）每次都要从零开始写

**差异化亮点：**
- **零依赖启动** —— 仅需 Python 3.8+ 和三个轻量库，安装即用
- **智能 SEO 评分** —— 自动评估 Markdown 文档的搜索引擎友好度
- **多线程批量处理** —— 充分利用多核 CPU，大规模文档处理快人一步
- **GFM 完整支持** —— 表格、任务列表、删除线等 GitHub 风格语法全兼容
- **Rich 美化输出** —— 终端输出色彩丰富、结构清晰，告别枯燥的纯文本

## ✨ 核心特性

- 🔍 **智能分析** —— 结构解析、字数统计、**SEO 评分**、断链检测，全方位掌握文档健康状态
- 🔄 **格式转换** —— 支持 **MD → HTML / Text / JSON** 以及 **HTML → MD**，完整覆盖 GFM 语法
- ⚡ **批量处理** —— **多线程并行**执行、递归目录扫描、实时进度条，大规模文档处理毫不费力
- 🛠️ **文档增强** —— 自动生成 **TOC 目录**、标题规范化、格式修复、Front Matter 管理
- 📋 **模板系统** —— 内置 **README / CHANGELOG / CONTRIBUTING** 等常用模板，一键生成规范文档
- 🌐 **本地预览** —— 内置 HTTP 服务器，浏览器实时预览 Markdown 渲染效果

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- pip（Python 包管理器）

### 安装

**从 PyPI 安装（推荐）：**

```bash
pip install markpilot-cli
```

**从源码安装：**

```bash
git clone https://github.com/gitstq/MarkPilot-CLI.git
cd MarkPilot-CLI
pip install -e .
```

### 验证安装

```bash
markpilot --help
```

看到帮助信息输出即表示安装成功！

## 📖 详细使用指南

### `analyze` —— Markdown 智能分析

对 Markdown 文档进行深度分析，输出结构解析、字数统计、SEO 评分和断链检测结果。

```bash
# 分析单个文件
markpilot analyze README.md

# 分析并输出 JSON 格式
markpilot analyze doc.md --format json

# 分析并保存报告
markpilot analyze doc.md -o report.json
```

**分析内容包括：**
- 文档结构树（标题层级关系）
- 字数 / 词数 / 段落数 / 链接数统计
- SEO 评分（标题规范、元数据完整性、链接有效性）
- 断链检测（自动识别无效链接）

### `convert` —— 格式转换

支持多种格式之间的互相转换，完整兼容 GitHub Flavored Markdown 语法。

```bash
# Markdown 转 HTML
markpilot convert doc.md -f html -o output.html

# Markdown 转 JSON（结构化数据）
markpilot convert doc.md -f json

# Markdown 转纯文本
markpilot convert doc.md -f text -o output.txt

# HTML 转 Markdown
markpilot convert page.html -f md -o output.md
```

**支持的格式：** `html`、`text`、`json`、`md`

### `batch` —— 批量处理

对指定目录下的 Markdown 文件进行批量操作，支持递归扫描和多线程并行。

```bash
# 批量分析目录下所有 Markdown 文件
markpilot batch ./docs -a analyze

# 批量转换为 HTML
markpilot batch ./posts -a convert -f html

# 指定线程数
markpilot batch ./docs -a analyze --workers 8

# 递归扫描子目录
markpilot batch ./content -a analyze --recursive
```

### `enhance` —— 文档增强

自动优化 Markdown 文档的结构和格式，提升文档质量。

```bash
# 自动生成目录（TOC）
markpilot enhance README.md --toc

# 修复格式问题
markpilot enhance doc.md --fix-formatting

# 标题规范化（统一层级风格）
markpilot enhance doc.md --normalize-headings

# 添加 Front Matter
markpilot enhance doc.md --front-matter title="My Doc" date=2024-01-01

# 组合使用多项增强功能
markpilot enhance README.md --toc --fix-formatting --normalize-headings
```

### `template` —— 模板系统

基于内置模板快速生成常用文档。

```bash
# 生成标准 README 模板
markpilot template readme-standard

# 生成 CHANGELOG 模板
markpilot template changelog

# 生成贡献指南模板
markpilot template contributing

# 列出所有可用模板
markpilot template --list
```

### `serve` —— 本地预览服务器

启动本地 HTTP 服务器，在浏览器中实时预览 Markdown 渲染效果。

```bash
# 启动预览服务器（默认端口 8080）
markpilot serve ./docs

# 指定端口
markpilot serve ./docs --port 3000

# 指定监听地址
markpilot serve ./docs --host 0.0.0.0 --port 8080
```

启动后，在浏览器中打开 `http://localhost:8080` 即可预览。

## 💡 设计思路与迭代规划

### 设计理念

MarkPilot-CLI 遵循 **"简单即力量"** 的设计哲学：

- **单一职责** —— 每个子命令专注于一项核心能力，组合使用灵活自如
- **管道友好** —— 输出格式支持 JSON/Text，方便与其他命令行工具串联
- **渐进增强** —— 核心功能零配置即用，高级选项按需开启
- **开发者体验优先** —— Rich 美化输出、进度条、错误提示，让终端操作不再枯燥

### 技术选型

| 技术 | 选型原因 |
|------|----------|
| **Click** | 成熟的 Python CLI 框架，装饰器风格简洁优雅，支持嵌套命令组 |
| **Rich** | 终端美化的事实标准，支持表格、进度条、语法高亮、Markdown 渲染 |
| **PyYAML** | 轻量级 YAML 解析库，用于配置文件和 Front Matter 处理 |

### 后续计划

- [ ] **AI 智能写作辅助** —— 集成 LLM，提供智能续写、摘要生成、翻译等功能
- [ ] **插件系统** —— 支持第三方扩展，自定义分析规则和转换器
- [ ] **配置文件** —— 通过 `.markpilot.yaml` 自定义默认行为和偏好设置
- [ ] **CI/CD 集成** —— 提供 GitHub Action，在 PR 中自动检查 Markdown 质量
- [ ] **更多输出格式** —— 支持 PDF、DOCX 等格式的导出

## 📦 安装与部署指南

### 系统要求

- **操作系统：** Windows / macOS / Linux
- **Python：** 3.8 及以上版本
- **依赖库：** Click >= 7.0, Rich >= 10.0, PyYAML >= 5.0

### 安装方式

**方式一：pip 安装（推荐）**

```bash
pip install markpilot-cli
```

**方式二：从源码安装**

```bash
git clone https://github.com/gitstq/MarkPilot-CLI.git
cd MarkPilot-CLI
pip install -e .
```

**方式三：使用 pipx（隔离环境安装）**

```bash
pipx install markpilot-cli
```

### 开发环境搭建

```bash
# 克隆仓库
git clone https://github.com/gitstq/MarkPilot-CLI.git
cd MarkPilot-CLI

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 运行测试并生成覆盖率报告
pytest --cov=markpilot --cov-report=html
```

## 🤝 贡献指南

我们欢迎并感谢所有形式的贡献！无论是提交 Bug、改进文档，还是贡献代码。

### 贡献流程

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feature/your-feature-name`
3. 提交更改：`git commit -m "feat: add your feature description"`
4. 推送分支：`git push origin feature/your-feature-name`
5. 提交 **Pull Request**

### 提交规范

本项目遵循 **Angular 提交规范**：

- `feat:` 新功能
- `fix:` Bug 修复
- `docs:` 文档更新
- `test:` 测试相关
- `refactor:` 代码重构
- `chore:` 构建/工具链变更

### 代码规范

- 遵循 PEP 8 编码规范
- 编写单元测试，确保测试通过
- 保持代码简洁，添加必要的注释

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2024 LobsterDev

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">LobsterDev</a>
</p>

---

<a id="繁體中文"></a>

# 🦞 MarkPilot-CLI

> 輕量級終端 AI Markdown 智慧處理引擎 —— 讓 Markdown 處理變得簡單、高效、智慧。

## 🎉 專案介紹

MarkPilot-CLI 是一款面向開發者和技術寫作者的命令列 Markdown 處理工具。它將 **智慧分析、格式轉換、批次處理、文件增強、模板生成、本地預覽** 六大核心能力集於一身，旨在成為你終端裡最得力的 Markdown 助手。

**解決的痛點：**
- Markdown 文件缺乏結構化分析，難以快速評估文件品質
- 格式轉換工具分散，缺少一個統一的終端解決方案
- 批次處理 Markdown 檔案時效率低下，缺乏平行處理能力
- 文件格式不規範（標題層級混亂、缺少目錄等），手動修復耗時
- 常用文件模板（README、CHANGELOG 等）每次都要從零開始寫

**差異化亮點：**
- **零依賴啟動** —— 僅需 Python 3.8+ 和三個輕量函式庫，安裝即用
- **智慧 SEO 評分** —— 自動評估 Markdown 文件的搜尋引擎友善度
- **多執行緒批次處理** —— 充分利用多核心 CPU，大規模文件處理快人一步
- **GFM 完整支援** —— 表格、任務清單、刪除線等 GitHub 風格語法全相容
- **Rich 美化輸出** —— 終端輸出色彩豐富、結構清晰，告別枯燥的純文字

## ✨ 核心特性

- 🔍 **智慧分析** —— 結構解析、字數統計、**SEO 評分**、斷鏈檢測，全方位掌握文件健康狀態
- 🔄 **格式轉換** —— 支援 **MD → HTML / Text / JSON** 以及 **HTML → MD**，完整覆蓋 GFM 語法
- ⚡ **批次處理** —— **多執行緒平行**執行、遞迴目錄掃描、即時進度條，大規模文件處理毫不費力
- 🛠️ **文件增強** —— 自動生成 **TOC 目錄**、標題規範化、格式修復、Front Matter 管理
- 📋 **模板系統** —— 內建 **README / CHANGELOG / CONTRIBUTING** 等常用模板，一鍵生成規範文件
- 🌐 **本地預覽** —— 內建 HTTP 伺服器，瀏覽器即時預覽 Markdown 渲染效果

## 🚀 快速開始

### 環境要求

- Python 3.8 或更高版本
- pip（Python 套件管理器）

### 安裝

**從 PyPI 安裝（推薦）：**

```bash
pip install markpilot-cli
```

**從原始碼安裝：**

```bash
git clone https://github.com/gitstq/MarkPilot-CLI.git
cd MarkPilot-CLI
pip install -e .
```

### 驗證安裝

```bash
markpilot --help
```

看到說明資訊輸出即表示安裝成功！

## 📖 詳細使用指南

### `analyze` —— Markdown 智慧分析

對 Markdown 文件進行深度分析，輸出結構解析、字數統計、SEO 評分和斷鏈檢測結果。

```bash
# 分析單一檔案
markpilot analyze README.md

# 分析並輸出 JSON 格式
markpilot analyze doc.md --format json

# 分析並儲存報告
markpilot analyze doc.md -o report.json
```

**分析內容包括：**
- 文件結構樹（標題層級關係）
- 字數 / 詞數 / 段落數 / 連結數統計
- SEO 評分（標題規範、詮釋資料完整性、連結有效性）
- 斷鏈檢測（自動識別無效連結）

### `convert` —— 格式轉換

支援多種格式之間的互相轉換，完整相容 GitHub Flavored Markdown 語法。

```bash
# Markdown 轉 HTML
markpilot convert doc.md -f html -o output.html

# Markdown 轉 JSON（結構化資料）
markpilot convert doc.md -f json

# Markdown 轉純文字
markpilot convert doc.md -f text -o output.txt

# HTML 轉 Markdown
markpilot convert page.html -f md -o output.md
```

**支援的格式：** `html`、`text`、`json`、`md`

### `batch` —— 批次處理

對指定目錄下的 Markdown 檔案進行批次操作，支援遞迴掃描和多執行緒平行處理。

```bash
# 批次分析目錄下所有 Markdown 檔案
markpilot batch ./docs -a analyze

# 批次轉換為 HTML
markpilot batch ./posts -a convert -f html

# 指定執行緒數
markpilot batch ./docs -a analyze --workers 8

# 遞迴掃描子目錄
markpilot batch ./content -a analyze --recursive
```

### `enhance` —— 文件增強

自動優化 Markdown 文件的結構和格式，提升文件品質。

```bash
# 自動生成目錄（TOC）
markpilot enhance README.md --toc

# 修復格式問題
markpilot enhance doc.md --fix-formatting

# 標題規範化（統一層級風格）
markpilot enhance doc.md --normalize-headings

# 新增 Front Matter
markpilot enhance doc.md --front-matter title="My Doc" date=2024-01-01

# 組合使用多項增強功能
markpilot enhance README.md --toc --fix-formatting --normalize-headings
```

### `template` —— 模板系統

基於內建模板快速生成常用文件。

```bash
# 生成標準 README 模板
markpilot template readme-standard

# 生成 CHANGELOG 模板
markpilot template changelog

# 生成貢獻指南模板
markpilot template contributing

# 列出所有可用模板
markpilot template --list
```

### `serve` —— 本地預覽伺服器

啟動本地 HTTP 伺服器，在瀏覽器中即時預覽 Markdown 渲染效果。

```bash
# 啟動預覽伺服器（預設連接埠 8080）
markpilot serve ./docs

# 指定連接埠
markpilot serve ./docs --port 3000

# 指定監聽位址
markpilot serve ./docs --host 0.0.0.0 --port 8080
```

啟動後，在瀏覽器中開啟 `http://localhost:8080` 即可預覽。

## 💡 設計思路與迭代規劃

### 設計理念

MarkPilot-CLI 遵循 **「簡單即力量」** 的設計哲學：

- **單一職責** —— 每個子命令專注於一項核心能力，組合使用靈活自如
- **管道友善** —— 輸出格式支援 JSON/Text，方便與其他命令列工具串聯
- **漸進增強** —— 核心功能零設定即用，進階選項按需開啟
- **開發者體驗優先** —— Rich 美化輸出、進度條、錯誤提示，讓終端操作不再枯燥

### 技術選型

| 技術 | 選型原因 |
|------|----------|
| **Click** | 成熟的 Python CLI 框架，裝飾器風格簡潔優雅，支援巢狀命令群組 |
| **Rich** | 終端美化的事實標準，支援表格、進度條、語法高亮、Markdown 渲染 |
| **PyYAML** | 輕量級 YAML 解析函式庫，用於設定檔和 Front Matter 處理 |

### 後續計畫

- [ ] **AI 智慧寫作輔助** —— 整合 LLM，提供智慧續寫、摘要生成、翻譯等功能
- [ ] **外掛系統** —— 支援第三方擴充，自訂分析規則和轉換器
- [ ] **設定檔** —— 透過 `.markpilot.yaml` 自訂預設行為和偏好設定
- [ ] **CI/CD 整合** —— 提供 GitHub Action，在 PR 中自動檢查 Markdown 品質
- [ ] **更多輸出格式** —— 支援 PDF、DOCX 等格式的匯出

## 📦 安裝與部署指南

### 系統需求

- **作業系統：** Windows / macOS / Linux
- **Python：** 3.8 及以上版本
- **依賴函式庫：** Click >= 7.0, Rich >= 10.0, PyYAML >= 5.0

### 安裝方式

**方式一：pip 安裝（推薦）**

```bash
pip install markpilot-cli
```

**方式二：從原始碼安裝**

```bash
git clone https://github.com/gitstq/MarkPilot-CLI.git
cd MarkPilot-CLI
pip install -e .
```

**方式三：使用 pipx（隔離環境安裝）**

```bash
pipx install markpilot-cli
```

### 開發環境搭建

```bash
# 複製倉庫
git clone https://github.com/gitstq/MarkPilot-CLI.git
cd MarkPilot-CLI

# 安裝開發依賴
pip install -e ".[dev]"

# 執行測試
pytest

# 執行測試並生成覆蓋率報告
pytest --cov=markpilot --cov-report=html
```

## 🤝 貢獻指南

我們歡迎並感謝所有形式的貢獻！無論是提交 Bug、改進文件，還是貢獻程式碼。

### 貢獻流程

1. **Fork** 本倉庫
2. 建立特性分支：`git checkout -b feature/your-feature-name`
3. 提交變更：`git commit -m "feat: add your feature description"`
4. 推送分支：`git push origin feature/your-feature-name`
5. 提交 **Pull Request**

### 提交規範

本專案遵循 **Angular 提交規範**：

- `feat:` 新功能
- `fix:` Bug 修復
- `docs:` 文件更新
- `test:` 測試相關
- `refactor:` 程式碼重構
- `chore:` 建構/工具鏈變更

### 程式碼規範

- 遵循 PEP 8 編碼規範
- 撰寫單元測試，確保測試通過
- 保持程式碼簡潔，新增必要的註解

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

```
MIT License

Copyright (c) 2024 LobsterDev

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">LobsterDev</a>
</p>

---

<a id="english"></a>

# 🦞 MarkPilot-CLI

> A lightweight terminal AI Markdown intelligent processing engine — making Markdown handling simple, efficient, and smart.

## 🎉 About

MarkPilot-CLI is a command-line Markdown processing tool designed for developers and technical writers. It integrates six core capabilities — **intelligent analysis, format conversion, batch processing, document enhancement, template generation, and local preview** — into a single, powerful CLI tool that serves as your ultimate Markdown assistant in the terminal.

**Problems We Solve:**
- Markdown documents lack structured analysis, making it hard to quickly assess document quality
- Format conversion tools are scattered, with no unified terminal solution available
- Batch processing Markdown files is inefficient and lacks parallel execution
- Document formatting is inconsistent (messy heading hierarchy, missing TOC, etc.), and manual fixes are time-consuming
- Common document templates (README, CHANGELOG, etc.) have to be written from scratch every time

**What Makes Us Different:**
- **Zero-config startup** — Only requires Python 3.8+ and three lightweight libraries, ready to use after installation
- **Intelligent SEO scoring** — Automatically evaluates how search-engine-friendly your Markdown documents are
- **Multi-threaded batch processing** — Leverages multi-core CPUs for faster large-scale document processing
- **Full GFM support** — Complete compatibility with GitHub Flavored Markdown syntax including tables, task lists, and strikethrough
- **Rich beautiful output** — Colorful, well-structured terminal output powered by Rich,告别 dull plain text

## ✨ Core Features

- 🔍 **Intelligent Analysis** — Structure parsing, word count, **SEO scoring**, and broken link detection for a comprehensive view of document health
- 🔄 **Format Conversion** — Supports **MD → HTML / Text / JSON** and **HTML → MD** with full GFM syntax coverage
- ⚡ **Batch Processing** — **Multi-threaded parallel** execution, recursive directory scanning, and real-time progress bars for effortless large-scale processing
- 🛠️ **Document Enhancement** — Auto-generate **TOC**, normalize headings, fix formatting issues, and manage Front Matter
- 📋 **Template System** — Built-in **README / CHANGELOG / CONTRIBUTING** templates for one-click generation of standard documents
- 🌐 **Local Preview** — Built-in HTTP server for real-time Markdown rendering preview in your browser

## 🚀 Quick Start

### Requirements

- Python 3.8 or higher
- pip (Python package manager)

### Installation

**Install from PyPI (recommended):**

```bash
pip install markpilot-cli
```

**Install from source:**

```bash
git clone https://github.com/gitstq/MarkPilot-CLI.git
cd MarkPilot-CLI
pip install -e .
```

### Verify Installation

```bash
markpilot --help
```

If you see the help message, the installation was successful!

## 📖 Detailed Usage Guide

### `analyze` — Markdown Intelligent Analysis

Perform deep analysis on Markdown documents, outputting structure parsing, word count, SEO scoring, and broken link detection results.

```bash
# Analyze a single file
markpilot analyze README.md

# Analyze and output in JSON format
markpilot analyze doc.md --format json

# Analyze and save report
markpilot analyze doc.md -o report.json
```

**Analysis includes:**
- Document structure tree (heading hierarchy)
- Word count / character count / paragraph count / link count
- SEO score (heading conventions, metadata completeness, link validity)
- Broken link detection (automatically identifies invalid links)

### `convert` — Format Conversion

Convert between multiple formats with full GitHub Flavored Markdown syntax support.

```bash
# Markdown to HTML
markpilot convert doc.md -f html -o output.html

# Markdown to JSON (structured data)
markpilot convert doc.md -f json

# Markdown to plain text
markpilot convert doc.md -f text -o output.txt

# HTML to Markdown
markpilot convert page.html -f md -o output.md
```

**Supported formats:** `html`, `text`, `json`, `md`

### `batch` — Batch Processing

Perform batch operations on Markdown files in a specified directory, with recursive scanning and multi-threaded parallel execution.

```bash
# Batch analyze all Markdown files in a directory
markpilot batch ./docs -a analyze

# Batch convert to HTML
markpilot batch ./posts -a convert -f html

# Specify number of worker threads
markpilot batch ./docs -a analyze --workers 8

# Recursively scan subdirectories
markpilot batch ./content -a analyze --recursive
```

### `enhance` — Document Enhancement

Automatically optimize the structure and formatting of Markdown documents to improve quality.

```bash
# Auto-generate Table of Contents (TOC)
markpilot enhance README.md --toc

# Fix formatting issues
markpilot enhance doc.md --fix-formatting

# Normalize headings (unified hierarchy style)
markpilot enhance doc.md --normalize-headings

# Add Front Matter
markpilot enhance doc.md --front-matter title="My Doc" date=2024-01-01

# Combine multiple enhancements
markpilot enhance README.md --toc --fix-formatting --normalize-headings
```

### `template` — Template System

Quickly generate common documents using built-in templates.

```bash
# Generate standard README template
markpilot template readme-standard

# Generate CHANGELOG template
markpilot template changelog

# Generate contributing guide template
markpilot template contributing

# List all available templates
markpilot template --list
```

### `serve` — Local Preview Server

Start a local HTTP server to preview Markdown rendering in your browser in real time.

```bash
# Start preview server (default port 8080)
markpilot serve ./docs

# Specify port
markpilot serve ./docs --port 3000

# Specify listening address
markpilot serve ./docs --host 0.0.0.0 --port 8080
```

After starting, open `http://localhost:8080` in your browser to preview.

## 💡 Design Philosophy & Roadmap

### Design Philosophy

MarkPilot-CLI follows the philosophy of **"Simplicity is Power"**:

- **Single Responsibility** — Each subcommand focuses on one core capability; combine them freely
- **Pipeline Friendly** — Output formats support JSON/Text for easy chaining with other CLI tools
- **Progressive Enhancement** — Core features work out of the box; advanced options available on demand
- **Developer Experience First** — Rich beautiful output, progress bars, and error messages make terminal operations enjoyable

### Tech Stack

| Technology | Why We Chose It |
|------------|----------------|
| **Click** | Mature Python CLI framework with elegant decorator syntax and nested command groups |
| **Rich** | The de facto standard for terminal beautification — tables, progress bars, syntax highlighting, Markdown rendering |
| **PyYAML** | Lightweight YAML parsing library for configuration files and Front Matter handling |

### Roadmap

- [ ] **AI Writing Assistant** — Integrate LLM for intelligent continuation, summary generation, and translation
- [ ] **Plugin System** — Support third-party extensions with custom analysis rules and converters
- [ ] **Configuration File** — Customize default behavior and preferences via `.markpilot.yaml`
- [ ] **CI/CD Integration** — GitHub Action for automatic Markdown quality checks in PRs
- [ ] **More Output Formats** — Support for PDF, DOCX, and other export formats

## 📦 Installation & Deployment Guide

### System Requirements

- **OS:** Windows / macOS / Linux
- **Python:** 3.8+
- **Dependencies:** Click >= 7.0, Rich >= 10.0, PyYAML >= 5.0

### Installation Methods

**Method 1: pip install (recommended)**

```bash
pip install markpilot-cli
```

**Method 2: Install from source**

```bash
git clone https://github.com/gitstq/MarkPilot-CLI.git
cd MarkPilot-CLI
pip install -e .
```

**Method 3: Install with pipx (isolated environment)**

```bash
pipx install markpilot-cli
```

### Development Setup

```bash
# Clone the repository
git clone https://github.com/gitstq/MarkPilot-CLI.git
cd MarkPilot-CLI

# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage report
pytest --cov=markpilot --cov-report=html
```

## 🤝 Contributing

We welcome and appreciate contributions of all forms — whether it's reporting bugs, improving documentation, or contributing code.

### Contribution Workflow

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit your changes: `git commit -m "feat: add your feature description"`
4. Push the branch: `git push origin feature/your-feature-name`
5. Submit a **Pull Request**

### Commit Convention

This project follows the **Angular Commit Convention**:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `test:` Test-related changes
- `refactor:` Code refactoring
- `chore:` Build/toolchain changes

### Code Style

- Follow PEP 8 coding standards
- Write unit tests and ensure they pass
- Keep code clean with necessary comments

## 📄 License

This project is licensed under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2024 LobsterDev

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction...
```

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">LobsterDev</a>
</p>
