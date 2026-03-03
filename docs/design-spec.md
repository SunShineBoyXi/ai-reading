# AI 智慧阅读平台 · 设计规范 v1.0

> 设计方向：**书卷气 · 温暖专业 · 克制优雅**
> 一句话定义：像走进一间光线温暖的图书馆，安静但不冷淡，专业但不刻板。
> 更新日期：2026-02-27

---

## 一、设计参考案例

以下案例来自 Dribbble / Behance / Figma Community，是本规范的视觉灵感来源。

### 案例 1：Coursera Web Redesign（Behance）
- **链接**：https://www.behance.net/gallery/147453339/Coursera-Web-Redesign
- **设计亮点**：大量留白、清晰的信息层级、卡片式课程展示
- **配色**：白底 + 深蓝主色 + 绿色强调，极度克制
- **布局**：顶部导航 + 内容区网格卡片，间距宽松舒适
- **可借鉴**：卡片的呼吸感、标题层级处理、CTA 按钮的视觉权重

### 案例 2：Bookly - Book Tracking App（Dribbble）
- **链接**：https://dribbble.com/shots/20536498-Bookly-Book-Tracking-App
- **设计亮点**：温暖的米色调背景、书籍封面作为视觉焦点、圆润但不过度的圆角
- **配色**：奶油白 #FAF8F5 + 深棕 #3D2C2E + 暖橙强调
- **布局**：卡片式书架、进度条可视化、底部标签导航
- **可借鉴**：温暖色调的运用、阅读进度的可视化方式

### 案例 3：Educa - Learning Management Dashboard（Dribbble）
- **链接**：https://dribbble.com/shots/19942538-Educa-Learning-Management-Dashboard
- **设计亮点**：左侧深色侧边栏 + 浅色内容区的经典布局，数据卡片设计精致
- **配色**：深墨绿侧边栏 + 白色内容区 + 橙色数据高亮
- **布局**：侧边栏导航 + 顶部统计卡片 + 下方数据表格/图表
- **可借鉴**：侧边栏的配色层次、统计卡片的图标处理、表格的视觉优化

### 案例 4：Notion-style Knowledge Base（Figma Community）
- **链接**：https://www.figma.com/community/file/1170820228498823754
- **设计亮点**：极简主义、大量留白、文字排版优先、无多余装饰
- **配色**：纯白 + 极浅灰 + 单一强调色
- **布局**：侧边栏树形导航 + 宽幅内容区
- **可借鉴**：文字排版的层次感、留白的运用、简洁的交互反馈

### 案例 5：Duolingo Dashboard Concept（Behance）
- **链接**：https://www.behance.net/gallery/163847557/Duolingo-Dashboard-Concept
- **设计亮点**：活泼但不杂乱的教育风格、进度可视化、成就系统
- **配色**：白底 + 绿色主色 + 黄色/橙色辅助
- **布局**：顶部导航 + 左侧课程列表 + 右侧进度面板
- **可借鉴**：教育场景的趣味性表达、排行榜的设计方式

### 案例 6：Linear App Design System
- **链接**：https://linear.app
- **设计亮点**：工具类产品的标杆，极致的细节打磨、微妙的阴影和边框
- **配色**：深色/浅色双主题、紫色强调、中性灰阶丰富
- **布局**：紧凑但不拥挤的信息密度
- **可借鉴**：表格设计、按钮状态、过渡动画的克制

### 案例 7：即时设计 - 在线教育后台管理系统
- **链接**：https://js.design/community?category=detail&type=resource&id=62aa6c48c6e5be3778e2e21a
- **设计亮点**：中文教育场景、Element 风格深度定制、数据看板
- **配色**：蓝绿主色 + 暖灰背景 + 橙色警告
- **布局**：经典后台三栏布局
- **可借鉴**：中文排版的间距处理、Element Plus 组件的定制方式

---

## 二、配色方案

