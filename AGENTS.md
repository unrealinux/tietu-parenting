# AGENTS.md

## 提交约定

改完代码/内容就**立即提交**，不要等 00:00 的 `auto-commit.sh`。
零点那次自动提交只是兜底，不是主要提交方式。

- 一次改动一个 commit，message 写清楚改了什么、为什么
- `output/`、`logs/`、`.env` 已在 `.gitignore`，不用管
- 生成的 `posts/*.json` 属于内容资产，一并提交

## 项目速查

- 每天 07:50 / 14:50 `gen_topics.py` 补素材；08:00 / 15:00 `daily_pair.py` 建草稿
- 贴图默认 comic 画风，依赖 `AGNES_API_KEY`
- 只建草稿，发布永远手动：`tietu_queue.py publish --slug <slug> --yes`
- 日志：`logs/gen-topics.log`、`logs/daily-pair.log`
