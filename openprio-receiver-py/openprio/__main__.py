#!/usr/bin/env python3
"""
OpenPrio MQTT Receiver - Module entry point.

Allows running the package as a module:
    python -m openprio [options]

This delegates to the main entry point functionality.
"""

import sys
from .client import OpenPrioClient
from .models import OpenPrioMessage
import argparse
import logging
from typing import Optional


def setup_logging(verbose: bool = False) -> None:
    """Configure logging output."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    if not verbose:
        logging.getLogger('paho.mqtt').setLevel(logging.WARNING)


def main() -> int:
    """Main entry point for module execution."""
    parser = argparse.ArgumentParser(
        description='OpenPrio MQTT Receiver - Receives vehicle data from OpenPrio broker',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Connect with default settings (secure WebSocket on port 443)
  python -m openprio

  # Connect without TLS on port 80
  python -m openprio --no-secure --port 80

  # Subscribe to specific operator topic
  python -m openprio --topic "GVB/+/+"
        """
    )

    parser.add_argument(
        '--broker',
        default='mqtt-relay.openprio.nl',
        help='MQTT broker address (default: mqtt-relay.openprio.nl)'
    )

    parser.add_argument(
        '--port',
        type=int,
        default=None,
        help='MQTT broker port (default: 443 for secure, 80 for non-secure)'
    )

    parser.add_argument(
        '--topic',
        default='/prod/pt/position/#',
        help='MQTT topic to subscribe to (default: /prod/pt/position/#)'
    )

    parser.add_argument(
        '--secure',
        action=argparse.BooleanOptionalAction,
        default=True,
        help='Use secure WebSocket connection (wss://) (default: True)'
    )

    parser.add_argument(
        '--username',
        default='',
        help='Username for authentication (optional)'
    )

    parser.add_argument(
        '--password',
        default='',
        help='Password for authentication (optional)'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose debug logging'
    )

    args = parser.parse_args()

    # Setup logging
    setup_logging(args.verbose)

    # Set default port based on secure flag if not provided
    port = args.port
    if port is None:
        port = 443 if args.secure else 80

    # Create client
    client = OpenPrioClient(
        broker=args.broker,
        port=port,
        topic=args.topic,
        use_tls=args.secure,
        username=args.username if args.username else None,
        password=args.password if args.password else None,
    )

    try:
        # Connect to broker
        client.connect()

        # Wait for interrupt signal
        print("Press Ctrl+C to exit")
        import signal
        signal.pause()

    except KeyboardInterrupt:
        print("\nShutdown requested...")
    finally:
        client.disconnect()

    return 0


if __name__ == "__main__":
    sys.exit(main())
