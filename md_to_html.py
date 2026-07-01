#!/usr/bin/env python3
"""
SDC_HANDBOOK.md -> 单文件 HTML 转换器
- 用 markdown 库解析，extensions=extra（含 tables/fenced_code）+ TocExtension
- 提取 H2-H5 标题生成可折叠侧边栏
- CDN: Mermaid.js 10 + highlight.js 11（Tcl/SDC 语法高亮）
- 全部 CSS/JS 内联，单文件输出
"""
import re
import html
from pathlib import Path
import markdown
from markdown.extensions.toc import TocExtension

INPUT  = Path('SDC_HANDBOOK.md')
OUTPUT = Path('数字IC的SDC设计——从入门到精通.html')

# ============================================================
# 0) 标题编号转换：§0/§I/§II/§III/§IV/§V → 一/二/三/四/五/六
#    小节号统一为阿拉伯数字（1.1, 1.2, 3.1.1, 3.2.5a 等）
# ============================================================
CHAPTER_MAP = {
    '0':   ('一', 1),
    'I':   ('二', 2),
    'II':  ('三', 3),
    'III': ('四', 4),
    'IV':  ('五', 5),
    'V':   ('六', 6),
}

def number_to_label(num):
    """§X.Y(.Z)(.W) -> 'x.y.z.w' 阿拉伯字符串，保留字母后缀（如 5a）。"""
    parts = num.split('.')
    chapter = parts[0]
    if chapter not in CHAPTER_MAP:
        return None
    _, arabic = CHAPTER_MAP[chapter]
    sub_pat = re.compile(r'^(\d+)([a-z]*)$')
    sub_nums = []
    for p in parts[1:]:
        if re.match(r'^[A-Z]+$', p):
            sub_nums.append(str(ord(p[0]) - ord('A') + 1))
        else:
            m2 = sub_pat.match(p)
            if m2:
                sub_nums.append(m2.group(1) + m2.group(2))
            else:
                sub_nums.append(p)
    return str(arabic) + '.' + '.'.join(sub_nums)

def transform_headings(md_text):
    """把 §X.Y.Z 风格标题转成中文章号 + 阿拉伯小节号。"""
    lines = md_text.split('\n')
    out = []
    in_code = False
    pat = re.compile(r'^(#{1,5})\s+§([\w.]+)\s+(.+)$')
    for line in lines:
        if line.lstrip().startswith('```'):
            in_code = not in_code
            out.append(line)
            continue
        if in_code:
            out.append(line)
            continue
        m = pat.match(line)
        if not m:
            out.append(line)
            continue
        hashes, num, title = m.group(1), m.group(2), m.group(3)
        parts = num.split('.')
        chapter = parts[0]
        if chapter not in CHAPTER_MAP:
            out.append(line)
            continue
        chinese, arabic = CHAPTER_MAP[chapter]
        if hashes == '##':
            new_num = chinese + '、'
        else:
            new_num = number_to_label(num)
        out.append(f'{hashes} {new_num} {title}')
    return '\n'.join(out)

def transform_inline_refs(md_text):
    """转换正文中所有 §X.Y(.Z) 引用为新编号。
    范围：表格行、纯文本行、Mermaid/ASCII 树内文、标题内文。
    跳过：Tcl/SDC 代码块（verbatim 保留）。"""
    pat = re.compile(r'§([0IVX]+(?:\.[0-9A-Za-z]+){0,3})')
    lines = md_text.split('\n')
    out = []
    in_code = False
    code_lang = None
    for line in lines:
        stripped = line.lstrip()
        m_code = re.match(r'^```(\w*)', stripped)
        if m_code:
            lang = m_code.group(1)
            if not in_code:
                in_code = True
                code_lang = lang
            else:
                in_code = False
                code_lang = None
            out.append(line)
            continue
        # Tcl/SDC 代码块保留原样
        if in_code and code_lang in ('tcl', 'sd', 'sh', 'bash', 'diff', None):
            # None 也算（没指定语言）— 保守起见当代码处理
            if code_lang is None:
                # 没指定语言但确实是代码块
                out.append(line)
                continue
            else:
                out.append(line)
                continue
        # 标题 + 正文都做替换
        def repl(m):
            label = number_to_label(m.group(1))
            return label if label else m.group(0)
        line = pat.sub(repl, line)
        out.append(line)
    return '\n'.join(out)

# ============================================================
# 1) 解析 Markdown -> HTML
# ============================================================
md_text = INPUT.read_text(encoding='utf-8')
md_text = transform_headings(md_text)
# 末尾无 § 前缀的 H2（"精通线增量说明"）补一个"七、"
md_text = re.sub(
    r'^## 精通线增量说明\s*$',
    '## 七、精通线增量说明',
    md_text, flags=re.MULTILINE,
)
md_text = transform_inline_refs(md_text)
md = markdown.Markdown(
    extensions=[
        'extra',          # tables / fenced_code / footnotes / abbr...
        'sane_lists',
        'nl2br',
        TocExtension(toc_depth='2-5', anchorlink=False, permalink=False),
    ],
    output_format='html5',
)
body_html = md.convert(md_text)
toc_tokens = getattr(md, 'toc_tokens', [])

# ============================================================
# 2) 构建侧边栏导航（嵌套 <ul> 树）
# ============================================================
def build_nav(items, is_root=True):
    if not items:
        return ''
    if is_root:
        parts = ['<ul class="nav-tree">']
    else:
        parts = ['<ul>']
    for it in items:
        lvl   = it.get('level', 2)
        name  = it.get('name', '')
        ident = it.get('id', '')
        kids  = it.get('children', [])
        # 折叠开关：仅当有子项时
        has_kids = bool(kids)
        if has_kids:
            parts.append(f'<li class="has-children">')
            parts.append(
                f'<a href="#{ident}" class="lvl-{lvl}" data-anchor="{ident}">'
                f'{html.escape(name)}</a>'
                f'<button class="nav-toggle" aria-label="展开/折叠">▸</button>'
            )
            parts.append(build_nav(kids, is_root=False))
        else:
            parts.append(
                f'<li><a href="#{ident}" class="lvl-{lvl}" data-anchor="{ident}">'
                f'{html.escape(name)}</a></li>'
            )
    parts.append('</ul>')
    return '\n'.join(parts)

nav_html = build_nav(toc_tokens) if toc_tokens else '<p>（无章节）</p>'

# ============================================================
# 3) 后处理 body HTML
# ============================================================
# 3.1 Mermaid 代码块：markdown 库生成 <pre><code class="language-mermaid">...
#     转为 <pre class="mermaid">... 让 Mermaid.js 识别
body_html = re.sub(
    r'<pre><code class="language-mermaid">(.*?)</code></pre>',
    lambda m: '<pre class="mermaid">' + m.group(1) + '</pre>',
    body_html, flags=re.DOTALL,
)

