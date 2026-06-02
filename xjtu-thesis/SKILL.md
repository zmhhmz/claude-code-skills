---
name: xjtu-thesis
description: 西安交通大学论文写作助手，处理 LaTeX 格式、图表插入、参考文献管理、编译问题等
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# 西安交通大学论文写作助手

## 论文基本信息

- **模板**: XJTU-thesis 自定义文档类
- **编译引擎**: XeLaTeX（中文支持）
- **编译命令**: `latexmk main.tex` 或 `xelatex main.tex`
- **参考文献**: BibLaTeX + GB/T 7714-2015
- **项目路径**: `/Users/zhouminghao/Desktop/毕业大论文`

## 文档结构（固定顺序，不可更改）

```
main.tex
├── \thesistitles          % 题名页（自动生成）
├── \thesiscommittes       % 答辩委员会（自动生成）
├── \thesisabstract        % 摘要（编辑 Main_Miscellaneous/abstract_*.tex）
├── \thesistableofcontens  % 目录（自动生成）
├── \thesisglossarylist    % 符号表（可选，编辑 Main_Miscellaneous/glossary.tex）
├── \thesisbody{...}       % 正文（编辑 Main_Spine/ 下的章节文件）
├── \thesisacknowledegment % 致谢
├── \thesisbibliography    % 参考文献
├── \thesisappendix{...}   % 附录
├── \thesisachivements     % 科研成果
├── \thesisdecision        % 答辩决议
├── \thesisreviewers{#1}{#2} % 评阅人名单
└── \thesisdeclarations    % 原创性声明（自动生成）
```

## 常用 LaTeX 模式

### 插入图片
```latex
\begin{figure}[H]
    \centering
    \includegraphics[height=6cm]{Figures/filename.pdf}
    \caption{图片标题}
    \label{fig:label}
\end{figure}
```

### 插入子图（使用 subcaption 包）
```latex
\begin{figure}[H]
    \begin{subfigure}[b]{0.49\linewidth}
        \centering
        \includegraphics{...}
        \subcaption{子图1标题}
    \end{subfigure}
    \begin{subfigure}[b]{0.49\linewidth}
        \centering
        \includegraphics{...}
        \subcaption{子图2标题}
    \end{subfigure}
    \caption{总标题}
\end{figure}
```

### 插入表格（必须使用 tabularx，全宽）
```latex
\begin{table}[H]
    \begin{tabularx}{\textwidth}{X Y Z}  % X=左对齐, Y=居中, Z=右对齐
        表头1 & 表头2 & 表头3 \\
        内容1 & 内容2 & 内容3 \\
    \end{tabularx}
\end{table}
```

### 长表格（使用 xltabular）
```latex
\begin{table}[H]
    \begin{xltabular}{\textwidth}{X Y Z}
        % 内容
    \end{xltabular}
\end{table}
```

### 数学公式
- **微分符号**: 使用 `\diff{}`（正体 d，正确间距）
- **粗体数学**: 使用 `\mathbf{}`
- **单位**: 使用 `\SI{#1}{#2}` from siunitx
- **矩阵**: 使用 `bmatrix` 环境

### 引用文献
- **行内引用**: `\parencite{key}`
- **角标引用**: `\cite{key}`
- **脚注引用**: `\footfullcite{key}`

文献条目添加到 `References/reference.bib`

### 符号表定义
在 `Main_Miscellaneous/glossary.tex` 中：
```latex
\newglossaryentry{symbol}{
  name=$I$,
  description={电流，单位：安培}
}
```
使用：`\gls{symbol}`

### 算法
```latex
\begin{algorithm}[H]
    \caption{算法名称}
    \label{alg:label}
    \begin{algorithmic}[1]
        \Require 输入
        \Ensure 输出
        \State ...
    \end{algorithmic}
\end{algorithm}
```

## 添加新章节

编辑 `main.tex` 中的 `\thesisbody{}` 命令：
```latex
\thesisbody{
    Main_Spine/c1,
    Main_Spine/c2,
    Main_Spine/c3  % 添加新章节
}
```
章节文件命名：`c1.tex`, `c2.tex`, `c3.tex` 等

## 编译和清理

### 完整编译
```bash
latexmk main.tex
```

### 清理临时文件
```bash
latexmk -c
# 或
./clear.sh      # macOS/Linux
# clear.bat     # Windows
```

### 手动编译步骤
```bash
xelatex main.tex
xelatex main.tex
biber main
makeglossaries main
xelatex main.tex
```

## 常见问题解决

### 编译失败
1. 检查是否使用 XeLaTeX 引擎
2. 确认中文字体（macOS 自动使用 Songti SC 和 STHeiti）
3. 使用 `--shell-escape` 选项

### 表格问题
- 所有表格必须使用 `tabularx` 或 `xltabular`
- 确保总宽度为 `\textwidth`

### 图片问题
- 图片放在 `Figures/` 目录
- 推荐使用 PDF 格式（矢量图）
- 高度建议 6cm 以内

### 参考文献问题
- 检查 `reference.bib` 格式
- 运行 `biber main` 处理参考文献
- 使用 GB/T 7714-2015 格式

## 字体设置

- **macOS**: Songti SC（宋体）、STHeiti（黑体）- 自动
- **Windows**: 需要 SimSun、SimHei 字体
- **备用字体**: 将 `.ttf` 文件放在 `Materials/Fonts/`

## 文档类选项

```latex
\documentclass[
    doctor,              % 博士（硕士用 master）
    academic,            % 学术型（专业型用 professional）
    % english,           % 英文正文
    % blind,             % 盲审模式
]{XJTU-thesis}
```

## 重要注意事项

1. **章节文件命名**: 必须是 `c1.tex`, `c2.tex` 等
2. **盲审模式**: 使用 `blind` 选项时，需手动修改 `achievement.tex` 格式
3. **英文翻译**: 参考 `Materials/Requirements/2025/01 中英文题名页示例/英文标准翻译/`
4. **不要修改** `XJTU-thesis.cls` 除非必要
