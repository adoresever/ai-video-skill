#!/usr/bin/env python3
"""
AI视频生成器 - 一条龙：稿件JSON → 带语音的MP4项目
用法：python generate_video.py

环境要求：
  pip install -r requirements.txt
  node --version  # 需要 18+

生成完成后：
  cd output_video
  npm install && npm run build
"""

import asyncio
import json
import shutil
import subprocess
import sys
from pathlib import Path

# 加载本地 chuk_motion（仓库内直接包含）
sys.path.insert(0, str(Path(__file__).parent))

try:
    from chuk_motion.components import register_all_builders
    from chuk_motion.generator.composition_builder import CompositionBuilder, ComponentInstance
    from chuk_motion.render.project_exporter import RemotionProjectExporter
except ImportError as e:
    print(f"❌ 缺少依赖：{e}")
    print("   pip install -r requirements.txt")
    sys.exit(1)

try:
    import edge_tts
except ImportError:
    print("❌ 缺少 edge-tts：pip install edge-tts")
    sys.exit(1)

# ────────────────────────────────────────────────
# 配置
# ────────────────────────────────────────────────
FPS = 30
BUFFER_SEC = 0.3          # 每段音频结束后的缓冲
TTS_VOICE = "zh-CN-XiaoxiaoNeural"
OUTPUT_DIR = "./output_video"

# ────────────────────────────────────────────────
# 示例稿件（真实使用时由 Claude 生成这个 JSON）
# ────────────────────────────────────────────────
EXAMPLE_SCRIPT = [
    {
        "scene_type": "TitleScene",
        "narration": "大家好，这里是本周B站AI趋势分析，我们来看看这周有哪些热门话题。",
        "props": {
            "text": "2025 AI趋势深度分析",
            "subtitle": "基于B站热门视频数据 · 本周汇总",
            "variant": "bold",
            "animation": "fade_zoom"
        }
    },
    {
        "scene_type": "PieChart",
        "narration": "从话题分布来看，大模型应用占45%，AI芯片28%，具身机器人18%，AI绘画9%。",
        "props": {
            "data": [
                {"label": "大模型应用", "value": 45},
                {"label": "AI芯片",     "value": 28},
                {"label": "具身机器人", "value": 18},
                {"label": "AI绘画",     "value": 9}
            ],
            "title": "本周B站AI话题分布"
        }
    },
    {
        "scene_type": "LineChart",
        "narration": "从每日播放趋势来看，周六达到峰值3100万，整体呈上升趋势。",
        "props": {
            "data": [
                {"label": "周一", "value": 1200},
                {"label": "周二", "value": 1850},
                {"label": "周三", "value": 2100},
                {"label": "周四", "value": 1700},
                {"label": "周五", "value": 2400},
                {"label": "周六", "value": 3100},
                {"label": "周日", "value": 2800}
            ],
            "title": "本周每日播放趋势",
            "xlabel": "日期",
            "ylabel": "播放量(万)"
        }
    },
    {
        "scene_type": "HorizontalBarChart",
        "narration": "本周热度最高的是DeepSeek R2发布解析，综合热度98分。",
        "props": {
            "data": [
                {"label": "DeepSeek R2 发布解析",  "value": 98},
                {"label": "国产AI芯片实测对比",     "value": 87},
                {"label": "具身机器人最新进展",      "value": 76},
                {"label": "Claude 4 vs GPT-5",     "value": 71},
                {"label": "AI编程工具横向评测",      "value": 65}
            ],
            "title": "本周TOP5热门AI视频"
        }
    },
    {
        "scene_type": "TypewriterText",
        "narration": "大模型应用场景持续扩展，B站相关视频播放量周增34%。",
        "props": {
            "text": "📌 大模型应用场景持续扩展，周增 34%",
            "font_size": "3xl",
            "font_weight": "bold",
            "text_color": "#00D9FF",
            "show_cursor": True,
            "position": "center"
        }
    },
    {
        "scene_type": "TypewriterText",
        "narration": "AI芯片国产替代热度高涨，昇腾相关内容增长最快。",
        "props": {
            "text": "📌 AI芯片国产替代提速，昇腾增长最快",
            "font_size": "3xl",
            "font_weight": "bold",
            "text_color": "#00D9FF",
            "show_cursor": True,
            "position": "center"
        }
    },
    {
        "scene_type": "TitleScene",
        "narration": "以上就是本周AI趋势分析，觉得有用请点赞关注，我们下周再见。",
        "props": {
            "text": "关注我，每周AI趋势不错过",
            "subtitle": "数据来源：B站 · 由 AI Agent 自动生成",
            "variant": "minimal",
            "animation": "slide_up"
        }
    }
]


# ────────────────────────────────────────────────
# Step 1: TTS 生成音频，返回每段实际时长
# ────────────────────────────────────────────────
async def generate_audio(script: list[dict], audio_dir: Path) -> list[dict]:
    audio_dir.mkdir(parents=True, exist_ok=True)
    segments = []

    for i, scene in enumerate(script):
        text = scene.get("narration", "")
        if not text:
            # 没有解说词，用静音占位
            segments.append({"file": f"seg{i}.mp3", "duration": 1.0})
            continue

        filepath = audio_dir / f"seg{i}.mp3"
        print(f"  🎙️  [{i}] {text[:25]}...")

        tts = edge_tts.Communicate(text, voice=TTS_VOICE)
        await tts.save(str(filepath))

        # ffprobe 测量实际时长
        result = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", str(filepath)],
            capture_output=True, text=True
        )
        duration = float(json.loads(result.stdout)["format"]["duration"])
        segments.append({"file": f"seg{i}.mp3", "duration": duration})
        print(f"         ✓ {duration:.2f}s")

    return segments


