# CS152 个人笔记：Notion 正文与临时缓存

从 2026-11-04 起，个人笔记只维护在 [Notion「CS152 学习笔记」](https://app.notion.com/p/4056a691a12d814ebc07c97c6ff28576)及其子页。当前新增的[五级流水线图解与疑问纠正](https://app.notion.com/p/40e6a691a12d8185afc9d2f4f28d7601)包含两张图、问答纠错和矢量附件。

仓库只保留[笔记入口与记录规则](../notes/README.md)、[学习进度](../PROGRESS.md)和必要的维护说明。`course/notes/` 是课程导读；作业答案、代码、报告和实验记录也继续保留，不属于待删除的个人笔记缓存。

## 怎样从命令行读写 Notion

`course/notion_sync.py` 的 `Notion()` 要求本机有一个活动的 HAPI/Codex 会话，否则报 `No authenticated local HAPI/Codex runtime`（2026-12-06 在非 Codex 会话里首次遇到），不能再依赖。改用 [scripts/notion-sync/call.mjs](../scripts/notion-sync/call.mjs)：它临时启动一个本机 `codex app-server`，通过其中已登录的 `notion` MCP 服务调用一个工具，然后退出。前提是 `codex mcp list` 里 `notion` 为 enabled、OAuth 已登录。

```bash
# 读一页（--text 只输出正文）
echo '{"id":"4056a691-a12d-814e-bc07-c97c6ff28576"}' | node scripts/notion-sync/call.mjs notion-fetch --text

# 局部更新：参数写在仓库外的 JSON 文件里
node scripts/notion-sync/call.mjs notion-update-page < /tmp/cs152-notion-YYYYMMDD/update.json
```

`notion-update-page` 的参数形如 `{"page_id": "...", "command": "update_content", "content_updates": [{"old_str": "...", "new_str": "..."}]}`。`old_str` 要从刚读回的正文里原样复制，并且在页面里只出现一次。新建子页用 `notion-create-pages`，参数 `{"parent": {"page_id": "..."}, "allow_async": false, "pages": [{"properties": {"title": "..."}, "content": "..."}]}`。上传图片先调 `notion-create-file-upload`（参数 `{"filename": "..."}`），按返回的 `upload_url`、`upload_headers` 和 `upload_form_field` 做一次 multipart POST，再把响应里 `suggested_markdown` 给出的 `file-upload://` 标识写进正文；这个上传地址只能用一次。

脚本只在 MCP 客户端没能启动时自动重试，这时工具还没被调用。其他失败（包括超时）原样报错：**写操作超时后先读回页面确认，不要直接重发。** 这个脚本于 2026-12-14 用一次读取和一次新建子页验证过，没有单元测试。

常用页面：

| 页面 | ID |
|---|---|
| 主页 CS152 学习笔记 | `4056a691-a12d-814e-bc07-c97c6ff28576` |
| 反复出错清单与回访记录 | `4366a691-a12d-8198-b739-fc1032c54e2e` |
| Sodor 读代码 | `4256a691-a12d-818e-a0b3-e69937a19d63` |
| L06 | `4246a691-a12d-817e-9d89-f6f216cf79bc` |
| L07 | `42e6a691-a12d-81bf-83ee-c52dc3192591` |
| L08 | `4366a691-a12d-81f1-a02a-d68409e06d98` |
| Lab2 | `4376a691-a12d-81ec-b895-d7849dda24dd` |

其余子页的链接在主页末尾和 [笔记入口](../notes/README.md)。如果接手者没有可用的 Notion 登录，请学习者把出错清单和当前讲次的页面贴出来，不要在仓库里重建一份正文副本。

## 后续记录流程

0. 学习者先写 3 行收尾（改掉的一个想法、还不确定的一点、下次想先做什么），放在当次记录最前面。教学侧的约定见 [辅导约定](TUTORING.md) 第 5、7 节。
1. 读取 Notion 当前正文和相关子页，保留已有内容，按真实疑问与纠正过程做局部更新。
2. 如需临时 Markdown 或绘图源文件，优先放仓库外；不要再建立长期双向正文副本。
3. 图片及可复用的源文件上传为 Notion 附件，不引用本地路径或临时下载 URL。
4. 回读保存后的正文，确认没有截断或未知内容；核对标题、章节、旧记录和图片。重要附件可重新下载，比较文件哈希。
5. 验证成功后删除临时正文缓存，并更新仓库的进度摘要与 Notion 链接。上传或验证失败时保留草稿并说明原因，不提前清理。

学习者提问不等于曾相信错误结论；资料省略、助手讲解错误和个人误解分别记录。讨论、源码核对、行为模型测试、RTL 验证与独立完成也分别记录，详见笔记入口中的规则。

## 本次迁移与旧同步停用

- 迁移前，仓库旧笔记与 Notion 正文经转换比较一致。
- 主页面原有详细记录完整保留；新增子页正文回读一致，两张 PNG 和矢量源文件 ZIP 下载哈希一致。
- 已删除原个人笔记正文缓存，活动文档入口改为 Notion。
- `notes/notion-sync.json` 的 `notes` 列表清空，防止手工执行旧脚本时重新生成缓存。
- 本机 `cs152-notion-sync.timer` 已停用；服务已停止。旧脚本、测试和服务定义保留，但不再用于日常笔记维护。
- 退役同步状态及历史冲突快照移到仓库外的 `~/.local/state/cs152/notion-migration-20261104/` 保留备份，不自动同步，不丢弃历史冲突内容。

检查本机停用状态：

```bash
systemctl --user is-enabled cs152-notion-sync.timer  # disabled
systemctl --user is-active cs152-notion-sync.timer   # inactive
systemctl --user is-active cs152-notion-sync.service # inactive
```

旧的 `course/notion_sync.py`、`scripts/notion-sync/bridge.mjs` 仅保留作历史工具（`call.mjs` 是上面说的当前入口，只做单次调用，不做双向同步）。若以后明确需要重新建立映射，应先检查两端差异和富媒体支持，不能直接恢复旧基线强行覆盖 Notion。
