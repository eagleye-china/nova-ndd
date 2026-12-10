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
git tag v0.2.1
git push origin v0.2.1
```

> **版本口径（2026-12-09 21:1x 校准）**：`0.1.0` 是历史脚手架；**`0.2.0` 已发布**
> （`ea35b49` + tag `v0.2.0` + PyPI）。但已上传产物内 `__about__.py` 仍是 `0.1.0`
> —— 双真相源漏改，PyPI 同版本不可重传，**下一版应为 `0.2.1`** 以修正。
> 工作树已改为 `dynamic = ["version"]` → `__about__` 单点真相源；发版前务必核验
> wheel 内 `METADATA Version` 与包内 `__version__` 一致。升版 / tag / PyPI 须明示。