# 3.2 给所有非 mermaid 的 <pre><code> 添加包装 div 以便挂复制按钮
# 替换为 <div class="code-block" data-lang="..."><button class="copy-btn">复制</button><pre>...</pre></div>
def wrap_code_block(match):
    lang_m = re.search(r'class="language-(\w+)"', match.group(0))
    lang = lang_m.group(1) if lang_m else 'text'
    if lang == 'mermaid':  # 已处理
        return match.group(0)
    inner = re.sub(r'<pre><code class="language-\w+">', '', match.group(0)[:-len('</code></pre>')]) + '</code></pre>'
    return (
        f'<div class="code-block" data-lang="{html.escape(lang)}">'
        f'<div class="code-header">'
        f'<span class="code-lang">{html.escape(lang)}</span>'
        f'<button class="copy-btn" type="button">复制</button>'
        f'</div>'
        f'{match.group(0)}'
        f'</div>'
    )

# 简单替换：把每个非 mermaid 的 <pre><code class="language-X">...包装
# 但不能简单正则——先 split-by-mermaid
def wrap_all_code_blocks(html_str):
    # 拆分：把 mermaid 块作为分隔符
    parts = re.split(r'(<pre class="mermaid">.*?</pre>)', html_str, flags=re.DOTALL)
    out = []
    for p in parts:
        if p.startswith('<pre class="mermaid">'):
            out.append(p)
        else:
            # 包裹普通代码块
            p2 = re.sub(
                r'<pre><code class="(language-\w+)">(.*?)</code></pre>',
                lambda m: (
                    f'<div class="code-block" data-lang="{m.group(1)[9:]}">'
                    f'<div class="code-header">'
                    f'<span class="code-lang">{html.escape(m.group(1)[9:])}</span>'
                    f'<button class="copy-btn" type="button">复制</button>'
                    f'</div>'
                    f'<pre><code class="{m.group(1)}">{m.group(2)}</code></pre>'
                    f'</div>'
                ),
                p, flags=re.DOTALL,
            )
            out.append(p2)
    return ''.join(out)

body_html = wrap_all_code_blocks(body_html)

# 3.3 表格外包滚动容器
body_html = re.sub(
    r'(<table>.*?</table>)',
    r'<div class="table-wrapper">\1</div>',
    body_html, flags=re.DOTALL,
)

