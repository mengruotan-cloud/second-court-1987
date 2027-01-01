# 对门也在听 · Second Court 1987

**一款以 1987 年冬天的中国单位家属楼为舞台的第一人称心理恐怖游戏。**

母亲今晚出不了院。你回到北岭量具厂家属二舍，替她找一张迟交了六年的回执。对门在踩缝纫机。脚踏板一停，整层人都在等你动门把手。

> 听见对门停了针，先把门带上。等她接着踩，你再出去。

[**下载 Windows 单文件版**](https://github.com/mengruotan-cloud/second-court-1987/releases/download/v1.0.0/SecondCourt.exe)　·　[**下载离线 HTML**](https://github.com/mengruotan-cloud/second-court-1987/releases/download/v1.0.0/House307.html)　·　[**下载完整制作包**](https://github.com/mengruotan-cloud/second-court-1987/releases/download/v1.0.0/SecondCourt-1.0.0-full.zip)　·　[全部发行文件](https://github.com/mengruotan-cloud/second-court-1987/releases/tag/v1.0.0)

![三〇七的木门、暖气片和录音机，母亲的第一句叮嘱](docs/begin.jpg)

## 今晚先回三〇七

Windows 用户可以把 `SecondCourt.exe` 放在桌面，双击绿色「307」门牌。也可以下载 `House307.html`，用 Chrome 或 Edge 打开。两种版本都能离线玩，推荐戴耳机。点击 **走进三〇七**。第一次可以先关着灯，等听清对门的脚踏声，再把光照到床边的蓝布帘上。

- 按 **WASD** 行走，按住 **Shift** 放轻脚步，**C** 蹲下。左键按住把手拖动门扇，可以只留一条缝。关严门后，贴近门板按住右键看猫眼。
- **F** 开关手电，**G** 或滚轮调焦，**L** 只切换当前区域的灯。标题页可以关闭日光灯微闪。
- **Tab** 翻随身簿，**H** 提示下一步，**P** 暂停并保存。换浏览器、换文件位置或从 HTML 换到 EXE 之前，建议在设置里导出进度。
- 三层楼、七段调查、四种回执处理方式、两条可选调查和一段可操作的尾声。全程有中文字幕，关键声音也有文字提示。含烟道事故的回忆、被邻居窥听的情节和突发响动。

[无剧透操作说明](试玩与制作说明.md)　·　[九处灯光对比](https://github.com/mengruotan-cloud/second-court-1987/releases/download/v1.0.0/SecondCourt-Lighting.html)　·　[场景演示 MP4](https://github.com/mengruotan-cloud/second-court-1987/releases/download/v1.0.0/SecondCourt-Trailer.mp4)　·　[SHA-256 校验表](https://github.com/mengruotan-cloud/second-court-1987/releases/download/v1.0.0/SHA256SUMS.txt)

| 只留窗光 | 手电照门 | 走廊亮灯 |
|:---:|:---:|:---:|
| ![窗光下的家属楼](docs/hallDark.jpg) | ![手电筒照着门框](docs/hallFlash.jpg) | ![打开走廊灯](docs/hallLit.jpg) |

## 选一个版本

| 文件 | 用途 |
| --- | --- |
| [SecondCourt.exe](https://github.com/mengruotan-cloud/second-court-1987/releases/download/v1.0.0/SecondCourt.exe) | Windows 单文件版，内嵌完整离线页面。首次启动会校验并释放到本机用户目录，通过已安装的 Chrome 或 Edge 打开独立窗口。需要 .NET Framework 4.8 和约 150 MB 可用空间。未做代码签名。 |
| [House307.html](https://github.com/mengruotan-cloud/second-court-1987/releases/download/v1.0.0/House307.html) | 包含程序、场景、材质、普通话配音与音效。需要 WebGL 2 与 WebAssembly。用外接鼠标体验最好。 |
| [SecondCourt-1.0.0-full.zip](https://github.com/mengruotan-cloud/second-court-1987/releases/download/v1.0.0/SecondCourt-1.0.0-full.zip) | **完整制作包**。解压后直接运行中文文件名的游戏，或在 `模型/` 里打开 Blender、FBX 和 GLB 文件。还含完整工程、源码、预先还原的 UE 数据、灯光对比、演示片和校验表。 |
| 本仓库与 GitHub 自动生成的 Source code | 可编辑的程序、全部构建脚本、几何流、贴图、音频、测试、配置和手册。这里可以独立重建游戏。成品与三种大型导出模型放在上面的完整制作包。 |

Windows 单文件版和 HTML 共享 WebGL 2 渲染及 C++ 编译出的 WebAssembly 游戏逻辑。另附 **UE 5.4 源工程**。已验证源码与几何数据、独立逻辑、模型回读、浏览器流程及存档。尚未在 Unreal Editor 中执行 UBT/UHT 编译、资源导入、PIE、打包或硬件光追画面验收。

## 从源码运行

保留仓库根目录和 `Windows/`。以下命令用于 Windows PowerShell，参考环境为 Python 3.12、Node.js 25 及 npm。预生成的几何和 WASM 已在 Git 内，快速构建无需启动 Blender、Zig 或 UE。

```powershell
git clone https://github.com/mengruotan-cloud/second-court-1987.git
Set-Location second-court-1987
python -m venv .venv
$Python = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $Python -m pip install -r .\SecondCourt\requirements-art.txt
npm.cmd ci --prefix .\SecondCourt
.\SecondCourt\BuildPlayer.ps1 -UsePublishedGeometry -Python $Python
& $Python .\Windows\build.py
Start-Process .\SecondCourt\Saved\Portable\SecondCourt.exe
```

- 只要浏览器版时，可直接打开 `SecondCourt/Saved/Portable/House307.html`。上面的最后两行专用于 Windows EXE。它用系统自带的 .NET Framework C# 编译器编译，并自动验算内置页面。
- 有 Zig 0.14.1 时，给构建命令加 `-CompileLogic` 可从共享 C++ 重编 WASM。移除 `-UsePublishedGeometry` 可让 Blender 4.5 LTS 重建可玩场景。完整资产和测试的命令见[制作手册 · 重建与验收](SecondCourt/制作手册.md#重建与验收)，含剧透。
- 运行 `.\SecondCourt\BuildHouse.ps1 -CheckOnly` 会从 `Court.bin.zip` 解压原生几何、验证 SHA-256 并检查 UE 输入。已有本地几何时保留原件。安装引擎和 C++ 工具链后再运行 `.\SecondCourt\BuildHouse.ps1 -EngineRoot 'D:\Epic Games\UE_5.4' -Play`。
- Windows 脚本受执行策略限制时，先检查脚本内容，再按机器的管理要求运行。项目无需管理员权限。
- 已下载完整制作包时，在解压后的顶层用 Python 3.11 以上运行 `python .\SecondCourt\QA\audit.py`，可逐项复核文件、场景和嵌入资源。源码检出的测试入口见手册。

## 去哪里改

| 目标 | 入口 |
| --- | --- |
| 调查、台词、结局 | [共享逻辑](SecondCourt/SourceArt/HouseCore.h) · [夜班与尾声](SecondCourt/SourceArt/NightShift.h) · [台词](SecondCourt/SourceArt/NightText.h)。同步修改 [UE 公共头文件](SecondCourt/Source/SecondCourt/Public)。 |
| 走廊、房间、道具与声场 | [Blender 建模](SecondCourt/SourceArt/Build307.py) · [纹理](SecondCourt/SourceArt/Maps) · [录音](SecondCourt/SourceArt/Wav) · [装配与交互点](SecondCourt/QA/Tables) |
| 离线版与桌面入口 | [玩家控制](SecondCourt/SourceArt/Player/game.js) · [渲染](SecondCourt/SourceArt/Player/world.js) · [空间音频](SecondCourt/SourceArt/Player/sound.js) · [Windows 源码](Windows) |
| UE 5.4 | [项目文件](SecondCourt/SecondCourt.uproject) · [C++ 模块](SecondCourt/Source) · [编辑器导入](SecondCourt/Editor/ImportHouse.py) · [配置](SecondCourt/Config) |
| 回归与验收 | [完整路线](SecondCourt/QA/Reports/Campaign.log) · [共享逻辑实测](SecondCourt/QA/Reports/SharedCpp.log) · [模型验收](SecondCourt/QA/Reports/Geometry.json) · [测试代码](SecondCourt/QA) |

## 开源许可

原创代码按 [MIT](LICENSE) 发布。原创剧情、台词、美术、模型、音频和演示按 [CC BY 4.0](LICENSES/CC-BY-4.0.txt) 发布，可署名后改编和商用。第三方内容保留原许可。分发前请查看[署名示例与第三方声明](THIRD_PARTY_NOTICES.md)。

## 反偷懒自检

- 黑暗容易让线索失去可读性。可以在同一机位检查窗光、手电和分区灯，另有近照、释文、微闪开关与关键声音字幕。
- 用自动路线估算首玩时长容易误导。制作手册分别列出脚本已知谜底的路程、计时和可选调查，尚无真人首玩时长统计。
