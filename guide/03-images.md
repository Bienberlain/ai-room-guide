# 03　同一间书房，为什么要保留两张图

[回到首页](../README.md) · [上一章](02-room.md) · [下一章，交互导览](04-product.md)

| Blender 日间渲染 | 参考左图生成的 AI 写实效果 |
| --- | --- |
| [![模型原图](../docs/img/full-day.jpg)](../docs/img/full-day.jpg) | [![AI 写实效果图](ai-day.webp)](ai-day.webp) |

点开大图，先看左边的窗框和画框，再看椅背织物、桌沿圆角和花瓶里的叶片。AI 把木纹和布料做得更像照片，也重新解释了叶簇、桌沿、矮柜上书的封面和地面光斑。两张图都没有拍摄真实房屋。左图可回到模型看物体坐标，右图用来判断视觉倾向。任何一张透视图都不适合直接量尺。

## 四种图分别回答四个问题

| 资料 | 回答的问题 | 做法 |
| --- | --- | --- |
| 现场照片 | 这里现在有什么 | 保留原片在私有目录，标站位和拍摄阶段。临时保护物不进成品 |
| 方案概念图 | 喜不喜欢这种布置 | 先做 A、B 两种，允许比较造型。没通过时不改正式模型 |
| Blender 建模图 | 当前版本到底摆了什么 | 以已确认模型为准，固定相机、焦距、画幅和可见集合，逐个状态渲染 |
| AI 写实效果图 | 这种材质、光和氛围看起来怎样 | 每张绑定自己的模型底图。若生成时改动了布局，就退回重做或弃用 |

## 一次可以照做的图生图

1. 打开一个支持上传参考图并编辑图片的 AI 工具，本次示范用 ChatGPT 内置图片生成。上传本仓库的 [full-day.jpg](../docs/img/full-day.jpg)。只交这一张，避免它把上次的方案带进来。
2. 和图片一起发下面这段。这个版本是本练习实际发送的提示词。原工程里，会按每个机位重写物件清单。

> 只编辑输入的这张虚构书房的 Blender 日间渲染图。输出一张同样横向 16:9 满幅、写实室内摄影质感的照片式 AI 效果图。严格保持原图构图、机位、画幅边缘、窗框竖梃、透视消失点、墙面与踢脚、橡木板铺设方向、桌椅比例、黑色屏幕、键盘、鼠标、黄铜球灯、两摞书、四扇矮柜门、陶瓶绿枝和赭色抽象挂画的形状、数量、颜色、位置及遮挡关系。保留原来的日间窗光方向、墙上和地面的光斑形状。只细化布艺橄榄绿椅背的织纹、橡木桌和矮柜的天然毛孔与木纹、哑光漆墙的细微质感、玻璃灯罩和金属的反射、物品接触阴影。不要改变家具、扩大房间或改变焦距，不加人物、文字、水印、外景、装饰、线缆或边框。

3. 把输出单独保存。把两幅图按相同显示宽度摆在一起，先比大形，再看细节。不要为了让边缘重合而局部拉伸图片。
4. 逐项记结果。此例模型图为 1600 × 900，AI 图为 1672 × 941，独立保存为 WebP。尺寸接近、画幅相似都不保证每个像素一致。
5. 切换成夜晚或空房时，重新上传对应底图。手里只有日间家具图时，其他状态就只展示 Blender。示例网页因此保留四张纯模型对照，AI 图放在本章单独看。

## 真正返工过的两个细节

**砖缝。** 原项目要求砖缝和砖面同色齐平。AI 为了增强真实感又画上了深网格。先回到模型确认铺法和填缝设置，再做局部修正。下面是可复用的改写版。

> 只处理画面中裸露的石材地砖区域，让填缝接近砖面颜色、齐平。保留天然石纹、阴影、反射、排水格栅、柜门分缝、地毯边缘和其他房间的木地板。不要全图磨皮，也不要替换整块地面。

**同一房间，两套画面。** 原导览和图册曾有相近的厨房机位，桌面物品却不同。按房间名配对，会让杯子或柜门凭空出现。后来按具体底图绑定，图册也单独出图。离线版本的生成记录里，主导览用了 130 张，图册有 45 个位置，其中 1 张共用，所以独立 AI 图是 174 张。这个统计属于当时的离线工程，和后来访客页面上能切换的状态数量不同。

## 一张图的验收单

- [ ] 原模型版本和参考图能找到，机位、光照、家具、窗帘、柜门状态都写清了。
- [ ] 画幅四边、窗框竖线、墙角、门洞和固定柜分格没有明显漂移。
- [ ] 桌椅脚数量、物件朝向、遮挡关系、镜面与透明玻璃符合底图。
- [ ] 没有新增人物、窗外地标、文字、私人物品或不存在的灯。
- [ ] 确认差别主要是质感。改变门窗、家具位置或通道的图不得充当实物依据。
- [ ] 页面写明「AI 效果图」，并提供回到建模图的入口。模型改了就让旧的 AI 配对失效。

## 界面也可以先生图

原项目先分别画建筑首页、室内页和次级视图，比较留白、线条和操作层级，再把控件写成可以点击的网页。本练习也先出一张布局参考。下面是本次界面草图使用的完整指令，实际网页中换入了上面脚本重建的房间。它与概念稿的相机和陈设有差别。

<details>
<summary>展开界面提示词</summary>

UI mockup only. Produce one complete desktop screenshot at 3:2 of a simple Chinese teaching demo, no browser chrome. An editorial, warm white (#faf9f5) gallery with generous 6% side gutters. One horizontal header with large elegant Chinese Songti serif heading "窗边书房" aligned left, and small text "虚构案例   /   Blender" at right. Directly under this, a single big precisely aligned 16:9 landscape Blender room render with square corners and NO overlay: sunny small study, light oak floor, white walls, a large rectangular window divided in two on the left wall with soft white sky, a central freestanding mid-century oak desk, black monitor with muted dark screen, olive green upholstered chair, warm globe desk lamp, simple low oak sideboard and minimalist framed abstract terracotta artwork on back wall, realistic soft daylight. Under the image one horizontal row only, aligned left with pairs of text buttons '布置后' '空房' and '日间' '夜晚' with subtle vertical divider. Selected first item in each group is dark charcoal with thin black underline. Right aligned small link "查看平面图 ↗". No other text, icons, labels, overlays, logos, badges, pills, cards or sections. Refined thin hairlines, black typography. The page will be implemented as a static HTML teaching example with native controls, final image replaced by real Blender renders of a fictional room, two times two states; mobile will simply reflow the control row.

</details>

[下一步，把图片和模型组织成可用的网页 →](04-product.md)
