import argparse
import os
import sys
from pathlib import Path

from buddy.ask import EmptyQuestion, ask
from buddy.config import load_settings
from buddy.evaluate import run_eval
from buddy.index import IndexLoadError, build_index, load_index

REPO_ROOT = Path(__file__).resolve().parent.parent


def _default_models(settings):
    from buddy.models import GeminiModels

    return GeminiModels(settings)


def main(argv=None, *, models=None, root=None) -> int:
    parser = argparse.ArgumentParser(prog="buddy")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("index", help="build index.json from docs/")
    sub.add_parser("eval", help="run evals/golden.jsonl")
    p_serve = sub.add_parser("serve", help="start the HTTP service")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8000)))
    p_ask = sub.add_parser("ask", help="ask one question")
    p_ask.add_argument("question")
    args = parser.parse_args(argv)

    root = Path(root) if root else REPO_ROOT
    if args.command == "serve":
        import uvicorn

        from buddy.api import create_app

        uvicorn.run(create_app(root=root), host=args.host, port=args.port)
        return 0
    docs, index_path = root / "docs", root / "index.json"
    try:
        settings = load_settings({} if models else None)
        models = models or _default_models(settings)
        if args.command == "index":
            data = build_index(docs, index_path, models)
            n_docs = len({c["file"] for c in data["chunks"]})
            print(f"Indexed {len(data['chunks'])} chunks from {n_docs} docs.")
        elif args.command == "ask":
            reply = ask(args.question, load_index(index_path), models, settings.threshold)
            print(reply.model_dump_json(indent=2))
        elif args.command == "eval":
            return run_eval(root / "evals" / "golden.jsonl", load_index(index_path), models, settings.threshold)
    except (IndexLoadError, EmptyQuestion) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:  # only the type is shown: messages can echo request details
        print(f"Error: model service failed ({type(e).__name__}).", file=sys.stderr)
        return 1
    return 0
