---
name: fiber-optics-textbooks
description: >-
  Token-efficient retrieval and explanation across the user's three local fiber-optics
  textbooks (Liao Yanbiao's 光纤光学原理与应用, Raman Kashyap's Fiber Bragg Gratings 2nd Ed.,
  and Govind P. Agrawal's Nonlinear Fiber Optics 6th Ed.). Use when the user explicitly
  invokes /fiber-optics-textbooks or asks to look up, derive, verify, or explain textbook
  concepts in optical fibers, waveguide modes, cladding modes, birefringence, photoelasticity,
  FBG coupled-mode theory, phase-mask/femtosecond inscription, photosensitivity/annealing,
  FBG strain/temperature sensing, or nonlinear fiber optics (SPM, GVD, solitons, SRS/SBS, FWM).
---

# Fiber Optics Textbooks Lookup Skill

This skill retrieves exact passages, derivations, equations, and figures from three local textbooks stored in the user's synced `textbooks/` library (typically inside Google Drive under `Literature/textbooks/`, auto-detected across drive letters and OSes by [`search_textbooks.py`](./scripts/search_textbooks.py)) **without loading whole books or whole PDFs into context**.

## Book Routing Table

| Textbook | Local Format & Quality | Best For | Detailed Index |
| :--- | :--- | :--- | :--- |
| **廖延彪《光纤光学原理与应用》(2010)** | Scanned PDF (`source.pdf`, 428 pp.) + exact section TOC (`PDF = 印刷页 + 20`) | 光线/波动理论、模式与模耦合、弹光效应、双折射成因、弯曲/连接/端面处理、MCVD/OVD/拉丝、7.11 光纤光栅基础、9.6 FBG 传感模型 | [liao_index.md](./references/liao_index.md) |
| **Raman Kashyap《Fiber Bragg Gratings》(2nd Ed., 2010)** | 19 chapter PDFs + 19 searchable chapter `.md` files with `<!-- Page N -->` anchors | 光敏性与载氢增敏、写入方法（相位掩膜/逐点）、Ch.4 耦合模理论与包层模、Ch.10 光栅传感器、**Ch.11 飞秒激光诱导折射率改性（多光子/雪崩电离/自聚焦/损伤）** | [kashyap_index.md](./references/kashyap_index.md) |
| **Govind P. Agrawal《Nonlinear Fiber Optics》(6th Ed., 2019)** | 20 lossless EPUB-derived `.md` files with **all equations in native LaTeX** | 脉冲传输方程 (NLSE)、群速度色散 GVD、自相位调制 SPM、光孤子、交叉相位调制 XPM、拉曼/布里渊散射、四波混频 FWM | [agrawal_index.md](./references/agrawal_index.md) |

---

## Strict 4-Step Retrieval Protocol (Save Tokens)

Let `<SCRIPT>` be [`scripts/search_textbooks.py`](./scripts/search_textbooks.py) inside this skill's directory. **NEVER** read an entire chapter `.md` or full textbook `.pdf`:

1. **Locate & route**:
   - Check the routing table above or `./references/*_index.md`.
   - If running on a new machine or unsure where the `textbooks/` library is mounted, run:
     ```powershell
     python <SCRIPT> where
     ```
     (You can also override discovery anytime with `--root <path>` or env var `FIBER_TEXTBOOKS_DIR`.)
2. **Search locally first (Agrawal / Kashyap / Liao TOC)**:
   - Run targeted keyword or regex search:
     ```powershell
     python <SCRIPT> search "<keyword_or_regex>" --book all --max 12
     ```
   - Output prints exact file paths, line numbers (`L123`), page numbers, and current section headings.
3. **Read only the targeted slice**:
   - Call `read_file` with `StartLine` and `EndLine` covering only the 40–120 lines around the hit.
   - For **Agrawal**, formulas are already full LaTeX (`$...$` and `$$...$$`), so reading those lines is usually sufficient.
4. **Render only 1–3 PDF pages when visual inspection is needed** (requires `pymupdf`):
   - Use `render` for **Liao** (scanned PDF) or **Kashyap** (when PDF text flattened a multi-line equation or figure plot):
     ```powershell
     # Liao using printed page number (automatically adds +20 -> PDF p.310):
     python <SCRIPT> render liao 290 --printed

     # Kashyap specific chapter PDF page(s):
     python <SCRIPT> render kashyap 4-5 --pdf Chapter-11
     ```
   - Inspect the rendered grayscale PNG(s) with `read_file`.

---

## Answer & Citation Standards

- Explain the **physical intuition first in clear Chinese**, then give the mathematical formula (using clean KaTeX LaTeX) and connect back to the user's FBG / high-temperature / femtosecond-inscription work when relevant.
- Always cite exact sources observed in tool output: textbook name, chapter/section, printed/PDF page number, and a clickable `file:///` link to the retrieved file/line range.
