# Bounded integrity review — 2026-12-06

Reviewed commit: `63584d5d02cb979077e9b8988d1d5577a5ec2f7b`.

Disposition: PARTIAL_RESULT; no public release or independent acceptance.

Seven files were retrieved in base64 form, decoded, and independently hashed using a SHA-256 implementation that passed the standard "abc" known-answer check. All seven digests matched the historical TRANSFER_MANIFEST.sha256.

| Path | Bytes | SHA-256 |
| --- | ---: | --- |
| studies/IMG-6539/preserved-sources/IMG_6539.JPG | 413226 | 512213996aebff99e479c04132bace5cc220019a6d591b5f8eb79f6657922258 |
| studies/IMG-6539/evidence/embedded-color-profile.icc | 456 | 12afb4d9953adee0607d347daee5b78b18d6b3cab2d572b88970703f5edb37bc |
| instruments/spatial-analysis/research-srgb-profile.icc | 588 | 4c989a9f87f925a5637ad4a046fab193608ac61b1975d94ddcb1115a7048d299 |
| studies/IMG-6539/workflow-reference/visual-workflow-operational-specification(1).zip | 19120 | 2a0961a3c61602b9d4dd4401389ca6f69f0b3b79a18b63db55db8843e2bf2c5f |
| specifications/VISUAL_WORKFLOW.md | 22775 | c581a669721c75f6664204e79397e5367891062f00b6b8b22d4281389919e6bb |
| specifications/VISUAL_WORKFLOW.json | 42069 | e3a9d36e62297ca3f37b2c44202a5b2cff557fbffb3d19ed94aed9ff4e6d5d5a |
| specifications/MANIFEST.sha256 | 172 | 3295dd0c094eb2ef81aff68370798782cb95eda2c09acada3a6aa3dd5a211cc6 |

JPEG header inspection before scan data found JFIF and ICC application segments, with no EXIF segment detected. This is not a comprehensive privacy or hidden-data analysis.

ICC header lengths, signatures and tag bounds were checked; the research profile identifies itself as "sRGB built-in" and carries the copyright notice "No copyright, use freely". The preserved source profile identifies itself as "sRGB" with notice "Google Inc. 2016". These are embedded statements, not independently established licensing authority. Preserve third-party notices and review their actual terms.

The nested archive's central directory declared three unencrypted members, the Markdown and JSON workflow specifications and the manifest. Decompressed member bytes have not been verified.

The three pinned governance references in PROGRAMMING_PROFILE.md were successfully retrieved. Their reported blob identifiers: human doctrine a0bb4827c3eb8452f29f7c80c0a7f8d140b0d0e5; invariants 4358b55ccbaa8ba5a3d8b34884dddcc588cb3a60; sentinel registry 857d855c8b502ac89b0d6bfbfde4fdaeec4a3ef3.

Remaining: other transfer-manifest entries, complete binary examination, third-party rights and study admission, fresh runtime qualification, editorial projection and release acceptance. No source or historical manifest changed.
