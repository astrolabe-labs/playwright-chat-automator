"""
Command-line interface for Playwright Chat Automator.
"""

import argparse
import os
import sys
from pathlib import Path

from . import ChatAutomator


def main():
    parser = argparse.ArgumentParser(
        description="Automate chat interfaces using persistent browser sessions.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --profile ./profiles/my-chat
  %(prog)s --profile ./profiles/my-chat --config custom-threads.json
  %(prog)s --profile ./profiles/my-chat --headless --delay 60
        """
    )
    
    parser.add_argument(
        "--profile", "-p",
        default=os.environ.get("CHAT_AUTOMATOR_PROFILE"),
        help="Path to Chrome user data directory with authenticated session"
    )
    
    parser.add_argument(
        "--config", "-c",
        default="config/threads.json",
        help="Path to threads configuration file (default: config/threads.json)"
    )
    
    parser.add_argument(
        "--headless",
        action="store_true",
        default=os.environ.get("CHAT_AUTOMATOR_HEADLESS", "").lower() in ("true", "1", "yes"),
        help="Run browser without visible window"
    )
    
    parser.add_argument(
        "--timeout", "-t",
        type=int,
        default=int(os.environ.get("CHAT_AUTOMATOR_TIMEOUT", 120)),
        help="Response timeout in seconds (default: 120)"
    )
    
    parser.add_argument(
        "--delay", "-d",
        type=int,
        default=int(os.environ.get("CHAT_AUTOMATOR_DELAY", 30)),
        help="Delay between threads in seconds (default: 30)"
    )
    
    parser.add_argument(
        "--log-dir",
        default=os.environ.get("CHAT_AUTOMATOR_LOG_DIR", "./logs"),
        help="Directory for log files (default: ./logs)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Print detailed progress to console"
    )
    
    args = parser.parse_args()
    
    # Validate profile is provided
    if not args.profile:
        print("Error: --profile is required (or set CHAT_AUTOMATOR_PROFILE env var)")
        sys.exit(1)
    
    # Validate paths
    profile_path = Path(args.profile)
    if not profile_path.exists():
        print(f"Error: Profile path not found: {profile_path}")
        print(f"\nTo create a profile:")
        print(f"  1. Run: google-chrome --user-data-dir={profile_path}")
        print(f"  2. Log in to your chat interface")
        print(f"  3. Complete any Cloudflare verification")
        print(f"  4. Close the browser")
        sys.exit(1)
    
    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Error: Config file not found: {config_path}")
        print(f"\nCreate a threads.json file with your thread URLs.")
        print(f"See README.md for format.")
        sys.exit(1)
    
    # Run
    if args.verbose:
        print("=" * 50)
        print("PLAYWRIGHT CHAT AUTOMATOR")
        print("=" * 50)
        print(f"Profile: {profile_path}")
        print(f"Config: {config_path}")
        print(f"Headless: {args.headless}")
        print(f"Timeout: {args.timeout}s")
        print(f"Delay: {args.delay}s")
        print("=" * 50)
        print()
    
    try:
        automator = ChatAutomator(
            profile_path=str(profile_path),
            headless=args.headless,
            response_timeout=args.timeout,
            inter_thread_delay=args.delay,
            log_dir=args.log_dir
        )
        
        results = automator.run(str(config_path))
        
        # Print summary
        print()
        print("=" * 50)
        print("RESULTS")
        print("=" * 50)
        
        success_count = sum(1 for r in results.values() if r.success)
        print(f"Successful: {success_count}/{len(results)}")
        print()
        
        for name, result in results.items():
            status = "✓" if result.success else "✗"
            print(f"  {status} {name}")
            if result.error:
                print(f"      Error: {result.error}")
        
        print()
        print(f"Logs saved to: {args.log_dir}")
        
        # Exit with error code if any failures
        if success_count < len(results):
            sys.exit(1)
            
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
