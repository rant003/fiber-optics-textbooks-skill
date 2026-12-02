# fiber-optics-textbooks-skill

Token-efficient Antigravity skill for retrieving equations, derivations, and sections from three classic fiber-optics textbooks synced via Google Drive (`Literature/textbooks/`):

- **廖延彪《光纤光学原理与应用》(2010)** — Exact section-to-PDF-page TOC index + on-demand page rendering (`PDF = printed + 20`)
- **Raman Kashyap《Fiber Bragg Gratings》(2nd Ed., 2010)** — Chapter-split searchable Markdown + per-page PDF rendering
- **Govind P. Agrawal《Nonlinear Fiber Optics》(6th Ed., 2019)** — Chapter-split lossless Markdown with native LaTeX equations

> **Note**: This repository contains only the lightweight skill definition, TOC indexes, and retrieval script (~60 KB). Copyrighted textbook PDFs/EPUBs and extracted chapters remain in your own synced local/Google Drive `textbooks/` folder.

## Installation on Another PC

### Option 1: One-line install via `npx skills` (Recommended)

```powershell
npx skills add rant003/fiber-optics-textbooks-skill -g
```

### Option 2: Direct `git clone`

**Windows PowerShell:**
```powershell
git clone https://github.com/rant003/fiber-optics-textbooks-skill.git "$HOME\.agents\skills\fiber-optics-textbooks"
```

**macOS / Linux:**
```bash
git clone https://github.com/rant003/fiber-optics-textbooks-skill.git "$HOME/.agents/skills/fiber-optics-textbooks"
```

## Prerequisites on the Second PC

1. Sync `Literature/textbooks/` via Google Drive Desktop (any drive letter `A:`–`Z:` is auto-detected, or set `FIBER_TEXTBOOKS_DIR` env var).
2. Python 3.10+ (for `search` & `toc`).
3. Optional PDF renderer for Liao / Kashyap equations & figures:
   ```powershell
   pip install pymupdf
   ```

## Quick Verification

```powershell
python "$HOME\.agents\skills\fiber-optics-textbooks\scripts\search_textbooks.py" where
python "$HOME\.agents\skills\fiber-optics-textbooks\scripts\search_textbooks.py" search "self-phase modulation" --book agrawal --max 3
```