### 设计理念
墨绿 + 琥珀暖橙，灵感来自旧书页与图书馆。不用 Element Plus 默认蓝（#409EFF），不用 AI 味渐变紫蓝。

### 主色（墨绿 — 沉稳、专业、教育感）

| 色阶 | 色值 | 用途 |
|------|------|------|
| Primary Dark | `#1b4332` | 按钮 active、侧边栏深色 |
| Primary | `#2d6a4f` | 主按钮、链接、选中态、品牌色 |
| Primary Light | `#40916c` | 按钮 hover、次要强调 |
| Primary Lighter | `#edf5f0` | 选中行背景、浅色标签底色 |

### 强调色（琥珀暖橙 — 旧书页的温度）

| 色阶 | 色值 | 用途 |
|------|------|------|
| Accent | `#d4a373` | 排行榜高亮、徽章、重要提示 |
| Accent Light | `#e9c9a1` | 标签底色、装饰元素 |
| Accent Lighter | `#fdf4ea` | 卡片背景变体、温暖提示底色 |

### 语义色

| 语义 | 色值 | 浅底色 | 用途 |
|------|------|--------|------|
| Success | `#40916c` | `#e8f5ee` | 已完成、通过、在线 |
| Warning | `#e09f3e` | `#fdf3e2` | 待处理、注意 |
| Danger | `#c1121f` | `#fce8e9` | 删除、错误、离线 |
| Info | `#8a8d90` | `#f2f3f4` | 辅助信息、禁用态 |

### 中性色

| 名称 | 色值 | 用途 |
|------|------|------|
| 文字主色 | `#2b2d2e` | 标题、重要文字（不用纯黑 #000） |
| 文字常规 | `#555759` | 正文、表格内容 |
| 文字次要 | `#8a8d90` | 辅助说明、时间戳 |
| 占位符 | `#bbb9b5` | placeholder 文字 |
| 边框 | `#e8e2da` | 输入框边框、分割线 |
| 边框浅 | `#f0ebe5` | 卡片边框、表格边框 |
| 分割线 | `#f3efe9` | 区块内分割 |

### 背景色

| 名称 | 色值（学生端） | 色值（管理端） | 用途 |
|------|----------------|----------------|------|
| 页面背景 | `#faf8f5`（微暖米白） | `#f7f5f2`（微暖灰白） | body 背景 |
| 卡片/白底 | `#ffffff` | `#ffffff` | 卡片、弹窗、输入框 |
| 暖底色 | `#f5f0eb` | `#f3efe9` | 表头、标签底色 |
| 侧边栏 | — | `#1a2e23`（深墨绿） | 管理端侧边栏 |

---

## 三、字体系统

### 字体族
```css
--font-family: -apple-system, BlinkMacSystemFont, "PingFang SC",
  "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue",
  Helvetica, Arial, sans-serif;
```

### 字体层级

| 层级 | 大小 | 字重 | 行高 | 用途 |
|------|------|------|------|------|
| H1 页面大标题 | 22-24px | 700 | 1.3 | 页面标题（"数据概览"、"选择你的阅读伙伴"） |
| H2 模块标题 | 16-18px | 600 | 1.4 | 卡片标题、面板标题 |
| H3 小标题 | 15px | 600 | 1.5 | 表格列头、表单分组标题 |
| Body 正文 | 14px | 400 | 1.6 | 正文内容、表格数据 |
| Caption 辅助 | 12-13px | 400/500 | 1.5 | 时间戳、标签、辅助说明 |
| Stat 数据 | 26px | 700 | 1.2 | 统计数字 |

### 排版规则
- 中文段落行高不低于 1.6，英文/数字可 1.4
- 标题与正文之间至少 8px 间距
- 同级文字不要超过 2 种大小
- 数字用等宽或半等宽字体显示更整齐

---

## 四、间距系统

基准：**8px**

