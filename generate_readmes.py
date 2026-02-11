import os
import re
import sys
from datetime import datetime

ROOT = os.path.abspath(os.getcwd())

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".idea", ".vscode"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg"}

def human_size(n: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    size = float(n)
    i = 0
    while size >= 1024 and i < len(units) - 1:
        size /= 1024.0
        i += 1
    return f"{size:.2f} {units[i]}"

def read_title_from_html(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        m = re.search(r"<title[^>]*>(.*?)</title>", content, re.IGNORECASE | re.DOTALL)
        if m:
            return re.sub(r"\s+", " ", m.group(1)).strip()
        m = re.search(r"<h1[^>]*>(.*?)</h1>", content, re.IGNORECASE | re.DOTALL)
        if m:
            return re.sub(r"\s+", " ", m.group(1)).strip()
    except Exception:
        pass
    return ""

def read_heading_from_md(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if s.startswith("#"):
                    return s.lstrip("#").strip()
    except Exception:
        pass
    return ""

def classify_ext(ext: str) -> str:
    e = ext.lower()
    if e in {".html", ".htm"}:
        return "HTML"
    if e in {".md", ".markdown"}:
        return "Markdown"
    if e in {".txt"}:
        return "Text"
    if e in IMAGE_EXTS:
        return "Image"
    if e in {".js", ".ts", ".tsx", ".jsx"}:
        return "Script"
    if e in {".css", ".scss", ".sass"}:
        return "Style"
    if e in {".py"}:
        return "Python"
    return e[1:].upper() if e else "Unknown"

def generate_for_dir(dirpath: str):
    entries = []
    for name in sorted(os.listdir(dirpath)):
        if name in SKIP_DIRS:
            continue
        p = os.path.join(dirpath, name)
        if os.path.isdir(p):
            continue
        try:
            size = os.path.getsize(p)
        except OSError:
            size = 0
        ext = os.path.splitext(name)[1]
        entries.append((name, ext, size, p))
    if not entries:
        content = []
        content.append(f"目录: {os.path.basename(dirpath) or dirpath}")
        content.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        content.append("内容概览: 空目录")
        content.append("文件列表: 无")
        return "\n".join(content) + "\n"
    type_count = {}
    for _, ext, _, _ in entries:
        t = classify_ext(ext)
        type_count[t] = type_count.get(t, 0) + 1
    title = ""
    for name, ext, _, p in entries:
        if ext.lower() in {".html", ".htm"}:
            title = read_title_from_html(p)
            if title:
                break
    if not title:
        for name, ext, _, p in entries:
            if ext.lower() in {".md", ".markdown"}:
                title = read_heading_from_md(p)
                if title:
                    break
    lines = []
    lines.append(f"目录: {os.path.basename(dirpath) or dirpath}")
    lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    if title:
        lines.append(f"摘要: {title}")
    lines.append(
        "类型统计: " + ", ".join([f"{k} {type_count[k]} 个" for k in sorted(type_count.keys())])
    )
    lines.append("文件列表:")
    for name, ext, size, p in entries:
        t = classify_ext(ext)
        desc = ""
        if t == "HTML":
            desc = read_title_from_html(p)
        elif t == "Markdown":
            desc = read_heading_from_md(p)
        if desc:
            lines.append(f"- {name}  [{t}]  {human_size(size)}  -> {desc}")
        else:
            lines.append(f"- {name}  [{t}]  {human_size(size)}")
    return "\n".join(lines) + "\n"

def write_readme(dirpath: str, content: str):
    path = os.path.join(dirpath, "readme.txt")
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    except Exception as e:
        print(f"写入失败: {path}: {e}", file=sys.stderr)

def main():
    for current_dir, subdirs, files in os.walk(ROOT):
        base = os.path.basename(current_dir)
        if base in SKIP_DIRS or "/.git/" in current_dir or current_dir.endswith("/.git"):
            subdirs[:] = [d for d in subdirs if d not in SKIP_DIRS]
            continue
        content = generate_for_dir(current_dir)
        write_readme(current_dir, content)
    print("已生成 readme.txt")

if __name__ == "__main__":
    main()
