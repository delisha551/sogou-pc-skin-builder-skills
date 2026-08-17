# 搜狗 PC 输入法皮肤构建技能

本项目用于设计、制作、打包和验证搜狗 PC 输入法静态及动态皮肤，包含人工智能辅助制图、无法直接制图时的提示词交接、SkinEditor 参数配置、SSF 检查工具以及完整的静态皮肤样品。

## 项目结构

```text
skill/
  sogou-pc-skin-builder/       # 完整、可迁移的技能目录
examples/
  深海蓝灵-静态皮肤-v1/         # 静态皮肤样品、源素材和质量检查文件
README.md
LICENSE
ASSET_NOTICE.md
```

技能入口为 [`skill/sogou-pc-skin-builder/SKILL.md`](skill/sogou-pc-skin-builder/SKILL.md)。安装到其他平台时，必须同时保留同目录下的 `references/`、`assets/` 和 `scripts/`。`agents/openai.yaml` 是可选的 Codex 界面元数据，不支持该格式的平台可以忽略。

## 主要能力

- 制作静态、动态和混合型搜狗 PC 输入法皮肤
- 合成 H1、H2、V1、V2 和人物型状态栏素材
- 处理透明画布、拉伸安全区、蒙版、文字边距和图标状态
- 在模型无法直接生成图片时，提供可用于生产的提示词、尺寸、裁剪锚点和透明处理参数
- 检查旧版 ZIP 格式 SSF、确定性打包资源并验证本地交付文件
- 提供 SkinEditor 图片导入、字体颜色、拉伸区域、文字边距和状态按钮坐标说明
- 使用 `generation-ready`、`asset-ready`、`editor-ready`、`SSF-structurally-verified` 和 `runtime-verified` 区分不同完成程度，避免把提示词或说明误报为已完成皮肤

## 安装技能

复制完整目录：

```text
skill/sogou-pc-skin-builder
```

将其放入目标平台的技能目录。如果目标平台只接受一个指令文件，可以把 `SKILL.md` 作为入口，但仍需保证其中引用的配套资源可以通过相同的相对路径访问。

## 样品项目

`examples/深海蓝灵-静态皮肤-v1` 包含生成母版、精确尺寸的编辑器素材、蒙版、状态图标、可编辑的旧版 SSF、本地交付文件、构建脚本和质量检查报告。

样品中的文字边距没有在所有 SkinEditor 和搜狗输入法版本中验证。正式使用前，请按照 `交付/文字对齐-请在SkinEditor中手调.md` 进行调整，并完成编辑器重新打开和搜狗输入法实际安装测试。

如需重新构建图片素材，请先安装 Python 3 和 Pillow，然后在仓库根目录运行：

```powershell
python examples/深海蓝灵-静态皮肤-v1/build_deepblue_assets.py
```

搜狗皮肤编辑器和搜狗输入法属于 Windows 应用程序，本仓库不提供这些软件。

## 验证命令

```powershell
python skill/sogou-pc-skin-builder/scripts/inspect_ssf.py 皮肤文件.ssf
python skill/sogou-pc-skin-builder/scripts/validate_local_skin_kit.py 本地交付目录
```

## 许可证与素材权利

代码、技能说明、脚本、模板、配置示例和文档使用 MIT 许可证。样品中的参考图片、生成插画和皮肤素材采用单独的权利说明，详见 [ASSET_NOTICE.md](ASSET_NOTICE.md)。
