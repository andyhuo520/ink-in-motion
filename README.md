# 万物入画 · Ink in Motion

**简体中文** · [English](README.en.md)

一只小企鹅追着信滑过青花盘。它伸鳍勾住金线，坚硬的瓷鳍从尖端开始，一针针织成了柔软的丝绣。

**[▶ 观看《见字如面》](https://andyhuo520.github.io/ink-in-motion/#penguin)**　·　[安装与使用](#start)　·　[下载 Skill](https://github.com/andyhuo520/ink-in-motion/releases/latest/download/ink-in-motion.zip)　·　[材质融合示例](examples/penguin/)

给出一个生肖、动物、校名或城市，万物入画会围绕主角的动作设计故事和转场。默认横屏 16∶9，45 秒含片尾。可以直接制作成片，也可以只取分镜或生成提示词。

| 视频版本 | 模型 | 分辨率 | 试试这样说 |
|---|---|---|---|
| 默认版 | HappyWan | 720p | 做一支《金猪纳福》，片尾只写一列行楷。 |
| 精品版 | 可灵 4.5 Preview | 1080p | 精品版，龙。让它追着朱砂珠穿过绣面。 |

## [短片集 · 20 支](https://andyhuo520.github.io/ink-in-motion/)

### 见字如面 · 材质融合 · 45 秒

[![金线牵住企鹅的鳍尖，鳍根仍是青花瓷](docs/stills/penguin.jpg)](https://andyhuo520.github.io/ink-in-motion/#penguin)

[▶ 播放全片](https://andyhuo520.github.io/ink-in-motion/#penguin)　·　[查看 9 张关键帧与 8 段提示词](examples/penguin/)　·　[下载手动包](https://github.com/andyhuo520/ink-in-motion/releases/latest/download/penguin-manual.zip)

试着在第 14 秒暂停，看看瓷光和针脚怎样在同一只鳍上相接。全片由漆入瓷、由瓷入绣，越过剪纸桥后踏墨归来。最后约 9.33 秒保留原版折纸小企鹅和行楷落款。这是一支非官方创意短片。

> 像《见字如面》那样，只让墨虾触到绣线的那一截虾须变成金丝。保留原来的水墨片尾。

[材质融合](skills/ink-in-motion/references/material.md) 可以只用一次。若主角必须保真，可让触到的纸或线发生变化。只换地点、借运镜或改落款时跳过。

### 金猪纳福 · 45 秒

[![金猪纳福](docs/stills/pig.jpg)](https://andyhuo520.github.io/ink-in-motion/#pig)

[▶ 播放全片](https://andyhuo520.github.io/ink-in-motion/#pig)　·　[查看 5 张底图与逐段提示词](examples/pig/)

《金猪纳福》采用 MJ 底图和 HappyWan 720p。前四段共用相邻交接帧，最后一段只给首帧，留出小猪拱开石榴的动作空间。

### 玉兔、墨虾与游龙

| [![玉兔迎春](docs/stills/spring.jpg)](https://andyhuo520.github.io/ink-in-motion/#spring)<br>**[玉兔迎春](https://andyhuo520.github.io/ink-in-motion/#spring)** · 45 秒 | [![一跃生花 · 墨虾](docs/stills/shrimp.jpg)](https://andyhuo520.github.io/ink-in-motion/#shrimp)<br>**[一跃生花 · 墨虾](https://andyhuo520.github.io/ink-in-motion/#shrimp)** · 30 秒 | [![龙腾四海](docs/stills/dragon.jpg)](https://andyhuo520.github.io/ink-in-motion/#dragon)<br>**[龙腾四海](https://andyhuo520.github.io/ink-in-motion/#dragon)** · 45 秒 |
|:---:|:---:|:---:|
| [![小兔点春灯](docs/stills/lantern.jpg)](https://andyhuo520.github.io/ink-in-motion/#lantern)<br>**[小兔点春灯](https://andyhuo520.github.io/ink-in-motion/#lantern)** · 45 秒 | [![春归 · 纸上灯河](docs/stills/rabbit.jpg)](https://andyhuo520.github.io/ink-in-motion/#rabbit)<br>**[春归 · 纸上灯河](https://andyhuo520.github.io/ink-in-motion/#rabbit)** · 45 秒 | [![一跃生花 · 琉璃虾](docs/stills/gold.jpg)](https://andyhuo520.github.io/ink-in-motion/#gold)<br>**[一跃生花 · 琉璃虾](https://andyhuo520.github.io/ink-in-motion/#gold)** · 30 秒 |

### 从宣纸到实物

| [![鹤舞朝阳](docs/stills/crane.jpg)](https://andyhuo520.github.io/ink-in-motion/#crane)<br>**[鹤舞朝阳](https://andyhuo520.github.io/ink-in-motion/#crane)** · 45 秒 | [![三阳开泰](docs/stills/goat.jpg)](https://andyhuo520.github.io/ink-in-motion/#goat)<br>**[三阳开泰](https://andyhuo520.github.io/ink-in-motion/#goat)** · 45 秒 | [![一马当先](docs/stills/horse.jpg)](https://andyhuo520.github.io/ink-in-motion/#horse)<br>**[一马当先](https://andyhuo520.github.io/ink-in-motion/#horse)** · 45 秒 |
|:---:|:---:|:---:|
| [![鹿报平安](docs/stills/deer.jpg)](https://andyhuo520.github.io/ink-in-motion/#deer)<br>**[鹿报平安](https://andyhuo520.github.io/ink-in-motion/#deer)** · 45 秒 | [![一跃生花 · 双题](docs/stills/shrimp-text.jpg)](https://andyhuo520.github.io/ink-in-motion/#shrimp-text)<br>**[一跃生花 · 双题](https://andyhuo520.github.io/ink-in-motion/#shrimp-text)** · 30 秒 | [![小羊把太阳拆了 · 点日](docs/stills/sun.jpg)](https://andyhuo520.github.io/ink-in-motion/#sun)<br>**[小羊把太阳拆了 · 点日](https://andyhuo520.github.io/ink-in-motion/#sun)** · 45 秒 |

### 辞旧迎新与生肖贺岁

| [![一线迎春 · 马羊接力](docs/stills/relay.jpg)](https://andyhuo520.github.io/ink-in-motion/#relay)<br>**[一线迎春 · 马羊接力](https://andyhuo520.github.io/ink-in-motion/#relay)** · 45 秒 | [![一线迎春 · 快剪](docs/stills/relay-fast.jpg)](https://andyhuo520.github.io/ink-in-motion/#relay-fast)<br>**[一线迎春 · 快剪](https://andyhuo520.github.io/ink-in-motion/#relay-fast)** · 30 秒 | [![龙腾四海 · 龙年大吉](docs/stills/dragon-credit.jpg)](https://andyhuo520.github.io/ink-in-motion/#dragon-credit)<br>**[龙腾四海 · 龙年大吉](https://andyhuo520.github.io/ink-in-motion/#dragon-credit)** · 45 秒 |
|:---:|:---:|:---:|
| [![三阳开泰 · 羊年大吉](docs/stills/goat-credit.jpg)](https://andyhuo520.github.io/ink-in-motion/#goat-credit)<br>**[三阳开泰 · 羊年大吉](https://andyhuo520.github.io/ink-in-motion/#goat-credit)** · 45 秒 | [![小羊 · 剪纸](docs/stills/sun-first.jpg)](https://andyhuo520.github.io/ink-in-motion/#sun-first)<br>**[小羊 · 剪纸](https://andyhuo520.github.io/ink-in-motion/#sun-first)** · 20.5 秒 | [![小羊 · 山水长卷](docs/stills/sun-before.jpg)](https://andyhuo520.github.io/ink-in-motion/#sun-before)<br>**[小羊 · 山水长卷](https://andyhuo520.github.io/ink-in-motion/#sun-before)** · 45 秒 |

<a id="start"></a>

## 安装与使用

### 1. 连接 Renoise MCP

自动生成默认使用 **Renoise MCP**。首次使用请打开 [Renoise MCP 安装页](https://renoise.ai/mcp?utm_source=berryxia&utm_medium=skill&utm_campaign=ink-in-motion)，选择所用客户端并登录。已连接且能查询生成模型的用户可以直接安装 Skill。只想自己生成素材，可跳到 [手动模式](#manual)。

**Codex** 用户在终端添加官方插件市场。

```sh
codex plugin marketplace add renoise-ai/renoise-plugins-official
```

重启桌面应用，打开「插件」，在 Renoise 市场安装 `renoise`，按页面提示登录。

**Claude Code** 用户运行以下两条命令。

```sh
claude plugin marketplace add renoise-ai/renoise-plugins-official
claude plugin install renoise@renoise-plugins-official
```

在 Claude Code 中输入 `/mcp`，选择 `plugin:renoise:renoise`，在浏览器完成登录。其他客户端请参阅 [Renoise 官方安装指南](https://renoise.ai/mcp?utm_source=berryxia&utm_medium=skill&utm_campaign=ink-in-motion)。

### 2. 安装万物入画

下载 [ink-in-motion.zip](https://github.com/andyhuo520/ink-in-motion/releases/latest/download/ink-in-motion.zip) 并解压。把含有 `SKILL.md` 的整个 `ink-in-motion` 文件夹放入所用客户端的技能目录，重新打开会话。

| 客户端 | 安装后的文件位置 |
|---|---|
| Codex | `~/.agents/skills/ink-in-motion/SKILL.md` |
| Claude Code | `~/.claude/skills/ink-in-motion/SKILL.md` |

也可以从 [源码目录](skills/ink-in-motion/) 复制完整文件夹。使用 Git 时，下面的命令只取主分支，跳过影片文件。

```sh
git clone --depth 1 --single-branch --branch main https://github.com/andyhuo520/ink-in-motion.git
mkdir -p ~/.agents/skills
cp -R ink-in-motion/skills/ink-in-motion ~/.agents/skills/
```

### 3. 说出你想拍的那一幕

> 用万物入画做一只小猪。宣纸起笔，让它穿过瓷盘、绣花和剪纸窗，最后只题「金猪纳福」。

| 想做什么 | 可以这样说 |
|---|---|
| 传统生肖 | 龙。让它追着朱砂珠穿过绣面，片尾写「龙腾四海」。 |
| [醒春版](skills/ink-in-motion/references/awakening.md) | 醒春版，猪。让它从年画木版里醒来，拱通一道春水，再回到木版。 |
| [材质融合](skills/ink-in-motion/references/material.md) | 让墨虾跃入青花盘，虾须勾住绣线后，从头到尾逐节织成金线虾。 |
| 保持原材质 | 全程保留吉祥物的漆面，只让它拉住的绣线编成桥。 |
| 只借一种手法 | 保留现有故事，只借《醒春》中间音乐退下、角色相互回应的节奏。 |
| 萌兔新春 | 用那只绒兔做《玉兔迎春》，让它敲鼓催花。 |
| 节日动物 | 来一只圣诞麋鹿，让它把星星送上树梢。 |
| 辞旧迎新 | 马和羊用一团红线接力，做成 30 秒快剪。 |
| 校园 | 按我提供的校名查找学校特色，让吉祥物穿过图书馆，加双语标注。 |
| 文旅 | 从当地早餐出发，串起河边的老桥和博物馆的藏品。 |
| 品牌 | 用附件里的品牌色和标志，只改最后两秒，保留原声。 |
| 控制预算 | 先报整片积分，不提交任务。只比较能用首尾帧的 720p 模型。 |

只给生肖或动物时，默认走宣纸起笔、实物微距、回画题字的路线。萌化、节庆、双语、校训、品牌与署名都可以单独选择。学校资料优先取自官网，找不到可靠校徽时可以提供原图或省去标志。

[《一拱春来》45 秒示例分镜](skills/ink-in-motion/references/awakening-pig.md) 展示怎样把一个鼻尖动作接到整片田野。这个可选版本从 [《醒春》](https://x.com/550668700Nie/status/2133721544505581933) 的叙事与运镜获得灵感，保留经典水墨默认版。

### 费用与画质

- 优先复用已有素材。需要底图时按材质和角色要求选 MJ 或 GPT Image。默认使用 HappyWan 720p。只有选择精品版或指定可灵 4.5 时才用可灵 4.5 Preview 1080p。也可明确指定其他模型。
- 生成前列明模型、时长和预计积分。若指定的画质和模型不兼容，会列出可选方案与价差，等你选择。只改字幕或落款时直接处理已有影片。
- 《见字如面》用 GPT Image 补了七张关键帧。HappyWan 720p 新生成 36 秒视频，实付 648 积分，剪至 856 帧后接回原片末尾 224 帧。
- 《金猪纳福》的视频生成实付 810 积分，含先行样片，复用已有底图。价格以当次服务报价为准。放映页统一提供 720p 视频。

<a id="manual"></a>

## 手动模式

没有安装或无法连接 MCP 时，Skill 会先给安装入口，并在当次对话交付可复制的手动生成材料。也可以直接说「只给我手动包，不联网」。

可先试 [《见字如面》的瓷转绣](examples/penguin/)，或下载 [《金猪纳福》手动包](https://github.com/andyhuo520/ink-in-motion/releases/latest/download/pig-manual.zip) 和 [《鹤舞朝阳》手动包](https://github.com/andyhuo520/ink-in-motion/releases/latest/download/crane-manual.zip)，按[仙鹤示例](examples/crane/)分四段制作。以下以金猪为例。

1. 打开 [《金猪纳福》手动包](examples/pig/)，保存 K0 至 K4 五张底图，或使用对应提示词重新生成。
2. 在 HappyWan 中选择 720p，按表依次提交五段，每段 9 秒。前四段传入相邻的首尾帧，最后一段只传 K4 作首帧。
3. 把五段视频交回助手，说明「合成 45 秒，石榴裂开后竖写金猪纳福」。自行剪辑时先去掉接缝的重复帧，再按动作微调节奏。

导出手动包不消耗生成积分。自行选用的外部平台可能另行收费。本地合片需要 Python 3.10+、FFmpeg 与 ffprobe，书法题字另需 Pillow、NumPy、Fontconfig 和合适的中文字体。详见 [制作说明](skills/ink-in-motion/references/production.md) 和 [手写落款](skills/ink-in-motion/references/ink.md)。

---

ByBerryxia · [万物入画放映页](https://andyhuo520.github.io/ink-in-motion/)
