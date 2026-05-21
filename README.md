# Hotel Pricing System — ADD 3.0 Single-Agent

> 软件架构 2026 · Assignment 2 · Option 2（Single-Agent）  
> 技术栈：**Spring AI Alibaba + Qwen3-Max（DashScope）+ Spring Boot 3.3 / Java 17**

这个项目把 ADD 3.0 方法的"4 个迭代 × 7 个步骤"封装成一个 **Single-Agent 工作流**：
- 一次 ADD Step 由 Agent 完成 **draft → critique → revise** 的自反思循环；
- 全程只允许使用作业 PDF 中提供的 *Prior Knowledge*（ADD 3.0 方法 + Hotel Pricing System 案例）；
- 全部对话（含时间戳、token 用量、turn 编号）写入 JSONL 日志，便于在报告中做"二、Interaction cost analysis"。

---

## 一、目录结构

```
.
├── pom.xml
├── src/main/java/com/example/addagent/
│   ├── AddAgentApplication.java          启动入口
│   ├── prompt/SystemPromptBuilder.java   拼装 SystemPrompt（Role + 两份 Prior Knowledge）
│   ├── log/ConversationLogger.java       带时间戳/token 统计的对话日志器
│   ├── agent/AddSingleAgent.java         单 Agent：draft → critique → revise
│   ├── workflow/IterationOrchestrator.java   4 迭代 × 7 步骤工作流
│   └── runner/AddRunner.java             Spring Boot 启动后自动跑完整流程
├── src/main/resources/
│   ├── application.yml                   DashScope API Key / 模型 / 输出目录
│   └── prompts/
│       ├── add_method.md                 ADD 3.0 七个 Step 的原文（不可改）
│       ├── case_hotel_pricing.md         Hotel Pricing System 原文（不可改）
│       └── role_prompt.md                Agent 的 Role + Self-Reflection 协议
└── output/                               运行产物（运行后自动创建）
    ├── iteration-1.md                    Iteration 1 的 7 个 Step 输出（含 Mermaid/PlantUML 视图）
    ├── iteration-2.md
    ├── iteration-3.md
    ├── iteration-4.md
    ├── conversation-log.jsonl            完整对话日志（每行 1 条 JSON，含 ts/usage/turn）
    └── interaction-cost-summary.md       报告所需的成本汇总（turns / tokens / time）
```

---

## 二、环境准备

1. **安装 JDK 17+ 和 Maven 3.9+**：
   ```bash
   java -version    # 17 或更高
   mvn -version     # 3.9 或更高
   ```

2. **获取 Qwen3-Max 的 API Key**（阿里云百炼 / DashScope）：
   - 访问 https://dashscope.console.aliyun.com/ 创建 API Key；
   - 在百炼控制台确认 Qwen3-Max 的 `modelId`（默认配置里写的是 `qwen-max`，若控制台显示是 `qwen3-max` 或带日期版本，按下面"切换模型"的方式覆盖）。

3. **设置环境变量**：
   ```bash
   export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxx"
   export QWEN_MODEL="qwen-max"          # 可选，覆盖 application.yml 默认值
   ```

---

## 三、构建与运行

```bash
# 构建
mvn clean package -DskipTests

# 运行（推荐使用 spring-boot-maven-plugin）
mvn spring-boot:run

# 或者直接跑打好的 jar
java -jar target/hotel-pricing-add-agent-0.1.0.jar
```

启动后控制台会打印类似日志：

```
===== ITERATION 1 : Establishing an Overall System Structure =====
[iter 1 / step 1] >>> START
[iter 1 / step 1] <<< DONE (revise rounds=0)
[iter 1 / step 2] >>> START
...
```

跑完 4 个迭代后，所有产物落到 `./output/` 下。

---

## 四、Agent 是如何"按 ADD 3.0 工作"的

### 1) Prior Knowledge 怎么注入

`SystemPromptBuilder` 在每次 LLM 请求里把下列三段拼成 SystemMessage：

1. **Role Prompt**（`role_prompt.md`）  
   - 角色定义（"严格遵循 ADD 3.0 的软件架构师"）  
   - **6 条硬约束**（不引外部知识、不 few-shot、不臆造需求、视图必须是 Mermaid/PlantUML、决策必须可追溯到 driver ID、自反思必须基于 Prior Knowledge）  
   - 自反思协议（critique 的 5 条评判维度）

2. **Prior Knowledge — ADD 3.0**（`add_method.md`）  
   - 来自作业 PDF 的 Step 1–7 原文，**逐字搬运**，不做任何改写或扩充。

3. **Prior Knowledge — Hotel Pricing System**（`case_hotel_pricing.md`）  
   - Design purpose、Primary Functionality（HPS-1..6）、Quality Attributes（QA-1..9）、Architectural Concerns（CRN-1..5）、Constraints（CON-1..6）—— 全部按 PDF 原文表格搬运。

> ⚠ 这两份资源文件就是 PDF 里的 *Prior Knowledge*，作业 5 条要求里第 2/4/5 条都要求"只能用这些内容"。**不要在里面追加任何举例、参考架构、风格清单、技术名词**，否则会破坏作业的合规性。

