---
name: ai-video-skill
description: "当用户说'帮我生成视频'、'把这段内容做成视频'、'制作一个关于XX的视频'时使用此技能。将任意文本材料自动整理成结构化稿件，生成带语音的MP4视频。"
version: 1.0.0
metadata:
  {
    "openclaw": {
      "emoji": "🎬",
      "requires": {
        "bins": ["python3", "node", "npm", "ffprobe"]
      }
    }
  }
---

# AI 视频生成技能

将任意文本材料一条龙生成带语音的 MP4 视频。

## ⚠️ 首次使用：确认依赖

```bash
python3 --version  # 需要 3.11+
node --version     # 需要 18+
ffprobe -version   # 需要存在（没有就装 ffmpeg）
pip show edge-tts  # 没有就：pip install edge-tts
```

缺 ffmpeg：
```bash
sudo apt install ffmpeg -y   # Linux
brew install ffmpeg           # macOS
winget install ffmpeg         # Windows
```

---

## 工作流程

### Step 1：将用户文本整理成 script.json

根据用户提供的内容，生成以下格式的 JSON，保存到 `{skillDir}/script.json`：

```json
[
  {
    "scene_type": "组件名称",
    "narration": "这段场景的解说词，口语化，20-40字",
    "props": {}
  }
]
```

**编排规则：**
- 第一个场景必须是 `TitleScene`（封面）
- 最后一个场景必须是 `TitleScene` 或 `EndScreen`（结尾）
- 总场景数 6-10 个
- 每段 narration 20-40 字（决定该场景时长）

---

### Step 2：运行生成脚本

```bash
cd {skillDir}
python3 generate_video.py script.json ./output_video
```

### Step 3：编译视频

```bash
cd {skillDir}/output_video
npm install
npm run build
```

完成后告知用户：`{skillDir}/output_video/out/ai_video.mp4`

---

## 组件清单与 props 格式

### TitleScene — 封面/结尾
```json
{
  "scene_type": "TitleScene",
  "narration": "解说词",
  "props": {
    "text": "主标题",
    "subtitle": "副标题（可选）",
    "variant": "bold",
    "animation": "fade_zoom"
  }
}
```
- variant: `bold` / `minimal` / `standard` / `kinetic`
- animation: `fade_zoom` / `slide_up` / `typewriter` / `blur_in` / `split`

---

### 图表类 — data 统一格式：`[{"label": "名称", "value": 数字}]`

**BarChart** — 垂直柱状图（分类对比）
```json
{
  "scene_type": "BarChart",
  "narration": "解说词",
  "props": {
    "data": [{"label": "分类A", "value": 45}, {"label": "分类B", "value": 30}],
    "title": "图表标题"
  }
}
```

**HorizontalBarChart** — 水平柱状图（排行榜）
```json
{
  "scene_type": "HorizontalBarChart",
  "narration": "解说词",
  "props": {
    "data": [{"label": "第一名", "value": 98}, {"label": "第二名", "value": 87}],
    "title": "TOP5 排行"
  }
}
```

**LineChart** — 折线图（趋势）
```json
{
  "scene_type": "LineChart",
  "narration": "解说词",
  "props": {
    "data": [{"label": "1月", "value": 100}, {"label": "2月", "value": 150}],
    "title": "月度趋势",
    "xlabel": "月份",
    "ylabel": "数量"
  }
}
```

**PieChart** — 饼图（占比）
```json
{
  "scene_type": "PieChart",
  "narration": "解说词",
  "props": {
    "data": [{"label": "A", "value": 60}, {"label": "B", "value": 40}],
    "title": "占比分布"
  }
}
```

**AreaChart** — 面积图（趋势+量感）
```json
{
  "scene_type": "AreaChart",
  "narration": "解说词",
  "props": {
    "data": [{"label": "Q1", "value": 100}, {"label": "Q2", "value": 180}],
    "title": "季度增长"
  }
}
```

**DonutChart** — 环形图（占比）
```json
{
  "scene_type": "DonutChart",
  "narration": "解说词",
  "props": {
    "data": [{"label": "A", "value": 60}, {"label": "B", "value": 40}],
    "title": "占比"
  }
}
```

