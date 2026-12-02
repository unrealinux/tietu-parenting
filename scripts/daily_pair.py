"""每天两次的一轮：建一篇贴图草稿 + 一篇图文草稿，不发布。

默认贴图用 comic 画风；没有 Agnes 环境时加 --style text。
两篇各自独立执行：一篇失败不影响另一篇。

用法：
    python scripts/daily_pair.py --dry-run      # 只出图/自检，不建草稿
    python scripts/daily_pair.py                # 真建两条草稿
    python scripts/daily_pair.py --tietu-only
    python scripts/daily_pair.py --story-only
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PY = sys.executable
TIETU = os.path.join(HERE, "tietu_queue.py")
STORY = os.path.join(HERE, "publish_story.py")
TIETU_STATE = os.path.join(ROOT, "output", "tietu", "_queue.json")


def _drafted_slugs() -> set[str]:
    """本地队列里已建过草稿的 slug，用来判断这一轮贴图到底有没有建出来。"""
    try:
        with open(TIETU_STATE, encoding="utf-8") as f:
            state = json.load(f)
    except (OSError, ValueError):
        return set()
    return {slug for slug, rec in state.items()
            if isinstance(rec, dict) and rec.get("drafted_at")}


def _run(cmd: list[str]) -> int:
    print(f"\n=== {' '.join(cmd)} ===", flush=True)
    return subprocess.call(cmd, cwd=ROOT)


def main() -> int:
    ap = argparse.ArgumentParser(description="一轮：一篇贴图草稿 + 一篇图文草稿")
    ap.add_argument("--style", choices=["text", "anime", "comic"], default="comic",
                    help="贴图画风（默认 comic）")
    ap.add_argument("--dry-run", action="store_true", help="只出图/自检，不写线上")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--tietu-only", action="store_true", help="只建贴图草稿")
    group.add_argument("--story-only", action="store_true", help="只建图文草稿")
    args = ap.parse_args()

    codes = []
    if not args.story_only:
        before = _drafted_slugs()
        cmd = [PY, TIETU, "--style", args.style, "--limit", "1"]
        if not args.dry_run:
            cmd.append("--commit")
        code = _run(cmd)
        codes.append(code)
        if not args.dry_run and code == 0 and not (_drafted_slugs() - before):
            print("[警告] 贴图本轮 0 条草稿：素材池已空或全部用过。"
                  "先看 logs/gen-topics.log 有没有生成失败，"
                  "或手动跑 gen_topics.py --kind tietu --force 补一条。", flush=True)
            codes.append(1)

    if not args.tietu_only:
        cmd = [PY, STORY, "--next"]
        if not args.dry_run:
            cmd.append("--render")
        cmd.append("--dry-run" if args.dry_run else "--commit")
        codes.append(_run(cmd))

    return 0 if all(code == 0 for code in codes) else 1


if __name__ == "__main__":
    sys.exit(main())