| Token | 值 | 用途 |
|-------|-----|------|
| `--space-xs` | 4px | 紧凑间距：标签内 padding、图标与文字间距 |
| `--space-sm` | 8px | 小间距：按钮组间距、列表项内 padding |
| `--space-md` | 12px | 中间距：表单项间距、卡片内元素间距 |
| `--space-lg` | 16px | 常规间距：卡片 padding、区块间距 |
| `--space-xl` | 20px | 宽松间距：面板 padding |
| `--space-2xl` | 24px | 大间距：页面内容 padding、弹窗 body |
| `--space-3xl` | 32px | 区块间距：页面顶部 padding |
| `--space-4xl` | 48px | 大区块：section 之间的间距 |

### 间距使用原则
- 相关元素间距小，无关元素间距大（亲密性原则）
- 卡片内 padding 统一用 `--space-xl`（20px）
- 页面级 padding 用 `--space-2xl`（24px）或 `--space-3xl`（32px）
- 表格行高保持 44-48px，不要太紧凑

---

## 五、圆角规范

| Token | 值 | 用途 |
|-------|-----|------|
| `--radius-xs` | 3px | 排名徽章、小标记 |
| `--radius-sm` | 4px | Tag 标签、分页按钮 |
| `--radius-md` | 6px | 按钮、输入框、表格容器 |
| `--radius-lg` | 10px | 卡片、面板、下拉菜单 |
| `--radius-xl` | 14px | 弹窗（Dialog）、大容器 |

### 圆角原则
- 不要所有元素都用同一个圆角值
- 越大的容器圆角越大，越小的元素圆角越小
- 禁止使用 `border-radius: 999px` 做胶囊按钮（AI 味太重）
- 头像用 `50%` 圆形是唯一例外

---

## 六、阴影规范

| Token | 值 | 用途 |
|-------|-----|------|
| `--shadow-sm` | `0 1px 2px rgba(43,45,46,0.04)` | 卡片默认态、微浮起 |
| `--shadow-md` | `0 4px 12px rgba(43,45,46,0.06)` | 下拉菜单、浮层 |
| `--shadow-lg` | `0 8px 24px rgba(43,45,46,0.09)` | 弹窗、登录卡片 |
| `--shadow-hover` | `0 6px 16px rgba(45,106,79,0.1)` | 卡片 hover 提升（带品牌色） |

### 阴影原则
- 阴影颜色用暖灰 `rgba(43,45,46,x)`，不用纯黑 `rgba(0,0,0,x)`
- hover 阴影带一点主色调（墨绿），增加品牌感
- 阴影层级：默认 sm → hover md → 弹窗 lg，逐级递增
- 不要给所有元素都加阴影，留白本身就是层次

---

## 七、动画与过渡

### 基础过渡
```css
--transition: 0.2s cubic-bezier(0.4, 0, 0.2, 1);       /* 常规交互 */
--transition-slow: 0.3s cubic-bezier(0.4, 0, 0.2, 1);   /* 页面切换、展开收起 */
```

### 动画规则
| 场景 | 时长 | 效果 |
|------|------|------|
| 按钮 hover | 200ms | 背景色渐变 + 微阴影提升 |
| 卡片 hover | 200ms | `translateY(-2px)` + 阴影加深 |
| 页面进入 | 250-300ms | `fadeIn` + `translateY(10px→0)` |
| 弹窗出现 | 300ms | `fadeIn` + `scale(0.95→1)` |
| 列表项出现 | 200ms | 逐项 `slideUp`，间隔 50ms |

### 禁止事项
- ❌ 超过 400ms 的动画（用户会觉得卡）
- ❌ `linear` 缓动（机械感太重）
- ❌ 旋转、翻转、弹跳等花哨效果
- ❌ 纯色彩变化的 hover（没有空间感）

---

## 八、组件风格规范

### 8.1 按钮