### 2) 自反思（Self-Reflection）怎么做

每个 ADD Step 在 `AddSingleAgent.runStep()` 里执行三阶段：

| 阶段 | 提示词来源 | 作用 |
|---|---|---|
| **draft** | `IterationOrchestrator` 给的 step 指令 | 让 Agent 输出第一版结果 |
| **critique** | "应用你 role prompt 里的 Self-Reflection Protocol" | Agent 审视自己刚才的输出，要么列出问题，要么输出 `NO_ISSUE` |
| **revise** | "把上一条列出的问题逐个修掉，重新输出完整版本" | 仅当 critique 不是 `NO_ISSUE` 时触发；最多 `add-agent.reflection.max-revise-rounds` 轮 |

整个会话历史在 `AddSingleAgent.history` 里维护，所以**后续 Step / 后续 Iteration 可以引用之前的产物**（这正是 ADD 3.0 Step 3 强调的"refine elements identified in prior iterations"）。

### 3) 4 迭代 × 7 步骤怎么编排

`IterationOrchestrator` 控制流程：

| Iteration | 主题（来自 PDF） | 跑哪些 Step |
|---|---|---|
| 1 | Establishing an Overall System Structure | Step 1, 2, 3, 4, 5, 6, 7 |
| 2 | Identifying Structures to Support Primary Functionality | Step 2, 3, 4, 5, 6, 7 |
| 3 | Addressing Reliability and Availability Quality Attributes | Step 2, 3, 4, 5, 6, 7 |
| 4 | Addressing Development and Operations | Step 2, 3, 4, 5, 6, 7 |

每个 Step 的指令都在 `IterationOrchestrator` 内以方法形式硬编码，明确告诉 Agent："本 Step 需要输出什么结构、要 cite 哪些 driver ID、视图用什么格式"。

---

## 五、把产物对接到作业报告

作业要求 50 分对应：

| 交付物（PDF 要求） | 本仓库的产物 |
|---|---|
| Source code (15 pts) | 本仓库 + 代码注释 |
| Complete conversation log of four iterations (with timestamps) (15 pts) | `output/conversation-log.jsonl` |
| Report (≤30 A4 pages, English) (20 pts) | 用 `output/iteration-{1..4}.md` 填 Appendix 模板的"一、Output results of ADD"；用 `output/interaction-cost-summary.md` 填"二、Interaction cost analysis" |

### 把对话日志做成可读形式（可选）

每条 JSONL 长这样：
```json
{"ts":"2026-05-20T14:03:11.231+08:00","turn":7,"iter":1,"step":3,"phase":"draft","role":"user","content":"Execute ADD 3.0 Step 3 ..."}
{"ts":"2026-05-20T14:03:18.902+08:00","turn":7,"iter":1,"step":3,"phase":"draft","role":"assistant","content":"...","usage":{"prompt":4123,"completion":812}}
```

报告里如果想要可读形式，最简单的转 Markdown：
```bash
jq -r '"### turn \(.turn) | iter \(.iter) | step \(.step) | \(.phase) | \(.role) | \(.ts)\n\n\(.content)\n"' \
  output/conversation-log.jsonl > output/conversation-log.md
```

---

## 六、可调参数

`src/main/resources/application.yml`：

| 配置项 | 默认值 | 说明 |
|---|---|---|
| `spring.ai.dashscope.api-key` | `${DASHSCOPE_API_KEY}` | 必填，环境变量注入 |
| `spring.ai.dashscope.chat.options.model` | `qwen-max` | DashScope 模型 ID；可用环境变量 `QWEN_MODEL` 覆盖 |
| `spring.ai.dashscope.chat.options.temperature` | `0.2` | 架构设计建议低温，提高一致性 |
| `spring.ai.dashscope.chat.options.max-tokens` | `8000` | 单次回复 token 上限 |
| `add-agent.output-dir` | `./output` | 迭代产物输出目录 |
| `add-agent.log-file` | `./output/conversation-log.jsonl` | 对话日志路径 |
| `add-agent.reflection.enabled` | `true` | 是否启用 critique/revise（关掉就退化为 Option 1 直接交互） |
| `add-agent.reflection.max-revise-rounds` | `1` | 每个 Step 最多 revise 几次 |

---

## 七、合规性自检（提交前过一遍）

按照作业 Option 2 的 6 条要求逐一确认：

1. ✅ 视图全部用 Mermaid 或 PlantUML —— `role_prompt.md` 已硬性要求，Step 6 指令再次重申。
2. ✅ 没有外部领域知识 —— SystemPrompt 里只有 PDF 的两份 Prior Knowledge；Role Prompt 第 1 条禁止外部知识。
3. ✅ 没有 few-shot 示例 —— 资源文件里不出现"例如…"或参考架构样例。
4. ✅ 没有任务再解释 / 需求扩写 —— Step 指令只给"做什么 / 输出结构"，不重写需求。
5. ✅ 决策规则源自 system instructions —— Role Prompt 第 3 条强制每个决策 cite driver ID。
6. ✅ Self-verification 来自 system instructions —— `role_prompt.md` 末尾的 Self-Reflection Protocol。

