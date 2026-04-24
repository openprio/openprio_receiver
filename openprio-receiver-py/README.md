# OpenPrio Receiver - Python Implementation

A simple example receiver for OpenPrio data written in Python. This application connects to the OpenPrio MQTT broker via WebSocket and receives real-time vehicle data in **protobuf format**.

## Features

- Connects to OpenPrio MQTT broker via WebSocket (ws:// or wss://)
- **Decodes protobuf messages** according to the OpenPrio specification
- TLS/SSL support for secure connections
- Automatic reconnection with exponential backoff
- Configurable topic subscription
- Clean console output with vehicle position, speed, and heading
- Graceful shutdown handling

## Installation

### Prerequisites

- Python 3.8 or later
- pip
- protobuf compiler (protoc) - for regenerating protobuf files

### Install from source

```bash
# Clone the repository
git clone https://github.com/openprio/openprio-receiver-py.git
cd openprio-receiver-py

# Install dependencies
pip install -r requirements.txt

# Or install in development mode
pip install -e .
```

### Protobuf Files

The OpenPrio protobuf specification files are located in `openprio/proto/`:
- `openprio_pt_position_data.proto` - Main position data message format
- `ssm.proto` - Signal Status Message format (for priority responses)

The Python protobuf modules are pre-generated from these `.proto` files. If you need to regenerate them:

```bash
cd openprio/proto
protoc --python_out=. openprio_pt_position_data.proto
protoc --python_out=. ssm.proto
```

## Usage

### Basic Usage

Connect with default settings (secure WebSocket on port 443):

```bash
python -m openprio
```

Or use the main script directly:

```bash
python main.py
```

### Command-line Options

```
usage: python -m openprio [-h] [--broker BROKER] [--port PORT] [--topic TOPIC] [--secure | --no-secure]
                          [--username USERNAME] [--password PASSWORD]

OpenPrio MQTT Receiver - Receives vehicle data from OpenPrio broker

optional arguments:
  -h, --help            show this help message and exit
  --broker BROKER       MQTT broker address (default: mqtt-relay.openprio.nl)
  --port PORT           MQTT broker port (default: 443 for secure, 80 for non-secure)
  --topic TOPIC         MQTT topic to subscribe to (default: #)
  --secure, --no-secure
                        Use secure WebSocket connection (wss://) (default: True)
  --username USERNAME   Username for authentication (optional)
  --password PASSWORD   Password for authentication (optional)
```

### Examples

#### Connect without TLS on port 80

```bash
python -m openprio --no-secure --port 80
```

#### Subscribe to specific operator topic

```bash
python -m openprio --topic "GVB/+/+"
```

#### Connect with authentication (when available)

```bash
python -m openprio --username myuser --password mypass
```

## Output Format

The receiver prints received messages to the console in the following format:

```
[2024-01-15 14:30:25] Connected to mqtt-relay.openprio.nl:443 (WebSocket: secure)
[2024-01-15 14:30:25] Subscribed to topic: #
[2024-01-15 14:30:26] Vehicle: 12345 | Pos: 52.1235, 4.5679 | Speed: 45.0 km/h | Heading: 180° | Operator: GVB
[2024-01-15 14:30:27] Vehicle: 12346 | Pos: 52.1240, 4.5685 | Speed: 32.0 km/h | Heading: 90° | Operator: RET
```

## OpenPrio Data Format

The OpenPrio protocol uses **Google Protocol Buffers (protobuf)** for efficient binary encoding. The message format consists of the following fields:

### LocationMessage (sent by vehicles every second)

| Field | Type | Description |
|-------|------|-------------|
| `timestamp` | int64 | Milliseconds since epoch |
| `vehicle_descriptor.data_owner_code` | string | Transport operator code (e.g., "GVB", "RET") |
| `vehicle_descriptor.vehicle_number` | int32 | Vehicle number (grootwagennummer) |
| `vehicle_descriptor.block_code` | int32 | Block code |
| `position.latitude` | float | GPS latitude (WGS 84) |
| `position.longitude` | float | GPS longitude (WGS 84) |
| `position.speed` | float | Speed in m/s |
| `position.bearing` | float | Compass bearing in degrees (0-360) |
| `position.odometer` | int64 | Distance traveled in meters |
| `position.accuracy` | float | GPS accuracy in meters |
| `door_status` | enum | Door status: NO_DATA, CLOSED, OPEN, RELEASED |
| `stop_button_status` | enum | Stop button status: NO_DATA, NOT_ACTIVATED, ACTIVATED |
| `passage_stop_status` | enum | Passage stop status: UNKNOWN, FALSE, TRUE |

For more details, see the [OpenPrio Specification](https://github.com/openprio/specification).

## Architecture

The OpenPrio system consists of:
- **C3 (OpenPrio Broker)**: Receives vehicle data via the OpenPrio interface
- **C2 (Processing)**: Generates CAM and SRM messages for traffic priority
- **Vehicles**: Send position, heading, vehicle number, and speed every second

This receiver connects to the C3 broker and receives the raw vehicle data.

## Development

### Running tests

```bash
python -m pytest tests/
```

### Code formatting

```bash
black openprio/ main.py
```

### Dependencies

- `paho-mqtt` - MQTT client library with WebSocket support
- `protobuf` - Google Protocol Buffers for Python

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues and questions:
- Open an issue on GitHub
- Contact the OpenPrio project

## Resources

- [OpenPrio Documentation](https://www.noord-holland.nl/)
- [Eclipse Paho MQTT Python Client](https://github.com/eclipse/paho.mqtt.python)
- [MQTT Specification](https://mqtt.org/)