| 类型 | 样式 | 用途 |
|------|------|------|
| 主按钮 | 实心墨绿填充，hover 变浅 + 微阴影 | 主要操作：登录、保存、创建 |
| 次按钮 | 白底 + 浅边框，hover 变墨绿浅底 | 次要操作：取消、搜索 |
| 危险按钮 | 实心暗红 `#c1121f` | 删除操作 |
| 文字按钮 | 无背景无边框，hover 加底色 | 退出、返回、查看更多 |

```css
/* 按钮通用 */
border-radius: var(--radius-md);  /* 6px，不要胶囊形 */
font-weight: 500;
transition: all var(--transition);

/* 主按钮 hover */
box-shadow: 0 2px 8px rgba(45, 106, 79, 0.25);
```

### 8.2 卡片

```
┌─────────────────────────────────┐
│  padding: 20px                  │
│  border: 1px solid #f0ebe5      │
│  border-radius: 10px            │
│  shadow: --shadow-sm            │
│                                 │
│  hover:                         │
│    shadow: --shadow-md          │
│    translateY(-2px)             │
│    border-color: #40916c (可选) │
└─────────────────────────────────┘
```

- 卡片之间间距：16-20px
- 卡片内标题与内容间距：8-12px
- 有 header 的卡片：header 底部加 `1px solid var(--divider)` 分割

### 8.3 表格

| 部位 | 样式 |
|------|------|
| 表头 | 背景 `var(--bg)` 暖灰，字重 600，字号 13px |
| 表体 | 白底，字号 13px，颜色 `var(--text-regular)` |
| 行高 | 44-48px |
| hover 行 | 背景 `var(--primary-lighter)` 墨绿浅底 |
| 边框 | `var(--border-light)` 极浅，不要粗线 |
| 斑马纹 | 背景 `var(--bg)` 微暖灰 |

### 8.4 导航栏

**学生端（顶部导航）**：
- 高度 58px，白底 + 底部 1px 边框
- Logo 左侧，导航链接右侧
- 当前页：墨绿色文字 + 浅绿底色 `var(--primary-lighter)`
- hover：同上，过渡 200ms

**管理端（侧边栏）**：
- 宽度 220px，深墨绿背景 `#1a2e23`
- 菜单项高度 44px，圆角 6px
- 默认文字 `#a3b5ab`（灰绿）
- hover：`rgba(45,106,79,0.15)` 半透明墨绿底
- active：实心墨绿 `#2d6a4f` 底 + 白色文字

### 8.5 表单

| 元素 | 样式 |
|------|------|
| 输入框 | 圆角 6px，focus 时边框变墨绿 |
| 标签 | 字号 14px，字重 500，颜色 `var(--text-primary)` |
| 间距 | 表单项之间 20px |
| 错误提示 | 红色 `var(--danger)`，字号 12px |
| 弹窗表单 | header/footer 加分割线，body padding 24px |

### 8.6 对话界面（Chat）

| 元素 | 样式 |
|------|------|
| 用户气泡 | 墨绿底 + 白字，右对齐，圆角 `10px 10px 4px 10px` |
| AI 气泡 | 白底 + 浅边框，左对齐，圆角 `10px 10px 10px 4px` |
| 头像 | 36px 圆形，白底 + 浅边框 |
| 消息区背景 | `var(--bg)` 暖灰，与输入区形成层次 |
| 输入区 | 白底，顶部 1px 分割线 |
| 流式光标 | 琥珀色 `var(--accent)` 闪烁 |

### 8.7 登录页

- 居中单卡片，宽 380px
- 背景：页面底色 + 两个大圆形装饰（墨绿浅底 + 琥珀浅底），opacity 0.5-0.7
- 卡片：白底 + 大圆角 14px + 大阴影 `--shadow-lg`
- 品牌区：emoji 图标 + 标题 + 副标题，居中排列
- 登录按钮：全宽，高 42px，字间距 2px

---

## 九、现有代码问题分析与改进建议

### ✅ 做得好的地方

