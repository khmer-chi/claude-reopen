# claude-reopen

Mac 重開機後，把原本開著的 Claude Code 對話一次接回來。支援 macOS 內建的「終端機」，中文介面。

```
$ claude-reopen
目前開著 0 個對話，剩餘記憶體 54%

重開機前開著的
  1. 網站改版                       my-website               12-16 15:13
  2. 修登入錯誤                     my-app                   12-16 15:13

輸入編號開啟（例如 1 3）；a＝全部；-2＝從清單移除第 2 個；直接按 Enter＝取消
> 1 2
```

第一個選的對話會直接開在目前的視窗，其他的各開一個新視窗，都會進到原本的資料夾，用 `claude --resume` 接回。

> 早期版本，尚未經過大量測試。遇到問題歡迎開 issue。

## 安裝

需要 macOS、Claude Code，以及 `/usr/bin/python3`（Xcode Command Line Tools 內附）。

```sh
git clone https://github.com/khmer-chi/claude-reopen.git
cd claude-reopen
./claude-reopen install
```

會把指令放到 `~/.local/bin`，並註冊一個每分鐘執行一次的 launchd 背景程式。移除用 `claude-reopen uninstall`。

## 用法

| 指令 | 作用 |
|---|---|
| `claude-reopen` | 列出並選擇要接回的對話 |
| `claude-reopen --list` | 只列出 |
| `claude-reopen --all` | 連最近 30 天內關掉的也列出 |
| `claude-reopen --dry-run` | 只印出指令，不開視窗 |

在對話裡用 `/rename` 取名，清單會比較好認。

## 原理

Claude Code 會在 `~/.claude/sessions/` 登記執行中的對話。背景程式每分鐘把名稱、資料夾、對話 ID 記到
`~/.local/state/claude-reopen/`，只存在本機，不會上傳。重開機後比對開機識別碼，就知道哪些是被中斷的。

## 限制

- `~/.claude/sessions/` 是 Claude Code 的內部格式，改版後可能需要跟著修。
- 當時正在跑的指令和背景工作不會恢復，視窗位置也不會。
- 啟動時另外加的參數（例如權限模式）不會帶回來。
- 背景對話會接回成一般視窗。

## 類似工具

用其他終端機的話可以看看：[SnowWarri0r/cc-restore](https://github.com/SnowWarri0r/cc-restore)（Ghostty、iTerm2、tmux）、
[beingcognitive/cc-restore](https://github.com/beingcognitive/cc-restore)（iTerm2）。本專案與它們無關，為獨立撰寫。

## 測試

```sh
/usr/bin/python3 test_claude_reopen.py
```

## 授權

[MIT](LICENSE)
