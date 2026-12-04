import json
from pathlib import Path

from mkdocs.exceptions import PluginError
from mkdocs.plugins import event_priority
from mkdocs.structure.files import File


def page_title(path):
    with path.open(encoding="utf-8-sig") as note:
        for line in note:
            if line.strip().startswith("# "):
                return line.strip()[2:].strip()
    return path.stem


def read_order(vault):
    path = vault / "mynote-order.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise PluginError(f"无法读取 MyNote 排序文件 {path}：{error}") from error

    if not isinstance(data, dict) or not isinstance(data.get("order"), dict):
        raise PluginError(f"MyNote 排序格式错误：{path} 缺少 order 目录映射。")
    return data["order"]


@event_priority(100)
def on_files(files, config):
    vault = Path(config.config_file_path).resolve().parent.parent / "MyNote"
    workspace = vault / "_Notes"
    if not workspace.is_dir() or workspace.is_symlink():
        raise PluginError(f"找不到要发布的 MyNote 工作区：{workspace}")
    order = read_order(vault)

    def in_project_order(folder, pages):
        names = order.get(folder, [])
        if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
            raise PluginError(f"MyNote 排序格式错误：{folder}")
        ranks = {name: index for index, name in enumerate(names)}
        missing = pages.keys() - ranks.keys()
        if missing:
            raise PluginError(f"MyNote 排序缺少 {folder} 下的 {', '.join(sorted(missing))}，请在 Obsidian 同步排序后推送。")
        return [pages[name] for name in sorted(pages, key=ranks.__getitem__)]

    def section(folder):
        pages = {}
        for child in folder.iterdir():
            if child.name.startswith(".") or child.is_symlink():
                continue
            if child.is_dir():
                children = section(child)
                if children:
                    pages[child.name] = {child.name: children}
            elif child.is_file():
                relative = child.relative_to(workspace).as_posix()
                file = File(relative, str(workspace), config.site_dir, config.use_directory_urls)
                files.append(file)
                if file.is_documentation_page():
                    title = "首页" if relative == "index.md" else page_title(child)
                    pages[child.name] = {title: relative}
        return in_project_order(folder.relative_to(vault).as_posix(), pages)

    config.nav = section(workspace)
    if not config.nav:
        raise PluginError("MyNote 笔记导航为空，请检查子模块和排序配置。")