1. **已建立完整的 CSS 变量系统**：配色、间距、圆角、阴影都有 token，这是很好的基础
2. **配色方案有品味**：墨绿 + 琥珀暖橙的组合有书卷气，避开了 Element 默认蓝
3. **Element Plus 深度定制**：按钮、卡片、表格、弹窗都做了覆盖
4. **动画克制**：200-300ms 的 slideUp/fadeIn，没有花哨效果
5. **侧边栏设计**：深墨绿背景 + 半透明 hover + 实心 active，层次分明
6. **登录页**：几何装饰代替渐变背景，避免了 AI 味

### ⚠️ 需要改进的地方

#### 问题 1：学生端首页 agent-grid 卡片太单薄
- **现状**：5 个 agent 卡片只有 emoji + 名称 + 一句话描述，视觉重量不够
- **建议**：
  - 给每个 agent 卡片加一个浅色背景色块（每个不同色调），增加辨识度
  - 增加卡片高度，让 emoji 图标区域更大
  - 考虑加一个微妙的底部色条或左侧色条标识不同 agent

#### 问题 2：对话历史页（History）太素
- **现状**：就是一个 tab + 表格，没有任何视觉亮点
- **建议**：
  - 表格中的 chat_id 列对用户无意义，考虑隐藏或缩短显示
  - 增加对话预览（最后一条消息的摘要）
  - 空状态需要设计：加插画或引导文案
  - 每行加一个 hover 可见的"继续对话"按钮

#### 问题 3：管理端 Dashboard 统计卡片缺少趋势信息
- **现状**：4 个数字卡片只有 emoji + 数值 + 标签，信息密度低
- **建议**：
  - 增加环比/同比变化指标（如 ↑12%）
  - 加一个迷你趋势线（sparkline）或进度条
  - 统计卡片可以加微妙的左侧色条区分类别

#### 问题 4：表格页面（学生管理、阅读记录）工具栏视觉层级不清
- **现状**：搜索框、按钮、统计标签平铺在一行，没有视觉分组
- **建议**：
  - 工具栏加一个浅底色背景或放入卡片容器中
  - 统计标签（学生 XX、班级 XX）可以做成小卡片组，与操作按钮拉开距离
  - 搜索区域可以加筛选器（年级、班级下拉选择）

#### 问题 5：讨论卡片（学生端）信息层次不够
- **现状**：标题 + 描述 + 底部 meta，三行信息但视觉权重差不多
- **建议**：
  - 标题字号可以加大到 16px
  - 描述改为 2 行截断（`-webkit-line-clamp: 2`），不要单行
  - 底部 meta 区域加图标（人物图标 + 消息图标）
  - 不同模式（普通/辩论/故事）可以用左侧色条区分

#### 问题 6：Chat 页面引导表单太朴素
- **现状**：标准 Element Plus 表单，没有引导感
- **建议**：
  - 加一个步骤指示器或进度提示
  - 表单上方加 agent 的大图标 + 欢迎语
  - 表单区域加一个浅色背景卡片包裹
  - "开始对话"按钮可以更突出（加图标、加动画）

#### 问题 7：全局缺少空状态设计
- **现状**：大部分页面用 Element Plus 默认的 `el-empty`
- **建议**：
  - 自定义空状态插画（可以用 emoji 组合或简单 SVG）
  - 空状态文案要有引导性（"还没有阅读记录，去开始你的第一次阅读吧"）
  - 空状态加一个 CTA 按钮

#### 问题 8：缺少骨架屏（Skeleton）
- **现状**：加载时只有 `v-loading` 转圈
- **建议**：
  - 卡片区域加骨架屏占位
  - 表格加载时显示骨架行
  - 提升感知性能，减少"空白闪烁"

#### 问题 9：响应式断点不够细致
- **现状**：只有 768px 和 480px 两个断点
- **建议**：增加 1280px 断点（笔记本屏幕），agent-grid 在 1280px 以下改为 3 列

