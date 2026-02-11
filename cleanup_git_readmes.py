import os
ROOT = os.path.abspath(os.getcwd())
git_root = os.path.join(ROOT, ".git")
deleted = 0
for cur, subdirs, files in os.walk(git_root):
    for f in files:
        if f == "readme.txt":
            p = os.path.join(cur, f)
            try:
                os.remove(p)
                deleted += 1
            except Exception:
                pass
print(f"已删除 .git 中的 readme.txt: {deleted} 个")
