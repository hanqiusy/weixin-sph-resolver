# Weixin SPH Resolver for Codex

一个用于解析单个公开微信视频号分享链接的 Codex 插件。

它会把 `https://weixin.qq.com/sph/...` 分享链接提交给第三方解析服务 `v.mtotech.com`，返回并验证微信 `finder.video.qq.com` 的短时 H.264/H.265 媒体地址。插件不需要腾讯元宝 Cookie，也不会读取浏览器 Cookie 或登录态。

## 安装

需要安装支持插件的 Codex App 或 Codex CLI。

```sh
codex plugin marketplace add hanqiusy/weixin-sph-resolver
codex plugin add weixin-sph-resolver@weixin-sph
```

安装后新建一个 Codex 任务，使用：

```text
使用 $weixin-sph-resolver 解析这个视频号链接：
https://weixin.qq.com/sph/...
```

也可以直接说“解析这个视频号链接并分析内容”，Codex 会在需要时调用该 Skill。

## 能力

- 解析单个公开的 `weixin.qq.com/sph/...` 分享链接
- 返回作者、简介、封面和互动数据
- 返回 H.264/H.265 短时签名地址
- 通过小范围字节请求验证媒体类型、文件总大小和可访问性
- 用户明确要求时，进一步播放或分析视频内容

## 数据与限制

- 分享链接会发送至第三方服务 `https://v.mtotech.com/api/resolve`。
- 媒体地址带时效，失效后需要重新解析原始分享链接。
- 仅支持用户有权访问的公开内容，不用于批量抓取，也不绕过登录、付费、地域、DRM 或其他访问控制。
- 第三方接口及微信媒体地址的可用性可能变化。

## 验证安装

```sh
codex plugin list
```

应能看到：

```text
weixin-sph-resolver@weixin-sph  installed, enabled
```

## 仓库结构

```text
.agents/plugins/marketplace.json
plugins/weixin-sph-resolver/
├── .codex-plugin/plugin.json
└── skills/weixin-sph-resolver/
    ├── SKILL.md
    ├── agents/openai.yaml
    └── scripts/resolve_sph.py
```
