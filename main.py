"""
Android Titan Pro Suite - Unified Main Entry Point
Supports running the CLI, launching the API server, or running quick diagnostics.
"""

import sys
import argparse


def main():
    parser = argparse.ArgumentParser(description="Android Titan Pro Multi-Brand GSM Suite")
    parser.add_argument("--cli", action="store_true", help="Launch interactive CLI")
    parser.add_argument("--server", action="store_true", help="Start local FastAPI hardware server")
    parser.add_argument("--port", type=int, default=8000, help="Port for API server (default 8000)")
    parser.add_argument("--host", type=str, default="127.0.0.1", help="Host for API server (default 127.0.0.1)")

    args = parser.parse_args()

    if args.server:
        import uvicorn
        print(f"Starting Android Titan Pro API Server on http://{args.host}:{args.port}...")
        uvicorn.run("api_server:app", host=args.host, port=args.port, reload=False)
    else:
        from cli import TitanCLI
        cli = TitanCLI()
        cli.run()


if __name__ == "__main__":
    main()