---

## 八、常见问题

**Q1：DashScope 报 401 / API Key 无效**  
确认 `echo $DASHSCOPE_API_KEY` 输出非空，并且 Key 是百炼控制台 *启用状态*。

**Q2：模型名报 "model not found"**  
打开百炼控制台 → 模型广场 → 查看你被授权的 Qwen3-Max 精确 modelId（如 `qwen-max`、`qwen3-max`、`qwen-max-2025-xx-xx`），用 `export QWEN_MODEL=...` 覆盖。

**Q3：跑到一半 token 不够 / max-tokens 触发截断**  
- 先把 `max-tokens` 调高到 8000（部分版本 Qwen3-Max 支持更大 context）；  
- 若仍不够，可关闭 reflection（`add-agent.reflection.enabled=false`）观察是否是反思阶段太长导致超限；  
- 必要时把每个 Step 的产物长度上限在指令里加约束（如 "≤800 words"）。

**Q4：Mermaid 图渲染出错**  
`output/iteration-N.md` 用支持 Mermaid 的渲染器（VS Code Markdown Preview Mermaid Support / Typora / GitHub）打开。如果模型生成的语法错误较多，可以增大 `max-revise-rounds` 让 critique 把语法问题再修一轮。

**Q5：怎样只跑一个迭代用于调试**  
临时改 `IterationOrchestrator.runAll()`：
```java
runIteration(1, dir);
// for (int iter = 1; iter <= 4; iter++) runIteration(iter, dir);
```

---

## 九、下一步建议

- 跑完一次完整流程，先人工检查 `iteration-1.md`：
  - 视图是否合理；
  - 决策是否都 cite 了 driver ID；
  - critique 阶段是否真的产生了反思（搜 `phase":"critique"`）。
- 如果发现 Agent 引入了外部技术名词（如某个具体的 service mesh 产品），说明 Role Prompt 的约束要再加强或者降低 temperature。
- 报告写作时，把每个 Iteration 的 Step 输出按 Appendix 的子条目（Step 2…Step 7）顺序放进去，再在"二、Interaction cost analysis"贴 `interaction-cost-summary.md` 的表格即可。

---

## 十、辅助脚本：把产物组装成可交付物

`scripts/` 下提供了两个零依赖的 Python 脚本（标准库即可，不需要 `pip install`）。

### 1) `scripts/log_to_html.py` — 把对话日志转成 ChatGPT 风格的静态 HTML

把 `output/conversation-log.jsonl` 渲染成一份本地可双击打开的网页：
- 按 turn 分气泡，user / assistant 左右配色不同；
- 每条消息都标记了 `iter / step / phase / turn / 时间戳 / token 用量`；
- 页面顶部带 iter / phase 过滤下拉框；
- 内容用浏览器端 `marked.js` 渲染 Markdown，` ```mermaid ` 代码块用 `mermaid.js` 渲染成图（首次打开需要联网拉 CDN）。

```bash
python3 scripts/log_to_html.py \
  --input  output/conversation-log.jsonl \
  --output output/conversation-log.html
# 然后双击 output/conversation-log.html 在浏览器里看
```

> 适合作为作业第二项交付物"完整对话日志"的可读备份；JSONL 是机器可读版，HTML 是人读版。

### 2) `scripts/build_report.py` — 把产物拼装成作业 Appendix 模板的 `report.md`

按 PDF Appendix 模板的章节结构自动拼装：

```
一、Output results of ADD
   1) Iteration 1: Establishing an Overall System Structure
       ADD Step 1..7
   2) Iteration 2: Identifying Structures to Support Primary Functionality
       ADD Step 2..7
   3) Iteration 3: Addressing Reliability and Availability Quality Attributes
       ADD Step 2..7
   4) Iteration 4: Addressing Development and Operations
       ADD Step 2..7
二、Interaction cost analysis
   | The way of completing the assignment | ... |
   | The LLM used                         | ... |
   | Number of Human Interactions (turns) | ... |
   | Token Consumption (K tokens)         | ... |
   | Time Cost (min)                      | ... |
三、Individual Reflection
   1) Problems & solutions（占位，需手动补充）
   2) Personal contributions 表格（占位，需手动补充）
```

数据来源：
- "一、" 来自 `output/iteration-{1..4}.md`（按 `## ADD Step N` 切分）；
- "二、" 来自 `output/interaction-cost-summary.md`；
- "三、" 是占位段落，需要你和组员手动填写。

```bash
python3 scripts/build_report.py \
  --output-dir output \
  --report     output/report.md \
  --paradigm   "Single-agent (Sequential reasoning + self-reflection) — Spring AI Alibaba" \
  --llm        "Qwen3-Max (DashScope)"
```

生成 `output/report.md` 后，用任意 Markdown 编辑器（Typora / VS Code / Mark Text）打开，**手动补完"三、Individual Reflection"两个占位**，再导出/打印为 PDF 即可作为作业第三项 20 分的 Report 提交（注意 ≤30 页 A4）。
