# 《对门也在听》授权范围与来源

项目作者署名为 [mengruotan-cloud](https://github.com/mengruotan-cloud/second-court-1987)。同一个文件中可以同时有程序、剧情文字和第三方数据。按所使用的内容区分授权。

| 内容 | 许可与范围 |
| --- | --- |
| 自编 C++、C#、Python、脚本、网页程序、界面实现、着色器和工具 | [MIT](LICENSE)。同时适用于程序的 WebAssembly 和 Windows 二进制形式。分发时保留版权与许可声明。 |
| 原创剧情、台词、字幕、玩法文字、文档正文、场景造型、贴图、门牌图标、图像、录音、音效和演示片 | [CC BY 4.0](LICENSES/CC-BY-4.0.txt)。准许分享、改编及商业使用，按[许可](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)署名并说明是否修改。剧情文本即使放在头文件或脚本中也属于这一类。 |
| 第三方程序、数据、参考文献及其标识 | 继续适用各自的原许可或权利声明。上述两项项目授权不延伸到这些内容。 |

可使用这条署名并按实际情况补充改动说明。

> 《对门也在听》 / Second Court 1987 · [mengruotan-cloud](https://github.com/mengruotan-cloud/second-court-1987) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

## 随项目一起分发的内容

- [Three.js r180](https://github.com/mrdoob/three.js/tree/r180) 的渲染代码随 HTML 及内嵌它的 Windows 程序分发。[原始 MIT 声明](SecondCourt/ThirdParty/three-LICENSE.txt)也包含在离线页面里。
- [Flash.ies](SecondCourt/SourceArt/Flash.ies) 来自 [Three.js r180 的 IES 示例](https://github.com/mrdoob/three.js/blob/r180/examples/ies/1a936937a49c63374e6d4fbed9252b29.ies)。保留了原始文件头、Efficient Lighting Systems 灯具信息和 LightLab International 报告号 LL20433-R01-S1。手电采用其归一化采样作为现代光学参考。使用该数据时请保留其来源和原声明。
- 普通话磁带使用合成的虚构角色声音。授权对象是最终录音和项目中的音效。仓库与发行包均不含声线模型、生成账户、请求标识或访问凭据。文字道具是按脚本绘制的图像，未分发操作系统字体文件。

## 自行构建时使用的工具

- Unreal Engine 的引擎代码与编辑器由使用者[另行取得](https://www.unrealengine.com/download)，适用 [Epic 的许可](https://www.unrealengine.com/eula/unreal)。这里提供项目代码、配置、导入脚本和美术资源。
- [Blender](https://www.blender.org/)、[Zig](https://ziglang.org/)、[Node.js](https://nodejs.org/)、Python、Windows .NET Framework、FFmpeg、Chrome 和 Edge 均未随项目捆绑。运行时使用本机浏览器。
- Node 工具和依赖版本见 [package-lock.json](SecondCourt/package-lock.json)，Python 依赖见 [requirements-art.txt](SecondCourt/requirements-art.txt) 与 [QA/requirements.txt](SecondCourt/QA/requirements.txt)。构建和测试环境各自安装依赖。
- 年代资料及调查来源见[制作手册](SecondCourt/制作手册.md)。厂名、人物、回执制度和事故为虚构。
