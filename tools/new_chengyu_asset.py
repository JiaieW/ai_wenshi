#!/usr/bin/env python3
"""Create a WeChat-ready idiom material pack for 文史画漫."""

from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHENGYU_ROOT = ROOT / "chengyugushi"


def slugify_idiom(idiom: str) -> str:
    return re.sub(r"[\\/:*?\"<>|\\s]+", "", idiom).strip()


def next_index() -> int:
    max_index = 0
    if CHENGYU_ROOT.exists():
        for path in CHENGYU_ROOT.iterdir():
            if not path.is_dir():
                continue
            match = re.match(r"^(\d+)_", path.name)
            if match:
                max_index = max(max_index, int(match.group(1)))
    return max_index + 1


def write_text(path: Path, content: str, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise FileExistsError(f"{path} already exists. Use --overwrite to replace it.")
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def comic_yaml(prefix: str, idiom: str, pinyin: str, meaning: str, source: str) -> str:
    return f"""comic_info:
  type: "四格漫画（中文），成语故事「{idiom}」，严格按中文输出文字"
  layout: >
    整张图为1:1正方形画布，内部为2x2四分结构；
    使用“不可见的中心十字（仅构图逻辑存在）”将画面划分为左上、右上、左下、右下四个完全等大的正方形区域；
    绝对禁止绘制任何边框、分割线、白线、色块分隔；
    四格之间必须通过人物位置、留白、视线方向、构图节奏自然区分；
    保证裁切成四张图时，每张边缘都是完整画面，无任何人为边界痕迹。
  style: >
    文史画漫统一风格：Q版日式卡通插画风，精致干净线稿（clean lineart）+ 平涂上色（flat color），
    明亮克制，儿童绘本气质，适合微信公众号知识漫画。
  color_scheme: "低到中饱和、明亮、统一；根据故事朝代选择主色，不使用脏灰或高饱和撞色"
  background_style: "同一历史空间延续，仅通过镜头远近变化区分场景，禁止每格出现不同风格背景"
  consistency_rule: >
    主角、重要配角在四格中服饰、面容、发型和道具保持一致；
    对话框内只写台词，不写说话人前缀；
    角色牌只在必要时少量出现，牌内只写身份名；
    旁白与对白/内心独白分开展示。
  text_rule:
    - 只允许：旁白 + 对话气泡 + 内心气泡
    - 禁止出现标题、作者、公众号名等额外信息
    - 气泡和旁白风格保持简洁童书感
  note:
    - 成语：{idiom}
    - 拼音：{pinyin or "TODO"}
    - 释义：{meaning or "TODO"}
    - 出处：{source or "TODO"}
    - 输出前自检：不得有任何横竖分割线或拼接感

characters:
  - name: "主角"
    appearance: "TODO：固定年龄、服饰、发型、道具；四格保持一致"
    personality: "TODO：一句话概括性格"
  - name: "配角"
    appearance: "TODO：与主角区分清楚，时代服饰准确"
    personality: "TODO：一句话概括性格"

panels:
  panel1:
    description: "起：交代人物处境和历史背景"
    scene: "TODO：故事发生的同一历史空间"
    action:
      - "TODO：画面主体动作"
    expression:
      - "TODO：人物表情"
    narration: "TODO：8字以内旁白"
    dialogues:
      - speaker: "TODO"
        line_type: speech
        text: "TODO：短句对白"
    text: ""
    text_display: "旁白与对白分开；气泡只写对白原文"

  panel2:
    description: "承：矛盾或误会出现"
    scene: "TODO：延续同一空间，机位变化"
    action:
      - "TODO"
    expression:
      - "TODO"
    narration: "TODO"
    dialogues:
      - speaker: "TODO"
        line_type: speech
        text: "TODO"
    text: ""
    text_display: "TODO"

  panel3:
    description: "转：关键反转或冲突升级"
    scene: "TODO：延续同一空间，视觉焦点明确"
    action:
      - "TODO"
    expression:
      - "TODO"
    narration: "TODO"
    dialogues:
      - speaker: "TODO"
        line_type: speech
        text: "TODO"
    text: ""
    text_display: "TODO"

  panel4:
    description: "合：点出成语含义"
    scene: "TODO：收束故事，画面简洁"
    action:
      - "TODO"
    expression:
      - "TODO"
    narration: "{idiom}：{meaning or 'TODO：一句话解释成语今天怎么用。'}"
    text: ""
    text_display: "仅旁白收束，避免文字拥挤"
"""


def card_yaml(idiom: str, pinyin: str, meaning: str, source: str, example: str) -> str:
    return f"""type: 成语知识卡视觉设计提示词（文史画漫品牌版）

meta:
  platform: 微信公众号
  brand: 文史画漫
  ratio: 2:3
  visual_lock: enabled
  layout_lock: strict

prompt: >
  设计一张「文史画漫」高端知识型成语信息卡，主题为【{idiom}】，
  用于微信公众号发布，竖版2:3构图，蓝白玻璃拟态 + editorial 排版体系。

  顶部区：
  左上写「成语小课堂」，右上写「每日一个成语｜文史画漫」。

  主体卡片：
  半透明白色玻璃卡片，细描边、轻阴影、强留白、严格信息层级。
  主标题写「{idiom}」，拼音写「{pinyin or 'TODO：标调拼音'}」，拼音与汉字逐字垂直对齐。

  内容模块：
  释义：{meaning or 'TODO'}
  出处：{source or 'TODO'}
  例句：{example or 'TODO'}

  小贴士模块：
  TODO：用一句话说明这个成语在今天的使用场景或常见误用。

  插画系统：
  卡片右侧淡彩水墨小插画，取自成语故事关键场景；不得覆盖文字。

  底部区：
  左下写「♡ 收藏这份知识卡片吧」，右下写「@文史画漫」。

  严格约束：
  禁止1:1比例，禁止高饱和颜色，禁止重阴影，禁止信息拥挤，禁止插画压文字，禁止多余总结。
"""


def brief_md(idiom: str, pinyin: str, meaning: str, source: str, example: str) -> str:
    return f"""# {idiom} 素材简报

## 基础信息

- 成语：{idiom}
- 拼音：{pinyin or 'TODO'}
- 释义：{meaning or 'TODO'}
- 出处：{source or 'TODO'}
- 例句：{example or 'TODO'}

## 故事梗概

TODO：用 150-250 字讲清楚人物、处境、冲突、结局。

## 漫画改编重点

- 起：TODO
- 承：TODO
- 转：TODO
- 合：TODO

## 公众号角度

- 标题备选：
- 开头钩子：
- 知识点：
- 结尾互动：
"""


def publish_md(idiom: str, meaning: str) -> str:
    return f"""# 公众号草稿｜{idiom}

## 标题备选

1. {idiom}：TODO
2. 原来「{idiom}」讲的是这样一个故事
3. 每日一个成语｜{idiom}

## 正文结构

开头钩子：
TODO：用一句轻松问题引入。

漫画说明：
TODO：发布四格漫画，并配 1-2 句导读。

知识讲解：
{idiom} 的意思是：{meaning or 'TODO'}。
TODO：补充出处、人物关系、历史背景。

今天怎么用：
TODO：给 2-3 个现代语境例句。

结尾互动：
你还想看哪个冷门成语？留言告诉我。

## 发布素材清单

- 四格漫画：TODO
- 单格裁切图：TODO
- 成语知识卡：TODO
- 封面标题：TODO
"""


def metadata(prefix: str, idiom: str, pinyin: str, meaning: str, source: str, example: str) -> str:
    data = {
        "brand": "文史画漫",
        "series": "成语故事",
        "id": prefix,
        "idiom": idiom,
        "pinyin": pinyin,
        "meaning": meaning,
        "source": source,
        "example": example,
        "status": "draft",
        "created_at": date.today().isoformat(),
        "outputs": {
            "comic_yaml": f"{prefix}.yaml",
            "card_yaml": f"{prefix}card.yaml",
            "brief": "brief.md",
            "publish_draft": "publish.md",
        },
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a 文史画漫 idiom material pack.")
    parser.add_argument("idiom", help="成语，例如：滥竽充数")
    parser.add_argument("--pinyin", default="", help="标调拼音，例如：làn yú chōng shù")
    parser.add_argument("--meaning", default="", help="一句话释义")
    parser.add_argument("--source", default="", help="出处")
    parser.add_argument("--example", default="", help="例句")
    parser.add_argument("--index", type=int, default=None, help="手动指定序号")
    parser.add_argument("--overwrite", action="store_true", help="覆盖已存在文件")
    args = parser.parse_args()

    idiom_slug = slugify_idiom(args.idiom)
    if not idiom_slug:
        raise SystemExit("成语不能为空。")

    index = args.index if args.index is not None else next_index()
    prefix = f"{index:02d}_{idiom_slug}"
    out_dir = CHENGYU_ROOT / prefix
    out_dir.mkdir(parents=True, exist_ok=True)

    files = {
        out_dir / "brief.md": brief_md(args.idiom, args.pinyin, args.meaning, args.source, args.example),
        out_dir / f"{prefix}.yaml": comic_yaml(prefix, args.idiom, args.pinyin, args.meaning, args.source),
        out_dir / f"{prefix}card.yaml": card_yaml(args.idiom, args.pinyin, args.meaning, args.source, args.example),
        out_dir / "publish.md": publish_md(args.idiom, args.meaning),
        out_dir / "metadata.json": metadata(prefix, args.idiom, args.pinyin, args.meaning, args.source, args.example),
    }

    for path, content in files.items():
        write_text(path, content, args.overwrite)

    print(out_dir)


if __name__ == "__main__":
    main()
