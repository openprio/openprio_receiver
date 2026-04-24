# OpenPrio MQTT Receiver Examples

This repository contains example implementations of an OpenPrio MQTT receiver in both **Go** and **Python**. These simple example applications connect to the OpenPrio MQTT broker and receive real-time vehicle data from public transport buses.

## What is OpenPrio?

OpenPrio is a Dutch open standard for traffic signal priority for public transport. It enables real-time data exchange between vehicles and traffic management systems via MQTT.

Key data fields:
- **Position** (latitude, longitude)
- **Heading** (compass direction in degrees)
- **Vehicle number** (unique identifier)
- **Speed** (km/h)
- **Operator ID** (transport company)

## Repository Structure

```
openprio-mqtt-receiver/
├── openprio-receiver-go/          # Go implementation
│   ├── main.go
│   ├── mqtt/
│   │   └── client.go
│   ├── models/
│   │   └── openprio.go
│   ├── go.mod
│   ├── go.sum
│   └── README.md
├── openprio-receiver-py/          # Python implementation
│   ├── main.py
│   ├── openprio/
│   │   ├── __init__.py
│   │   ├── client.py
│   │   └── models.py
│   ├── requirements.txt
│   └── README.md
└── README.md                      # This file
```

## Quick Start

### Go Implementation

```bash
cd openprio-receiver-go

# Build
go build -o openprio-receiver-go

# Run with defaults (secure WebSocket on port 443)
./openprio-receiver-go

# Connect without TLS
./openprio-receiver-go -secure=false -port=80
```

### Python Implementation

```bash
cd openprio-receiver-py

# Install dependencies
pip install -r requirements.txt

# Run with defaults (secure WebSocket on port 443)
python main.py

# Connect without TLS
python main.py --no-secure --port=80
```

## Connection Details

- **Broker**: `mqtt-relay.openprio.nl`
- **Protocol**: WebSocket (ws:// or wss://)
- **Port**: 80 (ws) or 443 (wss)
- **Default Topic**: `#` (receive all messages)

## Sample Output

```
[2024-01-15 14:30:25] Connected to mqtt-relay.openprio.nl:443 (WebSocket: secure)
[2024-01-15 14:30:25] Subscribed to topic: #
[2024-01-15 14:30:26] Vehicle: 12345 | Pos: 52.1235, 4.5679 | Speed: 45.0 km/h | Heading: 180° | Operator: GVB
[2024-01-15 14:30:27] Vehicle: 12346 | Pos: 52.1240, 4.5685 | Speed: 32.0 km/h | Heading: 90° | Operator: RET
```

## Features

Both implementations provide:

- ✅ WebSocket transport support (MQTT over WebSocket)
- ✅ TLS/SSL encryption (port 443)
- ✅ Automatic reconnection with exponential backoff
- ✅ Graceful shutdown handling (Ctrl+C)
- ✅ Configurable topic subscription
- ✅ Optional username/password authentication (ready for future use)
- ✅ Clean, formatted console output
- ✅ Type-safe data models

## Documentation

For more detailed information about each implementation, see:

- [Go Implementation README](openprio-receiver-go/README.md)
- [Python Implementation README](openprio-receiver-py/README.md)

## License

MIT License - See individual project directories for license details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Resources

- [OpenPrio Documentation](https://www.noord-holland.nl/)
- [MQTT Specification](https://mqtt.org/)
- [Eclipse Paho MQTT Clients](https://www.eclipse.org/paho/)