---

### 文字动画类

**TypewriterText** — 打字机效果（关键结论）
```json
{
  "scene_type": "TypewriterText",
  "narration": "解说词",
  "props": {
    "text": "要显示的文字，支持\\n换行",
    "font_size": "3xl",
    "font_weight": "bold",
    "text_color": "#00D9FF",
    "show_cursor": true,
    "position": "center"
  }
}
```
- font_size: `xl` / `2xl` / `3xl` / `4xl`
- position: `center` / `top` / `bottom`

**StaggerText** — 逐词弹出（列表）
```json
{
  "scene_type": "StaggerText",
  "narration": "解说词",
  "props": {
    "text": "要点一\\n要点二\\n要点三",
    "font_size": "2xl"
  }
}
```

**DecryptedText** — 解密效果（揭示数字/关键词）
```json
{
  "scene_type": "DecryptedText",
  "narration": "解说词",
  "props": {
    "text": "增长 340%",
    "font_size": "4xl",
    "font_weight": "bold",
    "text_color": "#FF6B6B"
  }
}
```

**WavyText** — 波浪文字（轻松氛围）
```json
{
  "scene_type": "WavyText",
  "narration": "解说词",
  "props": {
    "text": "欢迎来到本期",
    "font_size": "4xl",
    "text_color": "#00D9FF"
  }
}
```

---

### 数字与代码类

**Counter** — 数字计数器（关键指标）
```json
{
  "scene_type": "Counter",
  "narration": "解说词",
  "props": {
    "start_value": 0,
    "end_value": 10000000,
    "suffix": "次播放",
    "animation": "count_up"
  }
}
```
- animation: `count_up` / `flip` / `slot_machine`

**CodeBlock** — 代码展示（技术内容）
```json
{
  "scene_type": "CodeBlock",
  "narration": "解说词",
  "props": {
    "code": "def hello():\n    print('Hello')",
    "language": "python",
    "variant": "terminal",
    "show_line_numbers": true
  }
}
```
- variant: `minimal` / `terminal` / `editor` / `glass`

---

## 完整示例

**用户输入：** 本周AI三大事件：DeepSeek R2发布性能超GPT-5；昇腾910C量产；波士顿动力视频破千万。

**你生成的 script.json：**
```json
[
  {
    "scene_type": "TitleScene",
    "narration": "大家好，这里是本周AI行业速报，三大重磅事件一次看完。",
    "props": {
      "text": "本周AI行业速报",
      "subtitle": "三大重磅事件",
      "variant": "bold",
      "animation": "fade_zoom"
    }
  },
  {
    "scene_type": "TypewriterText",
    "narration": "DeepSeek R2正式发布，多项基准测试性能超越GPT-5，引发行业广泛关注。",
    "props": {
      "text": "🚀 DeepSeek R2 发布\n性能超越 GPT-5",
      "font_size": "3xl",
      "font_weight": "bold",
      "text_color": "#00D9FF",
      "position": "center"
    }
  },
  {
    "scene_type": "TypewriterText",
    "narration": "国产AI芯片昇腾910C正式量产，国产替代进程再提速。",
    "props": {
      "text": "🔥 昇腾910C 量产\n国产替代提速",
      "font_size": "3xl",
      "font_weight": "bold",
      "text_color": "#FFB800",
      "position": "center"
    }
  },
  {
    "scene_type": "Counter",
    "narration": "波士顿动力机器人视频单周播放量突破一千万，具身机器人话题持续爆发。",
    "props": {
      "start_value": 0,
      "end_value": 10000000,
      "suffix": "次播放",
      "animation": "count_up"
    }
  },
  {
    "scene_type": "TitleScene",
    "narration": "以上就是本周AI速报，觉得有用请点赞关注，我们下周再见。",
    "props": {
      "text": "下周见 👋",
      "subtitle": "由 AI Agent 自动生成",
      "variant": "minimal",
      "animation": "slide_up"
    }
  }
]
```

**然后执行：**
```bash
cd {skillDir}
python3 generate_video.py script.json ./output_video
cd output_video && npm install && npm run build
```