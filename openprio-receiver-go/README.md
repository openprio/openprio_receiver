# OpenPrio Receiver - Go Implementation

A simple example receiver for OpenPrio data written in Go. This application connects to the OpenPrio MQTT broker via WebSocket and receives real-time vehicle data.

## Features

- Connects to OpenPrio MQTT broker via WebSocket (ws:// or wss://)
- TLS/SSL support for secure connections
- Automatic reconnection with exponential backoff
- Configurable topic subscription
- Clean console output with vehicle position, speed, and heading
- Graceful shutdown handling

## Installation

### Prerequisites

- Go 1.21 or later

### Install from source

```bash
# Clone the repository
git clone https://github.com/openprio/openprio-receiver-go.git
cd openprio-receiver-go

# Build
go build -o openprio-receiver-go

# Or install directly
go install
```

## Usage

### Basic Usage

Connect with default settings (secure WebSocket on port 443):

```bash
./openprio-receiver-go
```

### Command-line Options

```
Usage: ./openprio-receiver-go [options]

Options:
  -broker string
        MQTT broker address (default "mqtt-relay.openprio.nl")
  -password string
        Password for authentication (optional)
  -port int
        MQTT broker port (80 for ws, 443 for wss) (default 443)
  -secure
        Use secure WebSocket connection (wss://) (default true)
  -topic string
        MQTT topic to subscribe to (default "#")
  -username string
        Username for authentication (optional)
```

### Examples

#### Connect without TLS (for testing)

```bash
./openprio-receiver-go -secure=false -port=80
```

#### Subscribe to specific operator topic

```bash
./openprio-receiver-go -topic="GVB/+/+"
```

#### Connect with authentication (when available)

```bash
./openprio-receiver-go -username=myuser -password=mypass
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

The OpenPrio message format consists of the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `timestamp` | ISO 8601 string | Message timestamp |
| `vehicleNumber` | string | Vehicle identifier (grootwagennummer) |
| `position.latitude` | float | GPS latitude |
| `position.longitude` | float | GPS longitude |
| `heading` | float | Compass heading in degrees (0-360) |
| `speed` | float | Vehicle speed in km/h |
| `operatorId` | string | Transport operator identifier |

## Architecture

The OpenPrio system consists of:
- **C3 (OpenPrio Broker)**: Receives vehicle data via the OpenPrio interface
- **C2 (Processing)**: Generates CAM and SRM messages for traffic priority
- **Vehicles**: Send position, heading, vehicle number, and speed every second

This receiver connects to the C3 broker and receives the raw vehicle data.

## Development

### Building

```bash
go build -o openprio-receiver-go
```

### Running tests

```bash
go test ./...
```

### Dependencies

- `github.com/eclipse/paho.mqtt.golang` - MQTT client library
- `github.com/gorilla/websocket` - WebSocket support (transitive)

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
- [Eclipse Paho MQTT Go Client](https://github.com/eclipse/paho.mqtt.golang)
- [MQTT Specification](https://mqtt.org/)