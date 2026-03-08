# 🎬 AI Video Skill

一条龙视频生成：稿件 JSON → 带语音的 MP4

## 快速开始

```bash
# 1. 拉取仓库
git clone https://github.com/adoresever/ai-video-skill.git
cd ai-video-skill

# 2. 安装依赖
pip install -r requirements.txt

# 3. 运行（用内置示例数据）
python generate_video.py

# 4. 编译视频
cd output_video
npm install   # 第一次需要
npm run build # 输出 MP4
```

## 传入自己的稿件

```bash
python generate_video.py my_script.json ./my_output
```

稿件格式见 `VIDEO_SKILL_README.md`

## 环境要求

- Python 3.11+
- Node.js 18+（渲染 MP4 用）
- ffprobe（测量音频时长，装 ffmpeg 自带）
