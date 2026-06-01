# yolo — launch Claude Code with permissions skipped, safely scoped to your GitHub dir.
#
# Install: source this file from your ~/.zshrc, e.g.
#   source ~/Documents/GitHub/yolo/yolo.sh
#
# The directory check is CASE-INSENSITIVE: it lowercases both the current
# directory and the target dir before comparing, so it works whether your
# path is /Users/you/Documents/GitHub or /users/you/documents/github
# (macOS filesystems are case-insensitive).

yolo() {
  local github_dir="$HOME/Documents/GitHub"
  case "${(L)PWD}/" in
    "${(L)github_dir}/"*) ;;
    *)
      echo "yolo: must be run inside $github_dir (current: $PWD)" >&2
      return 1
      ;;
  esac
  if [ ! -f CLAUDE.md ]; then
    local template="$HOME/.claude/plugins/marketplaces/karpathy-skills/CLAUDE.md"
    if [ -f "$template" ]; then
      cp "$template" CLAUDE.md
      echo "yolo: created CLAUDE.md from Karpathy template"
    else
      echo "yolo: Karpathy template not found at $template" >&2
      return 1
    fi
  fi
  claude --dangerously-skip-permissions
}
