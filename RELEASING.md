# 软件发布清单与自动化流程

本文件可复用于新项目。下列路径和命令以 PDF Revision Diff 为例。每个新项目都要单独核对许可证、申请资格和签名范围。

## 发布前逐项确认

- [ ] 核对原始需求、功能边界和异常输入。保留可重复的测试。未经授权不向原需求发帖。
- [ ] 选取兼容依赖的开源协议。当前项目使用 AGPL-3.0-only。将 LICENSE、THIRD_PARTY.md、第三方声明和对应源码入口随包提供。
- [ ] 复核独立窗口、两份 PDF 拖放、键盘选取、版本交换、导出、防覆盖和隐私提示。使用模拟材料，避免个人信息和真实文稿进入仓库。
- [ ] README.md 包含中英文用途、安装卸载、调用示例、局限、界面截图、报告预览和示例 PDF。更新 CHANGELOG.md、版本号、下载链接及签名状态。
- [ ] 检查 git status 和待提交文件，排除密钥、私有资料、环境、临时文件及构建目录。检查 GitHub Actions 测试和构建日志。
- [ ] 在干净 Windows x64 环境完整解压 ZIP，保留 _internal，启动 EXE 并用两份样例完成导出。核对页码、差异和书签。
- [ ] 发布源码 ZIP、Windows 免安装 ZIP、SHA256SUMS.txt。核对 GitHub 附件摘要，下载复测。保留旧版本，修复时使用新版本号。

## 当前项目的操作步骤

1. 修改 version.py 中的 VERSION，格式为主版本.次版本.修订号。同步检查 README.md、THIRD_PARTY.md、CHANGELOG.md 里的版本和链接。按 README 的命令运行本地测试和 build.py。
2. 推送到 main。Windows tests 在推送和拉取请求上运行。进入 Actions → Windows release → Run workflow，选择 main。该手动入口只演练测试、打包、版本检查和源码归档，不签名、不发布。unsigned-build 仅供验证。
3. 完成下面的签名接入后，在通过测试的提交创建版本标签，用 git tag vX.Y.Z 和 git push origin vX.Y.Z（替换为实际版本）。仅推送 v 开头的标签触发正式流程。已有标签不要移动或重复使用。
4. 正式流程校验标签与 VERSION，测试、构建、归档后仅提交 PDFRevisionDiff.exe。负责人核对提交、工作流、产物和版本，在 SignPath 手工批准。等待上限两小时。缺少配置、拒绝、超时或验签失败均停止发布，不回退到未签名包。
5. 验证发布者、签名状态和产品版本后，工作流将已签名 EXE 装回 ZIP，再计算两份压缩包的 SHA256 并创建 GitHub Release。对下载的 ZIP 执行 Get-FileHash 文件名 -Algorithm SHA256，解压后运行 Get-AuthenticodeSignature .\PDFRevisionDiff.exe，确认 Valid 和正确签发主体。更新本地需求档案，复测链接。

## SignPath 首次接入

- [申请入口](https://signpath.org/apply) · [基金会条件](https://signpath.org/terms) · [GitHub Action](https://github.com/SignPath/github-action-submit-signing-request)
- 核实 GitHub 与 SignPath 多因素认证，提供维护人姓名、邮箱、源码、下载页、真实使用证据和自动构建记录。由本人确认行为准则及隐私同意。申请不代表获批。
- 首页和下载页须有 Code signing policy，说明作者、审查人、批准人、数据处理和签名状态。获批后更新归属说明，不给旧版本补写签名声明。
- 按基金会指引将 GitHub 仓库接入 SignPath，限制为受信任的版本标签和发布工作流。配置默认签名对象为 GitHub 制品根目录的 PDFRevisionDiff.exe，限定产品名 PDF Revision Diff 和一致版本，保留手工审批。不得代签第三方 DLL。
- 仓库 Settings → Secrets and variables → Actions。Secret 存 SIGNPATH_API_TOKEN，仅使用提交签名请求所需权限。Variables 存 SIGNPATH_ORGANIZATION_ID、SIGNPATH_PROJECT_SLUG、SIGNPATH_SIGNING_POLICY_SLUG。不要将令牌写入 Markdown、代码、日志或聊天。
- 首次正式发布前按获批证书核对签名者组织名称和默认制品配置，限制标签创建权限。发现故障先检查 Actions 和签名请求记录，修正后重跑失败任务，不跳过验签。
