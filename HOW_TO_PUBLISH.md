# 🚀 How to Publish to PyPI (Trusted Publishing)

本项目已自动配置了 **OIDC Trusted Publishing**（免密安全发版）。
你不需要在 GitHub 里存任何密码（API Token），只需在 PyPI 网页端完成一次绑定:

1. 登录 PyPI，访问 [Publishing 设置页](https://pypi.org/manage/account/publishing/)。
2. 找到 **"Add a new pending publisher"** 并填写以下信息（请严格区分大小写）:
   - **PyPI Project Name**: `nova-ndd`
   - **Owner**: `eagleye-china`
   - **Repository name**: `nova-ndd`
   - **Workflow name**: `publish.yml`
   - **Environment name**: `pypi`
3. 点击保存。

完成上述配置后，在本地打上 Git Tag 并推送，或者直接在 GitHub Actions 页面手动触发，即可全自动发版:

```bash
git tag v0.1.0
git push origin v0.1.0
```

> **版本口径（2026-12-09）**：`0.1.0` 是历史脚手架版本。当前工作树已改为「NDD 治理核心」，
> 属身份变更，建议随下一次发布定为 **`0.2.0`**（与 `nova-idd` 的 0.1.0→0.2.0 同款处理）。
> 升版 / tag / PyPI 均属发布决策，须明示后执行，实施阶段不擅自改动 `__version__`。
