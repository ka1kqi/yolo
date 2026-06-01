# yolo

A small zsh function that launches [Claude Code](https://claude.com/claude-code) with
`--dangerously-skip-permissions`, but only ever from inside your GitHub directory —
so "yolo mode" stays scoped to projects you actually work on.

## What it does

1. Refuses to run unless your current directory is inside `~/Documents/GitHub`.
   The check is **case-insensitive**, so it works regardless of how the path is
   cased (`Documents/GitHub` vs `documents/github`) — handy on case-insensitive
   macOS filesystems.
2. If the current project has no `CLAUDE.md`, it seeds one from the Karpathy
   skills template.
3. Launches `claude --dangerously-skip-permissions`.

## Install

Source it from your `~/.zshrc`:

```sh
source ~/Documents/GitHub/yolo/yolo.sh
```

Then reload your shell:

```sh
source ~/.zshrc
```

## Usage

```sh
cd ~/Documents/GitHub/some-project
yolo
```

> ⚠️ `--dangerously-skip-permissions` lets Claude Code run tools without asking.
> The directory guard is intentional — keep it.
