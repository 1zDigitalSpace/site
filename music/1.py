#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
按歌曲顺序把目录里的 mp3 重命名为 1.mp3 ~ 59.mp3。
用法：
    python rename_mp3.py                # 处理脚本所在目录
    python rename_mp3.py D:\music       # 处理指定目录
    python rename_mp3.py D:\music --dry-run   # 只预览
"""

import argparse
import uuid
from pathlib import Path

# (原文件名, 新文件名) —— 顺序与 JSON 中 mp3_link 的顺序一致
RENAME_MAP = [
    ("本草纲目 - 周杰伦.mp3", "1.mp3"),
    ("稻香 - 周杰伦.mp3", "2.mp3"),
    ("东风破 - 周杰伦.mp3", "3.mp3"),
    ("反方向的钟 - 周杰伦.mp3", "4.mp3"),
    ("告白气球 - 周杰伦.mp3", "5.mp3"),
    ("搁浅 - 周杰伦.mp3", "6.mp3"),
    ("给我一首歌的时间 - 周杰伦.mp3", "7.mp3"),
    ("花海 - 周杰伦.mp3", "8.mp3"),
    ("霍元甲 - 周杰伦.mp3", "9.mp3"),
    ("菊花台 - 周杰伦.mp3", "10.mp3"),
    ("兰亭序 - 周杰伦.mp3", "11.mp3"),
    ("千里之外 - 周杰伦、费玉清.mp3", "12.mp3"),
    ("七里香 - 周杰伦.mp3", "13.mp3"),
    ("青花瓷 - 周杰伦.mp3", "14.mp3"),
    ("晴天 - 周杰伦.mp3", "15.mp3"),
    ("听妈妈的话 - 周杰伦.mp3", "16.mp3"),
    ("烟花易冷 - 周杰伦.mp3", "17.mp3"),
    ("夜的第七章 - 周杰伦、潘儿.mp3", "18.mp3"),
    ("夜曲 - 周杰伦.mp3", "19.mp3"),
    ("一路向北 - 周杰伦.mp3", "20.mp3"),
    ("以父之名 - 周杰伦.mp3", "21.mp3"),
    ("最伟大的作品 - 周杰伦.mp3", "22.mp3"),
    ("兰州一中校歌.mp3", "23.mp3"),  # 兰州一中校歌
    ("66CCFF - 洛天依.mp3", "24.mp3"),
    ("唱给雅音宫羽 - 洛天依.mp3", "25.mp3"),
    ("春日平行线 - 洛天依.mp3", "26.mp3"),
    ("纯蓝 - 洛天依.mp3", "27.mp3"),
    ("地府美食家 - 洛天依.mp3", "28.mp3"),
    ("登陆宇宙 - 洛天依.mp3", "29.mp3"),
    ("蝶变 (Butterfly) - 洛天依.mp3", "30.mp3"),
    ("风之子 - 洛天依.mp3", "31.mp3"),
    ("光与影的对白 - 洛天依.mp3", "32.mp3"),
    ("蝴蝶 - 洛天依.mp3", "33.mp3"),
    ("化作繁星 - 洛天依.mp3", "34.mp3"),
    ("记不完的名字 - 洛天依.mp3", "35.mp3"),
    ("绝体绝命 - 洛天依.mp3", "36.mp3"),
    ("棱镜 - 洛天依.mp3", "37.mp3"),
    ("恋爱色魔法 - 洛天依.mp3", "38.mp3"),
    ("免费主义 - 洛天依.mp3", "39.mp3"),
    ("喃木诺娜 - 洛天依.mp3", "40.mp3"),
    ("视线网 - 洛天依.mp3", "41.mp3"),
    ("歪歪？ feat. Chinese Football - 洛天依、Chinese Football.mp3", "42.mp3"),
    ("晚安糖果罐 - 洛天依.mp3", "43.mp3"),
    ("万分之一的光 - 洛天依.mp3", "44.mp3"),
    ("无参数 - 洛天依.mp3", "45.mp3"),
    ("夏虫 - 洛天依.mp3", "46.mp3"),
    ("心空 feat. HYPER SLASH超级斩 - 洛天依、Hyper Slash.mp3", "47.mp3"),
    ("心音 - 洛天依.mp3", "48.mp3"),
    ("心印 - 洛天依.mp3", "49.mp3"),
    ("嘘八百 - 洛天依.mp3", "50.mp3"),
    ("一半一半 - 洛天依.mp3", "51.mp3"),
    ("一花依世界 - 洛天依.mp3", "52.mp3"),
    ("异样的风暴中心 - 洛天依、电气樱桃.mp3", "53.mp3"),
    ("越冰船 - 洛天依.mp3", "54.mp3"),
    ("再声 Recall - 洛天依.mp3", "55.mp3"),
    ("最完美的夏天 - 洛天依.mp3", "56.mp3"),
    ("昨日之声 - 洛天依.mp3", "57.mp3"),
    ("Aloud - 洛天依.mp3", "58.mp3"),
    ("I LOVE U - 洛天依.mp3", "59.mp3"),
]


def main():
    parser = argparse.ArgumentParser(description="按顺序把 mp3 重命名为数字")
    parser.add_argument("folder", nargs="?", default=".", help="目标目录，默认当前目录")
    parser.add_argument("--dry-run", action="store_true", help="只预览，不实际修改")
    args = parser.parse_args()

    folder = Path(args.folder).resolve()
    if not folder.is_dir():
        raise SystemExit(f"不是目录: {folder}")

    todo = []
    missing = []
    for old_name, new_name in RENAME_MAP:
        old_path = folder / old_name
        if old_path.is_file():
            todo.append((old_path, new_name))
        else:
            missing.append(old_name)

    if missing:
        print("以下文件不存在，已跳过：")
        for name in missing:
            print("  ", name)
        print()

    if not todo:
        print("没有可重命名的 mp3。")
        return

    # 检查目标文件是否已存在（且不是同一个原文件）
    conflicts = []
    for old_path, new_name in todo:
        target = folder / new_name
        if target.exists() and target.resolve() != old_path.resolve():
            conflicts.append(f"{old_path.name} -> {new_name}（目标已存在）")
    if conflicts:
        print("检测到目标文件冲突，已停止：")
        for c in conflicts:
            print("  ", c)
        return

    for old_path, new_name in todo:
        print(f"{old_path.name}  ->  {new_name}")

    if args.dry_run:
        print(f"\n[dry-run] 共 {len(todo)} 个文件，未修改。")
        return

    # 两步重命名，避免互相覆盖
    tmp_pairs = []
    for old_path, new_name in todo:
        tmp = old_path.with_name(f"__tmp_{uuid.uuid4().hex}.mp3")
        old_path.rename(tmp)
        tmp_pairs.append((tmp, new_name))

    for tmp, new_name in tmp_pairs:
        tmp.rename(folder / new_name)

    print(f"\n完成，共重命名 {len(todo)} 个文件。")


if __name__ == "__main__":
    main()