#### 问题 10：管理端 header 太单薄
- **现状**：左侧页面标题 + 右侧用户名/角色/退出，信息太少
- **建议**：
  - 加面包屑导航
  - 加全局搜索入口
  - 用户区域改为头像 + 下拉菜单（包含个人设置、退出）

---

## 十、CSS 变量速查表

```css
:root {
  /* 主色 */
  --primary: #2d6a4f;
  --primary-light: #40916c;
  --primary-lighter: #edf5f0;
  --primary-dark: #1b4332;

  /* 强调色 */
  --accent: #d4a373;
  --accent-light: #e9c9a1;
  --accent-lighter: #fdf4ea;

  /* 语义色 */
  --success: #40916c;
  --success-light: #e8f5ee;
  --warning: #e09f3e;
  --warning-light: #fdf3e2;
  --danger: #c1121f;
  --danger-light: #fce8e9;
  --info: #8a8d90;

  /* 背景 */
  --bg: #faf8f5;           /* 学生端 */
  /* --bg: #f7f5f2; */     /* 管理端 */
  --bg-white: #ffffff;
  --bg-card: #ffffff;
  --bg-warm: #f5f0eb;

  /* 侧边栏（管理端） */
  --sidebar-bg: #1a2e23;
  --sidebar-hover: rgba(45, 106, 79, 0.15);
  --sidebar-active: #2d6a4f;
  --sidebar-text: #a3b5ab;
  --sidebar-text-active: #ffffff;

  /* 边框 */
  --border: #e8e2da;
  --border-light: #f0ebe5;
  --divider: #f3efe9;

  /* 文字 */
  --text-primary: #2b2d2e;
  --text-regular: #555759;
  --text-secondary: #8a8d90;
  --text-placeholder: #bbb9b5;

  /* 字体 */
  --font-family: -apple-system, BlinkMacSystemFont, "PingFang SC",
    "Hiragino Sans GB", "Microsoft YaHei", "Helvetica Neue",
    Helvetica, Arial, sans-serif;

  /* 间距 */
  --space-xs: 4px;
  --space-sm: 8px;
  --space-md: 12px;
  --space-lg: 16px;
  --space-xl: 20px;
  --space-2xl: 24px;
  --space-3xl: 32px;
  --space-4xl: 48px;

  /* 圆角 */
  --radius-xs: 3px;
  --radius-sm: 4px;
  --radius-md: 6px;
  --radius-lg: 10px;
  --radius-xl: 14px;

  /* 阴影 */
  --shadow-sm: 0 1px 2px rgba(43, 45, 46, 0.04);
  --shadow-md: 0 4px 12px rgba(43, 45, 46, 0.06);
  --shadow-lg: 0 8px 24px rgba(43, 45, 46, 0.09);
  --shadow-hover: 0 6px 16px rgba(45, 106, 79, 0.1);

  /* 过渡 */
  --transition: 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  --transition-slow: 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
```

---

## 十一、设计检查清单

每次提交 UI 改动前，对照检查：

- [ ] 颜色是否全部使用 CSS 变量？（零硬编码色值）
- [ ] 间距是否使用 `--space-*` token？
- [ ] 圆角是否分层次？（小元素小圆角，大容器大圆角）
- [ ] 阴影是否分层次？（默认 sm，hover md，弹窗 lg）
- [ ] 按钮是否有 hover 态？（颜色 + 阴影变化）
- [ ] 卡片是否有 hover 态？（translateY + 阴影）
- [ ] 表格 hover 行是否有背景变化？
- [ ] 空状态是否有设计？（不是默认 el-empty）
- [ ] 加载态是否有处理？（骨架屏 > loading 转圈）
- [ ] 动画时长是否在 150-300ms 之间？
- [ ] 是否有 `!important`？（尽量避免，除非覆盖 Element Plus）
- [ ] 响应式是否覆盖 1280/768/480 三个断点？
- [ ] 看起来是否像 AI 生成的？（如果是，重做）
