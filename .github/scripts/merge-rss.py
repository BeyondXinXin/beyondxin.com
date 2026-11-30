from datetime import UTC, datetime
from email.utils import format_datetime, parsedate_to_datetime
from pathlib import Path
from xml.etree import ElementTree as ET


def merge_feeds(blog_feed: Path, books_feed: Path) -> None:
    ET.register_namespace("atom", "http://www.w3.org/2005/Atom")
    ET.register_namespace("content", "http://purl.org/rss/1.0/modules/content/")
    dc_namespace = "http://purl.org/dc/elements/1.1/"
    ET.register_namespace("dc", dc_namespace)

    feed = ET.parse(blog_feed)
    channel = feed.find("channel")
    books_channel = ET.parse(books_feed).find("channel")
    if channel is None or books_channel is None:
        raise ValueError("Expected RSS channels in both site builds")

    items = []
    for item in channel.findall("item"):
        channel.remove(item)
        if item.findtext("category") != "读书笔记":
            items.append(item)

    for item in books_channel.findall("item"):
        category = ET.Element("category")
        category.text = "读书笔记"
        item.insert(0, category)

        author = item.find("author")
        if author is not None and "@" not in (author.text or ""):
            author.tag = f"{{{dc_namespace}}}creator"
        items.append(item)

    last_build_date = channel.find("lastBuildDate")
    if last_build_date is None:
        last_build_date = ET.SubElement(channel, "lastBuildDate")
    last_build_date.text = format_datetime(datetime.now(UTC), usegmt=True)
    channel.extend(sorted(items, key=lambda item: parsedate_to_datetime(item.findtext("pubDate")), reverse=True))
    feed.write(blog_feed, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    merge_feeds(Path("site-beyondxin/dist/rss.xml"), Path("site-books.beyondxin/dist/atom.xml"))