# ────────────────────────────────────────────────
# Step 2: 构建视频（用音频时长决定帧数）
# ────────────────────────────────────────────────
def build_video(script: list[dict], segments: list[dict]) -> CompositionBuilder:
    register_all_builders(CompositionBuilder)

    builder = CompositionBuilder(fps=FPS, width=1920, height=1080)
    builder.theme = "tech"
    builder.background = "linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%)"
    # 背景直接在源码里配置好了，默认深色渐变
    # 如需修改：builder.background = "linear-gradient(135deg, #1a0a2e 0%, #0a1a3e 100%)"

    frame = 0
    print("\n🎬 构建场景...")

    for i, (scene, seg) in enumerate(zip(script, segments)):
        duration_frames = int((seg["duration"] + BUFFER_SEC) * FPS)
        start_frame = frame

        builder.components.append(ComponentInstance(
            component_type=scene["scene_type"],
            start_frame=start_frame,
            duration_frames=duration_frames,
            props=scene["props"],
            layer=0,
        ))
        frame = start_frame + duration_frames
        print(f"  ✓ {scene['scene_type']:25s} {start_frame/FPS:.1f}s → {frame/FPS:.1f}s")

    # 把音频信息挂到 builder 上（generate_composition_tsx 会用到）
    builder.audio_segments = segments

    print(f"\n  总时长: {frame/FPS:.1f}s  |  场景数: {len(builder.components)}")
    return builder


# ────────────────────────────────────────────────
# Step 3: 导出 Remotion 项目（含背景注入）
# ────────────────────────────────────────────────
def inject_background(output_dir: Path, skill_dir: Path):
    """把 AnimatedBackground 和背景图片注入到生成的项目中"""
    tsx_path = output_dir / "src/VideoComposition.tsx"
    bg_component = skill_dir / "AnimatedBackground.tsx"
    bg_image = skill_dir / "xia_bg.png"

    # AnimatedBackground.tsx 必须存在
    if not bg_component.exists():
        print("⚠️  未找到 AnimatedBackground.tsx，跳过背景注入")
        return

    # 复制组件
    dest_component = output_dir / "src/components/AnimatedBackground.tsx"
    dest_component.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(bg_component, dest_component)

    # 复制背景图片
    if bg_image.exists():
        shutil.copy2(bg_image, output_dir / "public/xia_bg.png")
        print("✅ 背景图片已复制")
    else:
        print("⚠️  未找到 xia_bg.png，背景将显示为纯色")

    # 修改 TSX：加 import + 替换背景
    tsx = tsx_path.read_text(encoding="utf-8")

    if "AnimatedBackground" in tsx:
        print("⚠️  背景已注入，跳过")
        return

    # 加 import
    tsx = tsx.replace(
        "import React from 'react';",
        "import React from 'react';\nimport { AnimatedBackground } from './components/AnimatedBackground';"
    )

    # 替换 AbsoluteFill style，插入 AnimatedBackground
    import re
    tsx = re.sub(
        r"<AbsoluteFill style=\{\{[^}]+\}\}>",
        "<AbsoluteFill style={{ position: 'relative' }}>\n      <AnimatedBackground />",
        tsx,
        count=1
    )

    tsx_path.write_text(tsx, encoding="utf-8")
    print("✅ AnimatedBackground 已注入到 VideoComposition.tsx")


def export_project(builder: CompositionBuilder, output_dir: Path):
    skill_dir = Path(__file__).parent

    if output_dir.exists():
        # 保留 public/（音频文件），其他重建
        for item in output_dir.iterdir():
            if item.name != "public":
                shutil.rmtree(item) if item.is_dir() else item.unlink()

    exporter = RemotionProjectExporter(builder, "ai_video")
    exporter.export_to_directory(output_dir)

    # 注入背景
    inject_background(output_dir, skill_dir)

    # 验证
    tsx = (output_dir / "src/VideoComposition.tsx").read_text()
    audio_count = tsx.count("<Audio")
    print(f"✅ 导出完成，注入了 {audio_count} 个 <Audio> 组件")


# ────────────────────────────────────────────────
# 主流程
# ────────────────────────────────────────────────
async def main(script: list[dict] = None, output_dir: str = OUTPUT_DIR):
    if script is None:
        script = EXAMPLE_SCRIPT

    out = Path(output_dir)
    audio_dir = out / "public"

    print("\n" + "="*55)
    print("  AI 视频生成器")
    print("="*55)

    # 1. 生成音频
    print(f"\n🎙️  Step 1: 生成语音（{len(script)} 段）...")
    segments = await generate_audio(script, audio_dir)
    print(f"✅ 音频完成，总时长: {sum(s['duration'] for s in segments):.1f}s")

    # 2. 构建视频
    print(f"\n🎬 Step 2: 构建视频...")
    builder = build_video(script, segments)

    # 3. 导出
    print(f"\n📁 Step 3: 导出项目到 {output_dir}...")
    export_project(builder, out)

    print(f"""
{"="*55}
  🎉 完成！
{"="*55}

下一步：
  cd {output_dir}
  npm install      （第一次需要）
  npm run build    （渲染 MP4）

输出文件：{output_dir}/out/ai_video.mp4
""")


if __name__ == "__main__":
    # 支持外部传入稿件文件
    # 用法：python generate_video.py script.json ./my_output
    script = None
    output = OUTPUT_DIR

    if len(sys.argv) >= 2:
        with open(sys.argv[1]) as f:
            script = json.load(f)
        print(f"📄 加载稿件: {sys.argv[1]}")

    if len(sys.argv) >= 3:
        output = sys.argv[2]

    asyncio.run(main(script, output))