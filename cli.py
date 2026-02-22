import argparse
import webbrowser

import db
import fetcher


def print_rows(rows):
    for r in rows:
        print("[{}] {}".format(r["id"], r["title"] or r["url"]))
        print("    {}".format(r["url"]))
        if r["summary"]:
            print("    {}".format(r["summary"][:120]))
        if r["tags"]:
            print("    tags: {}".format(r["tags"]))
        if r["note"]:
            print("    note: {}".format(r["note"]))
        print()


def cmd_save(args):
    note = " ".join(args.note) if args.note else None
    print("Fetching {}...".format(args.url))
    title, summary, tags = fetcher.save(args.url, note)
    db.save_bookmark(args.url, title, summary, tags, note)
    print("Saved: {}".format(title))
    print("Tags: {}".format(tags))
    print("Summary: {}".format(summary))


def cmd_search(args):
    query = " ".join(args.query)
    rows = db.search_bookmarks(query)
    if not rows:
        print("No results for '{}'".format(query))
        return
    print_rows(rows)


def cmd_list(args):
    rows = db.list_all()
    if not rows:
        print("No bookmarks yet.")
        return
    print_rows(rows)


def cmd_tag(args):
    rows = db.by_tag(args.tagname)
    if not rows:
        print("No bookmarks tagged '{}'".format(args.tagname))
        return
    print_rows(rows)


def cmd_recent(args):
    rows = db.recent()
    if not rows:
        print("No bookmarks yet.")
        return
    print_rows(rows)


def cmd_open(args):
    row = db.get_by_id(args.id)
    if not row:
        print("Bookmark {} not found.".format(args.id))
        return
    print("Opening {}".format(row["url"]))
    webbrowser.open(row["url"])


def cmd_delete(args):
    row = db.get_by_id(args.id)
    if not row:
        print("Bookmark {} not found.".format(args.id))
        return
    db.delete_bookmark(args.id)
    print("Deleted: {}".format(row["title"] or row["url"]))


def main():
    parser = argparse.ArgumentParser(prog="bb", description="BookBrain — AI bookmark manager")
    sub = parser.add_subparsers(dest="command")

    p_save = sub.add_parser("save", help="Save a URL with AI summary")
    p_save.add_argument("url")
    p_save.add_argument("note", nargs="*", help="Optional note")

    p_search = sub.add_parser("search", help="Full-text search bookmarks")
    p_search.add_argument("query", nargs="+")

    sub.add_parser("list", help="List all bookmarks")

    p_tag = sub.add_parser("tag", help="Filter by tag")
    p_tag.add_argument("tagname")

    sub.add_parser("recent", help="Show last 10 bookmarks")

    p_open = sub.add_parser("open", help="Open bookmark in browser")
    p_open.add_argument("id", type=int)

    p_del = sub.add_parser("delete", help="Delete a bookmark")
    p_del.add_argument("id", type=int)

    args = parser.parse_args()
    commands = {
        "save": cmd_save,
        "search": cmd_search,
        "list": cmd_list,
        "tag": cmd_tag,
        "recent": cmd_recent,
        "open": cmd_open,
        "delete": cmd_delete,
    }
    if args.command in commands:
        commands[args.command](args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