# ============================================================
# 4) CSS（内联）
# ============================================================
CSS = r"""
:root {
  --bg: #fafafa;
  --text: #222;
  --text-light: #555;
  --border: #e0e0e0;
  --primary: #2563eb;
  --primary-bg: #eff6ff;
  --code-bg: #f6f8fa;
  --code-text: #24292e;
  --cmd-bg: #fef3c7;        /* 命令名淡黄高亮 */
  --cmd-text: #92400e;
  --sidebar-w: 280px;
  --content-max: 900px;
  --h2-top: #1e40af;
  --h3: #1e3a8a;
  --h4: #1d4ed8;
  --h5: #2563eb;
  --hover-bg: #f3f4f6;
  --active-bg: #dbeafe;
  --active-text: #1e40af;
  --zebra: #f9fafb;
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  padding: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
               "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  font-size: 16px;
  line-height: 1.7;
  color: var(--text);
  background: var(--bg);
}

/* ===== 侧边栏（sticky 模式：自然滚动） ===== */
.sidebar {
  position: sticky;
  top: 0;
  align-self: flex-start;
  width: var(--sidebar-w);
  height: 100vh;
  background: #fff;
  border-right: 1px solid var(--border);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  z-index: 50;
  flex-shrink: 0;
  transition: transform 0.3s ease;
}
.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border);
  background: linear-gradient(135deg, #1e3a8a 0%, #6d28d9 100%);
  color: #fff;
  flex-shrink: 0;
}
.sidebar-header h1 {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  line-height: 1.3;
  letter-spacing: 0.3px;
}
.sidebar-header h1 .dot { color: #fbbf24; }
.sidebar-header .sub {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.7);
  margin-top: 2px;
  letter-spacing: 0.5px;
}
.sidebar-content {
  flex: 1;
  overflow-y: auto;
  padding: 12px 0;
}

/* ===== 导航树 ===== */
.nav-tree, .nav-tree ul {
  list-style: none;
  padding: 0;
  margin: 0;
}
.nav-tree > li {
  margin: 0;
}
.nav-tree li {
  position: relative;
}
.nav-tree li > a {
  display: block;
  padding: 6px 16px 6px 20px;
  color: var(--text);
  text-decoration: none;
  font-size: 14px;
  line-height: 1.5;
  border-left: 3px solid transparent;
  transition: background 0.15s, color 0.15s, border-color 0.15s;
}
.nav-tree li > a:hover {
  background: var(--hover-bg);
  color: var(--primary);
}
.nav-tree li > a.lvl-2 { font-weight: 600; padding-left: 16px; }
.nav-tree li > a.lvl-3 { padding-left: 28px; font-size: 13.5px; }
.nav-tree li > a.lvl-4 { padding-left: 40px; font-size: 13px; color: var(--text-light); }
.nav-tree li > a.lvl-5 { padding-left: 52px; font-size: 12.5px; color: var(--text-light); }
.nav-tree li > a.active {
  background: var(--active-bg);
  color: var(--active-text);
  border-left-color: var(--primary);
  font-weight: 600;
}
.nav-toggle {
  position: absolute;
  right: 8px;
  top: 6px;
  background: transparent;
  border: none;
  color: #999;
  cursor: pointer;
  font-size: 11px;
  padding: 0;
  width: 18px;
  height: 18px;
  line-height: 18px;
  text-align: center;
  border-radius: 3px;
}
.nav-toggle:hover { background: var(--hover-bg); color: var(--primary); }
.nav-tree li.has-children > ul { display: none; }
.nav-tree li.has-children.open > ul { display: block; }
.nav-tree li.has-children.open > .nav-toggle { transform: rotate(90deg); }

/* ===== 汉堡按钮 ===== */
.hamburger {
  display: none;
  position: fixed;
  top: 12px;
  left: 12px;
  z-index: 200;
  width: 40px;
  height: 40px;
  border-radius: 8px;
  background: #fff;
  border: 1px solid var(--border);
  font-size: 22px;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

/* ===== 整体布局（flex 让 sidebar sticky 工作） ===== */
.layout {
  display: flex;
  align-items: flex-start;
  max-width: 1400px;
  margin: 0 auto;
}

/* ===== 主内容区 ===== */
.content {
  flex: 1;
  min-width: 0;
  max-width: var(--content-max);
  padding: 32px 40px 80px;
}

/* ===== Hero 头图（首个 h1 + 首段） ===== */
.content > h1:first-child {
  font-size: 38px;
  line-height: 1.25;
  margin: 4px 0 24px;
  color: #1e293b;
  background: linear-gradient(135deg, #1e3a8a 0%, #6d28d9 100%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  display: flex;             /* 关键：让 ::before 与 h1 text 垂直堆叠 */
  flex-direction: column;
  align-items: flex-start;   /* 左对齐 */
  gap: 14px;                  /* eyebrow → 主标题 间距 */
}
.content > h1:first-child::before {
  content: "SDC HANDBOOK · 工程师实战手册";
  display: inline-block;
  font-size: 11px;
  letter-spacing: 3px;
  font-weight: 700;
  color: var(--primary);
  background: var(--primary-bg);
  padding: 5px 14px;
  border-radius: 999px;
  border: 1px solid #c7d2fe;
  -webkit-text-fill-color: var(--primary);
  -webkit-background-clip: padding-box;
  background-clip: padding-box;
  /* 退出 gradient text-fill 继承 */
  align-self: flex-start;
  line-height: 1;
}

/* 主标题文本节点（直接子 text node）— 让 gradient text 生效 */
.content > h1:first-child {
  /* 上面已设置 */
}

/* ===== H1 副标题：H1 中的 "——" 及之后内容换行 + 小一号 + 异色 + 缩进 ===== */
.content > h1:first-child .h1-sub {
  display: block;
  font-size: 0.45em;          /* 0.45em ≈ 17px */
  font-weight: 500;
  margin-top: 2px;            /* flex gap 已控间距 */
  /* padding-left 精确计算：让"通"字与主标题"计"字对齐
     - 主标题 38px: "数字IC的SDC设计" 10 字符
     - 副标题 17px: "——从入门到精通" 8 字符
     - 实测字体宽度比例下需约 150px 缩进 */
  padding-left: 175px;
  background: linear-gradient(135deg, #64748b 0%, #94a3b8 100%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  letter-spacing: 2px;
  font-style: italic;
  align-self: flex-start;
}

/* 首段 lead 样式（紧跟 h1 的 blockquote 或首个 p） */
.content > h1:first-child + p,
.content > h1:first-child + blockquote {
  font-size: 16.5px;
  color: var(--text-light);
  border-left: 3px solid var(--primary);
  padding: 8px 16px;
  margin: 12px 0 28px;
  background: linear-gradient(90deg, #eff6ff 0%, #fafafa 100%);
  border-radius: 0 8px 8px 0;
}

.content h1, .content h2, .content h3, .content h4, .content h5 {
  scroll-margin-top: 20px;
  position: relative;
  line-height: 1.35;
}
.content h1 { font-size: 32px; }
.content h2 {
  font-size: 26px;
  color: var(--h2-top);
  border-top: 2px solid var(--border);
  padding-top: 28px;
  margin-top: 48px;
  margin-bottom: 16px;
}
.content h2:first-of-type { border-top: none; padding-top: 0; margin-top: 0; }
.content h3 {
  font-size: 21px;
  color: var(--h3);
  border-left: 4px solid var(--h3);
  padding-left: 12px;
  margin-top: 32px;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 10px;
}
.content h3::before {
  content: "";
  width: 5px;
  height: 20px;
  border-radius: 3px;
  background: linear-gradient(180deg, var(--h3), var(--h4));
  flex-shrink: 0;
}
.content h4 {
  font-size: 18px;
  color: var(--h4);
  margin-top: 24px;
  margin-bottom: 10px;
}
.content h5 {
  font-size: 15px;
  color: var(--h5);
  margin-top: 20px;
  margin-bottom: 8px;
  font-weight: 600;
}

/* 锚点符号 */
.anchor-link {
  opacity: 0;
  margin-left: 8px;
  font-size: 0.7em;
  color: var(--primary);
  text-decoration: none;
  transition: opacity 0.2s;
}
.content h2:hover .anchor-link,
.content h3:hover .anchor-link,
.content h4:hover .anchor-link,
.content h5:hover .anchor-link { opacity: 1; }

/* 段落 */
.content p { margin: 12px 0; }

/* 列表 */
.content ul, .content ol { padding-left: 24px; }
.content li { margin: 4px 0; }

/* 强调 */
.content strong { color: #111; font-weight: 700; }

/* ===== Callout 提示框（info/tip/warn/danger）===== */
.content blockquote {
  margin: 18px 0;
  padding: 14px 18px 14px 20px;
  background: rgba(37, 99, 235, 0.08);
  border-left: 4px solid var(--primary);
  border-radius: 6px;
  color: #1e3a8a;
  font-size: 15px;
}
.content blockquote p { margin: 6px 0; }
.content blockquote p:first-child {
  font-weight: 700;
  display: flex;
  align-items: center;
  gap: 6px;
  color: var(--h3);
  margin-bottom: 8px;
}
.content blockquote.tip {
  background: rgba(34, 197, 94, 0.08);
  border-left-color: #16a34a;
  color: #14532d;
}
.content blockquote.tip p:first-child { color: #15803d; }
.content blockquote.warn {
  background: rgba(245, 158, 11, 0.10);
  border-left-color: #f59e0b;
  color: #78350f;
}
.content blockquote.warn p:first-child { color: #b45309; }
.content blockquote.danger {
  background: rgba(239, 68, 68, 0.08);
  border-left-color: #ef4444;
  color: #7f1d1d;
}
.content blockquote.danger p:first-child { color: #b91c1c; }
.content blockquote.note {
  background: rgba(124, 58, 237, 0.08);
  border-left-color: #7c3aed;
  color: #4c1d95;
}
.content blockquote.note p:first-child { color: #6d28d9; }

/* ===== Cards 卡片网格 ===== */
.cards {
  display: grid;
  gap: 16px;
  margin: 20px 0;
}
.cards.cols-2 { grid-template-columns: repeat(2, 1fr); }
.cards.cols-3 { grid-template-columns: repeat(3, 1fr); }
.cards.cols-4 { grid-template-columns: repeat(4, 1fr); }
@media (max-width: 780px) {
  .cards.cols-2, .cards.cols-3, .cards.cols-4 { grid-template-columns: 1fr; }
}
.card {
  background: #fff;
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 18px 20px;
  transition: transform 0.15s, border-color 0.15s, box-shadow 0.15s;
}
.card:hover {
  transform: translateY(-2px);
  border-color: var(--primary);
  box-shadow: 0 4px 12px rgba(37, 99, 235, 0.1);
}
.card h4 { margin: 0 0 8px; color: var(--h3); }
.card p { margin: 6px 0; font-size: 14.5px; color: var(--text-light); }
.card .ic { font-size: 22px; margin-bottom: 6px; }
.card .tag {
  display: inline-block;
  font-size: 10.5px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 4px;
  margin-bottom: 6px;
  letter-spacing: 0.5px;
  background: var(--primary-bg);
  color: var(--primary);
  text-transform: uppercase;
}

/* ===== Pills 标签 ===== */
.pillrow { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0; }
.pill {
  display: inline-block;
  background: #fff;
  border: 1px solid var(--border);
  padding: 4px 12px;
  border-radius: 999px;
  font-size: 12.5px;
  color: var(--text-light);
  font-weight: 500;
}
.pill.accent { border-color: var(--primary); color: var(--primary); background: var(--primary-bg); }
.pill.success { border-color: #16a34a; color: #16a34a; background: #dcfce7; }
.pill.warn { border-color: #f59e0b; color: #b45309; background: #fef3c7; }
.pill.danger { border-color: #ef4444; color: #b91c1c; background: #fee2e2; }

/* 标题编号前缀（如 "一、" "1.1" "3.1.1"）视觉化 */
.content h2 > .num-prefix,
.content h3 > .num-prefix,
.content h4 > .num-prefix,
.content h5 > .num-prefix {
  display: inline-block;
  font-family: "JetBrains Mono", "Fira Code", "Consolas", monospace;
  font-weight: 700;
  color: var(--primary);
  background: var(--primary-bg);
  padding: 2px 10px;
  border-radius: 6px;
  margin-right: 12px;
  font-size: 0.78em;
  vertical-align: middle;
  letter-spacing: 0.5px;
  border: 1px solid #dbeafe;
}
.content h2 > .num-prefix { font-size: 0.7em; padding: 4px 14px; }

/* 标题中的 ⭐ pill 样式 */
.star-pill {
  display: inline-block;
  background: #fef3c7;
  color: #b45309;
  border: 1px solid #fde68a;
  padding: 1px 8px;
  border-radius: 999px;
  font-size: 0.75em;
  font-weight: 600;
  margin-right: 6px;
  vertical-align: middle;
}

/* ===== Step-list 编号步骤 ===== */
ol.step-list {
  counter-reset: step;
  list-style: none;
  padding-left: 0;
}
ol.step-list > li {
  counter-increment: step;
  position: relative;
  padding: 14px 16px 14px 56px;
  margin: 10px 0;
  background: #fff;
  border: 1px solid var(--border);
  border-radius: 10px;
  transition: border-color 0.15s;
}
ol.step-list > li:hover { border-color: var(--primary); }
ol.step-list > li::before {
  content: counter(step);
  position: absolute;
  left: 12px;
  top: 14px;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: linear-gradient(135deg, #2563eb, #7c3aed);
  color: #fff;
  font-weight: 700;
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* ===== KV 键值对 ===== */
.kv {
  display: grid;
  grid-template-columns: 140px 1fr;
  gap: 6px 16px;
  margin: 12px 0;
  font-size: 14.5px;
}
.kv .k { color: var(--text-light); font-weight: 600; }
.kv .v { color: var(--text); }

/* ===== 命令高亮（由 JS 给 inline code 加 class） ===== */
code.cmd {
  background: var(--cmd-bg);
  color: var(--cmd-text);
  padding: 1px 5px;
  border-radius: 3px;
  font-weight: 600;
  font-size: 0.92em;
  border: 1px solid #fde68a;
}

/* ===== 内联代码 ===== */
.content :not(pre) > code {
  background: var(--code-bg);
  color: var(--code-text);
  padding: 2px 6px;
  border-radius: 3px;
  font-family: "JetBrains Mono", "Fira Code", "Consolas", "Menlo", monospace;
  font-size: 0.9em;
}

/* ===== 代码块 ===== */
.code-block {
  position: relative;
  margin: 16px 0;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid var(--border);
  background: var(--code-bg);
}
.code-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #eef2f7;
  padding: 6px 12px;
  font-size: 12px;
  border-bottom: 1px solid var(--border);
  color: var(--text-light);
}
.code-lang {
  font-family: "JetBrains Mono", "Consolas", monospace;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.copy-btn {
  background: #fff;
  border: 1px solid var(--border);
  border-radius: 4px;
  padding: 3px 10px;
  cursor: pointer;
  font-size: 12px;
  color: var(--text);
  transition: all 0.15s;
}
.copy-btn:hover { background: var(--primary); color: #fff; border-color: var(--primary); }
.copy-btn.copied { background: #10b981; color: #fff; border-color: #10b981; }
.code-block pre {
  margin: 0;
  padding: 14px 16px;
  overflow-x: auto;
  background: var(--code-bg);
  line-height: 1.55;
  font-size: 13.5px;
}
.code-block code {
  font-family: "JetBrains Mono", "Fira Code", "Consolas", "Menlo", monospace;
  background: transparent;
  padding: 0;
  font-size: inherit;
}

/* highlight.js github 主题适配 */
.hljs { background: transparent; padding: 0; }
.hljs-comment, .hljs-quote { color: #6a737d; font-style: italic; }
.hljs-keyword, .hljs-built_in, .hljs-type { color: #d73a49; }
.hljs-string { color: #032f62; }
.hljs-number { color: #005cc5; }
.hljs-literal { color: #005cc5; }
.hljs-title, .hljs-name { color: #6f42c1; }
.hljs-attr { color: #005cc5; }
.hljs-symbol, .hljs-bullet { color: #e36209; }
.hljs-meta { color: #6a737d; font-weight: bold; }

/* ===== Mermaid ===== */
.diagram {
  background: #fff;
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 24px;
  margin: 20px 0;
  overflow: auto;
  text-align: center;
  position: relative;
  cursor: zoom-in;
  transition: border-color 0.15s, box-shadow 0.15s;
}
.diagram:hover {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}
.diagram .cap {
  font-size: 12.5px;
  color: var(--text-light);
  margin-bottom: 12px;
  letter-spacing: 0.3px;
  text-align: left;
  font-weight: 600;
}
.diagram .zoom-hint {
  position: absolute;
  top: 10px;
  right: 12px;
  font-size: 11.5px;
  color: var(--text-light);
  background: #f3f4f6;
  border: 1px solid var(--border);
  padding: 3px 10px;
  border-radius: 999px;
  opacity: 0.6;
  pointer-events: none;
  transition: opacity 0.15s, color 0.15s;
}
.diagram:hover .zoom-hint { opacity: 1; color: var(--primary); }
.diagram .mermaid { display: inline-block; min-width: 100%; }
.diagram .mermaid svg { max-width: none; }

/* 大图撑满容器 */
.diagram.big { cursor: zoom-in; }
.diagram.big .mermaid { display: block; min-width: 100%; width: 100%; }
.diagram.big .mermaid svg { width: 100%; height: auto; }

/* 超宽图横向滚动 */
.diagram.wide { overflow: auto; text-align: left; }
.diagram.wide .mermaid { display: block; min-width: max-content; }
.diagram.wide .mermaid svg { width: auto; height: auto; max-width: none; }

pre.mermaid {
  text-align: center;
  background: transparent;
  padding: 0;
  margin: 0;
  overflow-x: auto;
}
.mermaid-error {
  background: #fee2e2;
  border: 1px solid #fca5a5;
  color: #991b1b;
  padding: 12px;
  border-radius: 6px;
  font-size: 14px;
  margin: 12px 0;
}

/* ===== Mermaid Lightbox 放大查看 ===== */
.lightbox {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.92);
  backdrop-filter: blur(8px);
  display: none;
  z-index: 9999;
}
.lightbox.open { display: block; }
.lightbox .stage {
  position: absolute;
  top: 60px;
  left: 0;
  right: 0;
  bottom: 60px;
  overflow: auto;
  background: #fff;
  border-top: 1px solid var(--border);
  border-bottom: 1px solid var(--border);
  cursor: grab;
}
.lightbox .stage:active { cursor: grabbing; }
.lightbox .stage-inner {
  /* 包裹 SVG 的内部容器，由 JS 控制 transform 缩放与居中 */
  display: inline-block;
  padding: 32px;
  transform-origin: 0 0;
  transition: transform 0.1s ease-out;
}
.lightbox .stage svg {
  display: block;
  /* 去掉 mermaid 默认的 width="100%"，让 SVG 用其 viewBox 自然尺寸（通常 3000-8000px 宽） */
  width: auto !important;
  height: auto !important;
  max-width: none !important;
  font-size: 18px;  /* 标签字号略大 */
}
/* 工具栏（关闭 + 缩放） */
.lightbox .toolbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 56px;
  background: rgba(15, 23, 42, 0.95);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 16px;
  z-index: 10001;
  color: #fff;
}
.lightbox .toolbar .title {
  font-size: 13px;
  color: rgba(255,255,255,0.8);
  letter-spacing: 0.5px;
}
.lightbox .toolbar .zoom-info {
  font-size: 12px;
  color: rgba(255,255,255,0.6);
  font-family: "JetBrains Mono", "Consolas", monospace;
  min-width: 50px;
  text-align: center;
}
.lightbox .toolbar .btn {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: #fff;
  font-size: 18px;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  line-height: 1;
  margin-left: 6px;
  transition: background 0.15s;
}
.lightbox .toolbar .btn:hover {
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
}
.lightbox .toolbar .btn.reset {
  font-size: 12px;
  padding: 0 10px;
  width: auto;
}
.lightbox .toolbar .btn.close {
  background: rgba(239, 68, 68, 0.2);
  border-color: rgba(239, 68, 68, 0.4);
}
.lightbox .toolbar .btn.close:hover {
  background: rgba(239, 68, 68, 0.4);
}
.lightbox .hint {
  position: fixed;
  bottom: 14px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid var(--border);
  padding: 6px 14px;
  border-radius: 999px;
  font-size: 12px;
  color: #555;
  z-index: 10001;
  pointer-events: none;
}

/* ===== 表格 ===== */
.table-wrapper {
  /* 不再强制横向滚动——所有表格按内容自动换行，不出现水平拖拽条 */
  overflow-x: visible;
  margin: 16px 0;
  border: 1px solid var(--border);
  border-radius: 6px;
}
.content table {
  border-collapse: collapse;
  /* 固定布局：列宽按我们设定的比例分配，不会因内容撑开导致横向溢出 */
  table-layout: fixed;
  width: 100%;
  font-size: 13.5px;
  background: #fff;
}
.content thead {
  background: linear-gradient(180deg, #f3f4f6, #e5e7eb);
}
.content th {
  padding: 8px 8px;
  text-align: left;
  font-weight: 600;
  border-bottom: 2px solid var(--border);
  color: #111;
  /* 表头允许换行，避免长表头把列撑宽 */
  white-space: normal;
  word-break: break-word;
  box-sizing: border-box;
}
.content td {
  padding: 6px 8px;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
  /* 内容列：在长字符串/SDC 命令处允许按词换行 */
  word-break: break-word;
  overflow-wrap: anywhere;
  box-sizing: border-box;
}

/* 第一列（属性/类别）：固定为 4 个汉字宽，按字符强制换行
   - box-sizing: border-box 让 width 包含 padding
   - 5.5em ≈ 4em 实际内容 + 16px padding = 4 个 CJK 字符/行 */
.content th:first-child,
.content td:first-child {
  width: 5.5em;
  min-width: 5.5em;
  max-width: 5.5em;
  word-break: break-all;
  background: rgba(37, 99, 235, 0.05);
  font-weight: 600;
  color: #1e3a8a;
}

.content tbody tr:nth-child(even) { background: var(--zebra); }
.content tbody tr:hover { background: #eff6ff; }

/* 表格内代码样式适配 —— 允许换行，避免长命令撑爆列宽 */
.content td code, .content th code {
  font-size: 12.5px;
  white-space: normal;
  word-break: break-all;
}

/* ===== 打印样式 ===== */
@media print {
  .sidebar, .hamburger, .lightbox { display: none !important; }
  .layout { display: block; max-width: 100%; }
  .content { max-width: 100%; padding: 0; margin: 0; }
  .table-wrapper { overflow: visible !important; page-break-inside: auto; }
  .content table { page-break-inside: auto; }
  .content tr { page-break-inside: avoid; }
  /* 打印时第一列加深底色，避免复印模糊 */
  .content th:first-child,
  .content td:first-child {
    background: #e0e7ff !important;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
}

/* 链接 */
.content a { color: var(--primary); text-decoration: none; }
.content a:hover { text-decoration: underline; }

/* 水平线 */
.content hr {
  border: 0;
  border-top: 1px solid var(--border);
  margin: 32px 0;
}

/* ===== 响应式 ===== */
@media (max-width: 900px) {
  .hamburger { display: block; }
  .sidebar {
    transform: translateX(-100%);
    box-shadow: 2px 0 12px rgba(0,0,0,0.15);
  }
  .sidebar.open { transform: translateX(0); }
  .content {
    margin-left: 0;
    padding: 64px 20px 60px;
  }
  pre.mermaid { max-width: 100%; }
  .content table { font-size: 13px; }
}
"""

