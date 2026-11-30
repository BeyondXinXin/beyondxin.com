import json
from pathlib import Path

from mkdocs.exceptions import PluginError
from mkdocs.plugins import event_priority
from mkdocs.structure.files import File


SECTIONS = {"Qt", "VTK", "C++", "编程", "系统", "我的项目"}


def page_title(path):
    with path.open(encoding="utf-8-sig") as note:
        for line in note:
            if line.strip().startswith("# "):
                return line.strip()[2:].strip()
    return path.stem


@event_priority(100)
def on_files(files, config):
    vault = Path(config.config_file_path).resolve().parent.parent / "MyNote"
    settings = vault / ".obsidian/plugins/mynote-essentials/data.json"
    order = json.loads(settings.read_text(encoding="utf-8-sig"))["order"]

    def in_project_order(folder, pages):
        names = order.get(folder, [])
        if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
            raise PluginError(f"MyNote 排序格式错误：{folder}")
        missing = pages.keys() - set(names)
        if missing:
            raise PluginError(f"MyNote 排序缺少 {folder} 下的 {', '.join(sorted(missing))}，请在 Obsidian 同步排序后推送。")
        return [pages[name] for name in dict.fromkeys(names) if name in pages]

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
                relative = child.relative_to(vault).as_posix()
                file = File(relative, str(vault), config.site_dir, config.use_directory_urls)
                files.append(file)
                if file.is_documentation_page():
                    pages[child.name] = {page_title(child): relative}
        return in_project_order(folder.relative_to(vault).as_posix(), pages)

    sections = {}
    for name in SECTIONS:
        directory = vault / name
        if not directory.is_dir() or directory.is_symlink():
            raise PluginError(f"找不到要发布的 MyNote 目录：{name}")
        pages = section(directory)
        if pages:
            sections[name] = {name: pages}
    config.nav = in_project_order("/", sections)
    if not config.nav:
        raise PluginError("MyNote 笔记导航为空，请检查子模块和排序配置。")
