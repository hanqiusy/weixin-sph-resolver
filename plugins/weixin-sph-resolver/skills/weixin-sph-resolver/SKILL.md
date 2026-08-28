---
name: weixin-sph-resolver
description: Resolve a public WeChat Channels (视频号) sph share link into short-lived H.264/H.265 media URLs, verify the returned media, and inspect the video when requested. Use for a single https://weixin.qq.com/sph/... link; do not use for private, paid, access-controlled, or bulk account content.
---

# WeChat Channels share-link resolver

Resolve one user-provided public `https://weixin.qq.com/sph/...` link through the currently working public resolver route, then verify and report the official `finder.video.qq.com` media URL.

## Required workflow

1. Extract exactly one standard HTTPS share link. Preserve its query string and fragment, while removing adjacent sentence punctuation that is not part of the URL. Reject non-WeChat hosts, ambiguous input, and bulk requests.
2. Before the first request, tell the user that the public share URL will be submitted to the third-party parser `v.mtotech.com`; never send browser cookies, login state, local files, or unrelated data.
3. Run:

   ```sh
   python3 scripts/resolve_sph.py '<share-url>'
   ```

   Resolve the script path relative to this skill directory. It uses only the Python standard library, calls `https://v.mtotech.com/api/resolve`, and verifies the preferred H.264 URL by reading a small byte range.
4. Treat the returned `finder.video.qq.com` URLs as short-lived signed links. Report the H.264 URL first for compatibility, note the request time and any `scene_info.expiredTime`, and never present the link as permanent.
5. If the user asks for content analysis, inspect the actual media with available browser or media tools. Download only when analysis or saving was requested; keep analysis media in a temporary working directory and remove it afterward. State whether the analysis came from full playback, sampled frames, audio transcription, or metadata. Do not infer spoken content from the description alone.

## Failure handling

- If the parser rejects the link or returns no media URL, report the upstream error and stop after one reasonable retry for a transient network failure.
- Do not scrape or extract cookies from a browser. If the user specifically wants the GitHub `wxsph-api` route, explain that it requires their own Tencent Yuanbao Cookie configured server-side; offer setup guidance without asking them to paste the Cookie into chat.
- Do not silently switch to another public parser. Name any alternative service and disclose that the share URL will be sent there before using it.
- Do not bypass login, payment, region, DRM, or access controls.

## Reporting

Include the verified H.264 link, file type/size information when available, title or description, author, duration and resolution when actually inspected, the source resolver, and the expiration caveat. Statistics are a point-in-time snapshot and should be labeled accordingly.