# ============================================================
# 5) JavaScript（内联）
# ============================================================
JS = r"""
// ===== 包裹 Mermaid 块为 .diagram 容器（lightbox + caption）=====
(function wrapMermaid() {
  document.querySelectorAll('pre.mermaid').forEach(function(p, i) {
    // ★ 在 wrap 之前先把原始文本缓存到 data-source（mermaid auto-render 失败后会清掉 textContent）
    if (!p.dataset.source) p.dataset.source = p.textContent;

    // 找前一个 heading 找 caption
    var prev = p.previousElementSibling;
    var cap = '';
    while (prev && !/^H[1-6]$/.test(prev.tagName) && prev.tagName !== 'BLOCKQUOTE') {
      prev = prev.previousElementSibling;
    }
    if (prev) cap = prev.textContent.replace(/[¶✓]/g, '').trim().slice(0, 80);

    var wrapper = document.createElement('div');
    wrapper.className = 'diagram big';
    if (cap) {
      var capEl = document.createElement('div');
      capEl.className = 'cap';
      capEl.textContent = '📊 ' + cap;
      wrapper.appendChild(capEl);
    }
    var hint = document.createElement('span');
    hint.className = 'zoom-hint';
    hint.textContent = '🔍 点击放大';
    wrapper.appendChild(hint);

    p.parentNode.insertBefore(wrapper, p);
    wrapper.appendChild(p);
  });
})();

// ===== Mermaid 初始化 =====
(function initMermaid() {
  if (typeof mermaid === 'undefined') return;
  // mermaid 10.9.6 在 auto-render (startOnLoad=true) 模式下会失败（Syntax error in text），
  // 原因未明（可能与 wrapMermaid 移动 pre 节点相关）。改用 startOnLoad: false + 手动 mermaid.run，
  // 并从 wrapMermaid 缓存的 data-source 读取原始文本。
  mermaid.initialize({
    startOnLoad: false,
    theme: 'default',
    securityLevel: 'loose',
    flowchart: { useMaxWidth: true, htmlLabels: true },
    sequence:   { useMaxWidth: true },
    gantt:      { useMaxWidth: true },
  });
  // 渲染入口：用保存的原始文本重渲染
  function manualRender() {
    document.querySelectorAll('pre.mermaid').forEach(function(p, idx) {
      var source = p.dataset.source;
      if (!source) return;
      // 清掉 mermaid 自带 auto-render 留下的 error/svg 子元素
      while (p.firstChild) p.removeChild(p.firstChild);
      p.removeAttribute('data-processed');
      // 重新塞回原始文本（仅作为占位符，渲染完成后会被 svg 替换）
      p.appendChild(document.createTextNode(source));
      var id = 'mmd-' + Date.now() + '-' + idx;
      try {
        mermaid.render(id, source).then(function(r) {
          // 清掉占位文本，塞入真正的 SVG
          while (p.firstChild) p.removeChild(p.firstChild);
          p.innerHTML = r.svg;
        }).catch(function(e) {
          console.error('Mermaid render error:', e);
          while (p.firstChild) p.removeChild(p.firstChild);
          p.innerHTML = '<div style="color:#991b1b;padding:12px;background:#fee;border:1px solid #fca5a5;border-radius:6px">Mermaid 渲染失败: ' + e.message + '</div>';
        });
      } catch (e) {
        console.error('Mermaid render exception:', e);
      }
    });
  }
  // 等 mermaid 自带 auto-render 全部跑完再重渲染
  if (document.readyState === 'complete') {
    setTimeout(manualRender, 200);
  } else {
    window.addEventListener('load', function() {
      setTimeout(manualRender, 200);
    });
  }
})();

// ===== highlight.js 初始化 =====
(function initHighlight() {
  if (typeof hljs === 'undefined') return;
  hljs.registerLanguage('tcl', hljsTcl);
  document.querySelectorAll('pre code').forEach(function(block) {
    hljs.highlightElement(block);
  });
})();

// ===== 命令名高亮（SDC 命令）=====
(function highlightCommands() {
  var cmdList = [
    'create_clock','create_generated_clock','set_clock_uncertainty',
    'set_clock_latency','set_clock_transition','set_propagated_clock',
    'set_clock_groups','set_clock_gating_check','set_timing_derate',
    'set_input_delay','set_output_delay','set_input_transition',
    'set_driving_cell','set_drive','set_load',
    'set_false_path','set_multicycle_path','set_max_delay',
    'set_min_delay','set_disable_timing','set_data_check',
    'set_max_fanout','set_max_transition','set_max_capacitance',
    'set_wire_load_model','set_wire_load_mode','set_case_analysis',
    'set_ideal_network','set_dont_touch_network','set_max_area',
    'set_max_leakage_power','set_max_dynamic_power',
    'set_sdc_version','set_unit','set_operating_conditions',
    'set_voltage','set_resistance','set_hierarchy_separator',
    'reset_path','remove_case_analysis','unset_case_analysis',
    'get_clocks','get_ports','get_pins','get_cells','get_nets',
    'all_inputs','all_outputs','all_registers','all_clocks',
    'check_timing','report_timing','report_clocks','report_timing_summary',
    'report_constraints','read_sdc','source'
  ];
  var setSize = 0;
  for (var i = 0; i < cmdList.length; i++) if (cmdList[i].length > setSize) setSize = cmdList[i].length;
  var re = new RegExp('\\b(' + cmdList.join('|') + ')\\b', 'g');

  // 处理所有 inline code（非 pre 内的）
  document.querySelectorAll('.content :not(pre) > code').forEach(function(c) {
    if (c.dataset.cmdDone) return;
    c.dataset.cmdDone = '1';
    var html = c.innerHTML;
    // 跳过已经高亮过的
    if (c.classList.contains('cmd')) return;
    c.innerHTML = html.replace(re, '<span class="cmd">$1</span>');
  });
})();

// ===== Mermaid Lightbox（点击 .diagram 打开放大视图 + 滚轮缩放）=====
(function setupLightbox() {
  var lb       = document.getElementById('lightbox');
  var stage    = document.getElementById('lightbox-stage');
  var inner    = document.getElementById('stage-inner');
  var zoomInfo = document.getElementById('zoom-info');
  var btnClose = document.getElementById('lightbox-close');
  var btnIn    = document.getElementById('zoom-in');
  var btnOut   = document.getElementById('zoom-out');
  var btnReset = document.getElementById('zoom-reset');
  if (!lb || !stage || !inner) return;

  // 缩放状态
  var scale = 1, panX = 0, panY = 0;
  var isPanning = false, panStartX = 0, panStartY = 0, panOrigX = 0, panOrigY = 0;

  function applyTransform() {
    inner.style.transform = 'translate(' + panX + 'px,' + panY + 'px) scale(' + scale + ')';
    if (zoomInfo) zoomInfo.textContent = Math.round(scale * 100) + '%';
  }
  function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
  function setScale(newScale, cx, cy) {
    newScale = clamp(newScale, 0.1, 8);
    // 以 (cx, cy) 为锚点缩放：保持光标/中心点视觉位置不变
    var ratio = newScale / scale;
    panX = cx - (cx - panX) * ratio;
    panY = cy - (cy - panY) * ratio;
    scale = newScale;
    applyTransform();
  }
  function fitToScreen() {
    var svg = inner.querySelector('svg');
    if (!svg) return;
    // 关键：先恢复 transform 才能正确读 svg 原始尺寸
    inner.style.transform = 'translate(0,0) scale(1)';
    var w = svg.getBoundingClientRect().width  || svg.viewBox.baseVal.width;
    var h = svg.getBoundingClientRect().height || svg.viewBox.baseVal.height;
    if (!w || !h) { scale = 1; panX = 0; panY = 0; applyTransform(); return; }
    var sw = stage.clientWidth  - 64;  // 留点 padding
    var sh = stage.clientHeight - 64;
    var s = Math.min(sw / w, sh / h, 1);  // 不放大超过原图
    scale = s;
    panX = (sw - w * s) / 2 + 32;
    panY = (sh - h * s) / 2 + 32;
    applyTransform();
  }

  function open(diagram) {
    inner.innerHTML = '';
    var svg = diagram.querySelector('svg');
    if (svg) {
      var clone = svg.cloneNode(true);
      // 关键：去掉 mermaid 默认 width="100%"，并按 viewBox 设自然尺寸
      // 否则浏览器不知道 SVG 应该是多大（只有 viewBox 没有 width/height 时部分浏览器 fallback 到 300x150）
      var vb = clone.getAttribute('viewBox');
      if (vb) {
        var parts = vb.split(/\s+/);
        if (parts.length === 4) {
          var vw = parseFloat(parts[2]);
          var vh = parseFloat(parts[3]);
          if (vw > 0 && vh > 0) {
            clone.setAttribute('width',  vw);
            clone.setAttribute('height', vh);
          }
        }
      }
      // 去掉 mermaid 给的 style="max-width:..." 限制
      clone.removeAttribute('style');
      inner.appendChild(clone);
    } else {
      var pre = diagram.querySelector('pre.mermaid');
      if (pre) inner.appendChild(pre.cloneNode(true));
    }
    lb.classList.add('open');
    document.body.style.overflow = 'hidden';
    // 等 SVG 真实尺寸可读后再 fit
    requestAnimationFrame(fitToScreen);
  }
  function close() {
    lb.classList.remove('open');
    document.body.style.overflow = '';
    scale = 1; panX = 0; panY = 0;
  }

  // 打开
  document.addEventListener('click', function(e) {
    var d = e.target.closest('.diagram');
    if (d && !lb.classList.contains('open')) {
      e.preventDefault();
      open(d);
    }
  });
  // 关闭
  if (btnClose) btnClose.addEventListener('click', close);
  lb.addEventListener('click', function(e) { if (e.target === lb) close(); });

  // 滚轮缩放（Ctrl/Cmd + 滚轮 或 直接滚轮）
  stage.addEventListener('wheel', function(e) {
    if (!lb.classList.contains('open')) return;
    e.preventDefault();
    var rect = stage.getBoundingClientRect();
    var cx = e.clientX - rect.left - stage.scrollLeft;
    var cy = e.clientY - rect.top  - stage.scrollTop;
    // 缩放方向：向上滚 = 放大
    var delta = e.deltaY < 0 ? 1.15 : 1 / 1.15;
    setScale(scale * delta, cx, cy);
  }, { passive: false });

  // 拖动平移（左键按住）
  stage.addEventListener('mousedown', function(e) {
    if (e.button !== 0) return;
    isPanning = true;
    panStartX = e.clientX; panStartY = e.clientY;
    panOrigX  = panX;     panOrigY  = panY;
    stage.style.cursor = 'grabbing';
    e.preventDefault();
  });
  document.addEventListener('mousemove', function(e) {
    if (!isPanning) return;
    panX = panOrigX + (e.clientX - panStartX);
    panY = panOrigY + (e.clientY - panStartY);
    applyTransform();
  });
  document.addEventListener('mouseup', function() {
    if (isPanning) { isPanning = false; stage.style.cursor = 'grab'; }
  });

  // 缩放按钮
  if (btnIn)    btnIn.addEventListener('click', function() {
    setScale(scale * 1.25, stage.clientWidth/2, stage.clientHeight/2);
  });
  if (btnOut)   btnOut.addEventListener('click', function() {
    setScale(scale / 1.25, stage.clientWidth/2, stage.clientHeight/2);
  });
  if (btnReset) btnReset.addEventListener('click', fitToScreen);

  // 键盘快捷键
  document.addEventListener('keydown', function(e) {
    if (!lb.classList.contains('open')) return;
    if (e.key === 'Escape')     { close(); return; }
    if (e.key === '+' || e.key === '=') { setScale(scale * 1.25, stage.clientWidth/2, stage.clientHeight/2); e.preventDefault(); }
    if (e.key === '-' || e.key === '_') { setScale(scale / 1.25, stage.clientWidth/2, stage.clientHeight/2); e.preventDefault(); }
    if (e.key === '0')          { fitToScreen(); e.preventDefault(); }
  });
})();

// ===== Callout 增强：检测 blockquote 首个 emoji/字符判断类型 =====
(function enhanceCallouts() {
  // 触发关键词到类名映射
  var map = [
    { re: /^[⚠⚡❗❌🚨]/,                    cls: 'warn'    },
    { re: /^[💡✅✓✔🎯📌🌟⭐]/,         cls: 'tip'     },
    { re: /^[❌🛑⛔🚫🔴❗]/,            cls: 'danger'  },
    { re: /^[📘📖📚📝ℹℹ️🛈🎓]/,         cls: 'info'    },
    { re: /^[📌🔖💎🧠🔍🧩🪄✨]/,         cls: 'note'    },
    { re: /^(注意|提示|警告|危险|说明|Tip|Warning|Note|Info|Danger|⚠|💡|❌|📘)/, cls: null }, // 文本触发
  ];
  document.querySelectorAll('.content blockquote').forEach(function(bq) {
    if (bq.dataset.callout) return;
    bq.dataset.callout = '1';
    var first = (bq.firstElementChild || bq).textContent.trim();
    for (var i = 0; i < map.length; i++) {
      if (map[i].re.test(first)) {
        if (map[i].cls) bq.classList.add(map[i].cls);
        return;
      }
    }
  });
})();

// ===== 标题编号前缀包装（"一、" "1.1" "3.2.5a" → span.num-prefix）=====
(function wrapNumPrefix() {
  // 匹配 H2 文本开头的中文章号：X、 (X 为一/二/三...十)
  var h2pat = /^([一二三四五六七八九十]+、)\s*/;
  // 匹配 H3-H5 文本开头的阿拉伯编号：1.1 / 3.1.1 / 3.2.5a 等
  var hNpat = /^(\d+(?:\.\d+)+(?:[a-z])?)\s*/;
  document.querySelectorAll('.content h2, .content h3, .content h4, .content h5').forEach(function(h) {
    if (h.querySelector('.num-prefix')) return;
    // 取第一个文本节点（避免处理含 HTML 的 heading）
    var first = null;
    for (var i = 0; i < h.childNodes.length; i++) {
      if (h.childNodes[i].nodeType === 3) { first = h.childNodes[i]; break; }
    }
    if (!first) return;
    var txt = first.textContent;
    var m = (h.tagName === 'H2' ? h2pat.exec(txt) : hNpat.exec(txt));
    if (!m) return;
    var num = m[1];
    var rest = txt.slice(num.length);
    var span = document.createElement('span');
    span.className = 'num-prefix';
    span.textContent = num;
    var restNode = document.createTextNode(rest);
    h.replaceChild(span, first);
    if (rest) h.insertBefore(restNode, span.nextSibling);
  });
})();

// ===== H1 副标题切分：在 H1 第一个 "——" 处拆成主 + 副 =====
(function splitH1Subtitle() {
  var h1 = document.querySelector('.content > h1:first-child');
  if (!h1 || h1.querySelector('.h1-sub')) return;
  var txt = h1.textContent;
  var idx = txt.indexOf('——');
  if (idx < 0) idx = txt.indexOf('--');
  if (idx < 0) return;
  var main = txt.slice(0, idx).trim();
  var sub  = txt.slice(idx).trim();   // 保留 "——" 前缀
  h1.innerHTML = '';
  h1.appendChild(document.createTextNode(main));
  var span = document.createElement('span');
  span.className = 'h1-sub';
  span.textContent = sub;
  h1.appendChild(span);
})();


(function starPills() {
  var pattern = /⭐/g;
  document.querySelectorAll('.content h2, .content h3, .content h4, .content h5').forEach(function(h) {
    if (h.querySelector('.star-pill')) return;
    var html = h.innerHTML;
    if (pattern.test(html)) {
      h.innerHTML = html.replace(/⭐/g, '<span class="star-pill">⭐</span>');
    }
  });
})();

// ===== 锚点链接 =====
(function addAnchorLinks() {
  var headings = document.querySelectorAll('.content h2, .content h3, .content h4, .content h5');
  headings.forEach(function(h) {
    if (!h.id) return;
    var a = document.createElement('a');
    a.href = '#' + h.id;
    a.className = 'anchor-link';
    a.textContent = '¶';
    a.title = '复制锚点链接';
    a.addEventListener('click', function(e) {
      e.preventDefault();
      var url = location.origin + location.pathname + '#' + h.id;
      history.replaceState(null, '', '#' + h.id);
      if (navigator.clipboard) {
        navigator.clipboard.writeText(url).then(function() {
          a.textContent = '✓';
          setTimeout(function() { a.textContent = '¶'; }, 1200);
        });
      }
      h.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    h.appendChild(a);
  });
})();

// ===== 代码块复制按钮 =====
(function setupCopyButtons() {
  document.querySelectorAll('.copy-btn').forEach(function(btn) {
    btn.addEventListener('click', function(e) {
      e.preventDefault();
      var codeBlock = btn.closest('.code-block');
      var code = codeBlock.querySelector('code');
      if (!code) return;
      var text = code.textContent;
      var done = function() {
        btn.textContent = '已复制';
        btn.classList.add('copied');
        setTimeout(function() {
          btn.textContent = '复制';
          btn.classList.remove('copied');
        }, 1500);
      };
      if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(done).catch(function() {
          fallbackCopy(text);
          done();
        });
      } else {
        fallbackCopy(text);
        done();
      }
    });
  });
  function fallbackCopy(text) {
    var ta = document.createElement('textarea');
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
  }
})();

// ===== 导航折叠 =====
(function setupNavToggle() {
  document.querySelectorAll('.nav-toggle').forEach(function(btn) {
    btn.addEventListener('click', function(e) {
      e.preventDefault();
      e.stopPropagation();
      var li = btn.closest('li');
      if (li) li.classList.toggle('open');
    });
  });
  // 默认展开前两层
  document.querySelectorAll('.nav-tree > li').forEach(function(li) {
    if (li.classList.contains('has-children')) li.classList.add('open');
  });
})();

// ===== Scroll-spy：当前章节高亮 =====
(function setupScrollSpy() {
  var headings = Array.from(document.querySelectorAll('.content h2, .content h3, .content h4, .content h5'));
  if (!headings.length) return;
  var navLinks = Array.from(document.querySelectorAll('.nav-tree a[data-anchor]'));
  var linkMap = {};
  navLinks.forEach(function(a) { linkMap[a.dataset.anchor] = a; });

  function setActive(id) {
    navLinks.forEach(function(a) { a.classList.remove('active'); });
    // 高亮当前 + 展开所有祖先
    var active = linkMap[id];
    if (active) {
      active.classList.add('active');
      var li = active.closest('li');
      while (li) {
        if (li.classList.contains('has-children')) li.classList.add('open');
        li = li.parentElement ? li.parentElement.closest('li.has-children') : null;
      }
    }
  }

  // 使用 IntersectionObserver
  var visible = new Map();
  var io = new IntersectionObserver(function(entries) {
    entries.forEach(function(e) {
      if (e.isIntersecting) visible.set(e.target.id, e);
      else visible.delete(e.target.id);
    });
    // 选最靠近顶部的可见 heading
    var topId = null, topY = Infinity;
    visible.forEach(function(e, id) {
      var y = e.boundingClientRect.top;
      if (y < topY && y >= -100) { topY = y; topId = id; }
    });
    if (topId) setActive(topId);
  }, { rootMargin: '0px 0px -70% 0px', threshold: [0, 1] });
  headings.forEach(function(h) { if (h.id) io.observe(h); });

  // 初次进入：如果有 hash 直接定位
  if (location.hash) {
    setTimeout(function() { setActive(location.hash.slice(1)); }, 200);
  } else if (headings[0]) {
    setActive(headings[0].id);
  }
})();

// ===== 汉堡菜单 =====
(function setupHamburger() {
  var btn = document.getElementById('hamburger');
  var sb  = document.getElementById('sidebar');
  if (!btn || !sb) return;
  btn.addEventListener('click', function() {
    sb.classList.toggle('open');
  });
  // 点击内容区关闭侧栏（仅移动端）
  document.querySelector('.content').addEventListener('click', function(e) {
    if (window.innerWidth <= 900 && sb.classList.contains('open')) {
      if (e.target.tagName === 'A' && e.target.getAttribute('href') &&
          e.target.getAttribute('href').startsWith('#')) {
        sb.classList.remove('open');
      }
    }
  });
})();

// ===== 外部链接新标签打开 =====
(function externalLinks() {
  document.querySelectorAll('.content a[href^="http"]').forEach(function(a) {
    a.setAttribute('target', '_blank');
    a.setAttribute('rel', 'noopener noreferrer');
  });
})();
"""

