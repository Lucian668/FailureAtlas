# Stage 17 release consistency hotfix / 发布一致性修复

A user reported an online page showing the alpha.7 HTML label but a 13-tool menu without Prediction correction. The Stage 17 source contains 14 tools. Cached/mixed assets are a plausible explanation, not a confirmed root cause (the public endpoint could not be accessed from the local test environment).

The Pages build now fingerprints every local Studio entry CSS/JS asset by content, copies it beside the original, rewrites the HTML references, and records a build fingerprint. The live verification job checks the exact deployed fingerprint, bilingual navigation, the correction workflow and reload. It uploads screenshots taken from the hosted site. The original source paths remain available for local development and existing modules. The home page adds an explicit Prediction correction entry and a visible r2 revision label. No scientific calculation was changed.

Local verification: 18 fingerprinted assets checked; the fingerprinted build was exercised in an offline Chromium fixture, confirming 14 tools, the new home entry, synthetic correction evaluation and language switching without page errors. This is not a public HTTP or CDN check; that is handled by the new post-deploy job.
