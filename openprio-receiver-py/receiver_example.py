#!/usr/bin/env python3
"""
Example script for receiving OpenPrio data via MQTT.

This script connects to the OpenPrio MQTT broker and receives vehicle position
data in protobuf format, then prints it to the console.

Usage:
    python receiver_example.py
    
    # With verbose logging
    python receiver_example.py -v
    
    # Connect without TLS (for testing)
    python receiver_example.py --no-secure
"""

import argparse
import logging
import sys

from openprio import OpenPrioClient, OpenPrioMessage


def on_message(message: OpenPrioMessage) -> None:
    """Callback function called when a message is received."""
    print(f"\n[Received] {message}")


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Receive OpenPrio vehicle data via MQTT'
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
        help='Use secure WebSocket connection (default: True)'
    )
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose debug logging'
    )

    args = parser.parse_args()

    # Setup logging
    level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Set default port based on secure flag if not provided
    port = args.port
    if port is None:
        port = 443 if args.secure else 80

    print(f"Connecting to {args.broker}:{port}...")
    print(f"Topic: {args.topic}")
    print(f"TLS: {args.secure}")
    print("Press Ctrl+C to stop\n")

    # Create client with message callback
    client = OpenPrioClient(
        broker=args.broker,
        port=port,
        topic=args.topic,
        use_tls=args.secure,
        on_message=on_message
    )

    try:
        # Connect to broker
        client.connect()

        # Wait for interrupt signal
        client.wait_for_signal()

    except KeyboardInterrupt:
        print("\n\nShutdown requested...")
    finally:
        client.disconnect()

    return 0


if __name__ == "__main__":
    sys.exit(main())
