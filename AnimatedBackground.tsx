import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';

export const AnimatedBackground: React.FC = () => {
  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>

      {/* 背景图片铺满 */}
      <Img
        src={staticFile('xia_bg.png')}
        style={{
          position: 'absolute',
          width: '100%',
          height: '100%',
          objectFit: 'cover',
        }}
      />

      {/* 轻微暗化遮罩，让前景内容更清晰 */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: 'rgba(0, 0, 0, 0.3)',
        }}
      />

      {/* 🦞 虾线情报局 品牌水印 — 右下角 */}
      <div
        style={{
          position: 'absolute',
          right: 40,
          bottom: 30,
          display: 'flex',
          alignItems: 'center',
          gap: 10,
          opacity: 0.35,
        }}
      >
        <span
          style={{
            fontSize: 24,
            fontWeight: 700,
            color: '#FFFFFF',
            letterSpacing: 3,
            fontFamily: "'PingFang SC', 'Microsoft YaHei', sans-serif",
            textShadow: '0 2px 8px rgba(0,0,0,0.5)',
          }}
        >
          🦞 虾线情报局
        </span>
      </div>
    </AbsoluteFill>
  );
};
