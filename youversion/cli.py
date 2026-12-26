"""Call any Client method from the shell: `youversion get_passage 3034 JHN.3.16`."""

from __future__ import annotations

import inspect
import json
import sys

from .client import Client, YouVersionError


def _value(text: str):
    try:
        return json.loads(text)
    except ValueError:
        return text


def _methods() -> list[str]:
    return [
        name
        for name, fn in inspect.getmembers(Client, inspect.isfunction)
        if not name.startswith("_") and name != "paginate"
    ]


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ("-h", "--help") or argv[0] not in _methods():
        print("usage: youversion <method> [arg ...] [--name=value ...]\n")
        print("Reads the app key from YOUVERSION_APP_KEY. Methods:")
        for name in _methods():
            params = list(inspect.signature(getattr(Client, name)).parameters)[1:]
            print(f"  {name}({', '.join(params)})")
        return 0 if argv and argv[0] in ("-h", "--help") else 2

    args, kwargs = [], {}
    for item in argv[1:]:
        if item.startswith("--") and "=" in item:
            key, _, value = item[2:].partition("=")
            kwargs[key.replace("-", "_")] = _value(value)
        else:
            args.append(_value(item))
    try:
        result = getattr(Client(), argv[0])(*args, **kwargs)
    except (YouVersionError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    print(
        result
        if isinstance(result, str)
        else json.dumps(result, indent=2, ensure_ascii=False)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