# ============================================================
# 6) 拼装最终 HTML
# ============================================================
final = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>数字IC的SDC设计——从入门到精通</title>
<meta name="description" content="SDC_HANDBOOK 单文件 HTML 版，含可折叠目录、Mermaid 渲染、代码高亮与一键复制。">
<script src="https://cdn.jsdelivr.net/npm/mermaid@10.9.6/dist/mermaid.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/highlight.js@11/lib/core.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/highlight.js@11/lib/languages/tcl.min.js"></script>
<style>
{CSS}
</style>
</head>
<body>
<button class="hamburger" id="hamburger" aria-label="打开目录">☰</button>
<div class="layout">
<aside class="sidebar" id="sidebar">
  <div class="sidebar-header">
    <div>
      <h1>数字 IC 设计 · SDC 实战</h1>
    </div>
  </div>
  <div class="sidebar-content">
    {nav_html}
  </div>
</aside>
<main class="content">
{body_html}
</main>
</div>
<!-- Mermaid Lightbox -->
<div class="lightbox" id="lightbox" role="dialog" aria-label="图表放大查看">
  <div class="toolbar">
    <span class="title">📊 图表放大查看</span>
    <div>
      <span class="zoom-info" id="zoom-info">100%</span>
      <button class="btn" id="zoom-out" aria-label="缩小" title="缩小 (-)">−</button>
      <button class="btn" id="zoom-in" aria-label="放大" title="放大 (+)">+</button>
      <button class="btn reset" id="zoom-reset" aria-label="重置" title="重置 (0)">100%</button>
      <button class="btn close" id="lightbox-close" aria-label="关闭" title="关闭 (ESC)">×</button>
    </div>
  </div>
  <div class="stage" id="lightbox-stage">
    <div class="stage-inner" id="stage-inner"></div>
  </div>
  <div class="hint">滚轮缩放 · 拖动平移 · +/- 调整 · 0 重置 · ESC 关闭</div>
</div>
<script>
{JS}
</script>
</body>
</html>
"""

OUTPUT.write_text(final, encoding='utf-8')
size_mb = OUTPUT.stat().st_size / 1024 / 1024
print(f"✓ 转换完成: {OUTPUT}")
print(f"  文件大小: {size_mb:.2f} MB")
print(f"  标题数:   {len(toc_tokens)} (H2-H5)")
print(f"  Mermaid 块: {body_html.count('<pre class=\"mermaid\">')}")
print(f"  代码块:   {body_html.count('class=\"code-block\"')}")
print(f"  表格:     {body_html.count('class=\"table-wrapper\"')}")