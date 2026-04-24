// Package mqtt provides the MQTT client functionality for OpenPrio
package mqtt

import (
	"crypto/tls"
	"encoding/json"
	"fmt"
	"log"
	"os"
	"os/signal"
	"syscall"
	"time"

	mqtt "github.com/eclipse/paho.mqtt.golang"
	"github.com/openprio/openprio-receiver-go/models"
	pb "github.com/openprio/openprio-receiver-go/proto"
	"google.golang.org/protobuf/proto"
)

// Client wraps the MQTT client with OpenPrio-specific functionality
type Client struct {
	client   mqtt.Client
	broker   string
	port     int
	topic    string
	useTLS   bool
	username string
	password string
}

// Config holds the configuration for the MQTT client
type Config struct {
	Broker   string
	Port     int
	Topic    string
	UseTLS   bool
	Username string
	Password string
	ClientID string
}

// NewClient creates a new MQTT client with the given configuration
func NewClient(cfg Config) (*Client, error) {
	if cfg.Broker == "" {
		return nil, fmt.Errorf("broker address is required")
	}

	if cfg.Port == 0 {
		if cfg.UseTLS {
			cfg.Port = 443 // WebSocket secure default
		} else {
			cfg.Port = 80  // WebSocket default
		}
	}

	if cfg.Topic == "" {
		cfg.Topic = "#" // Subscribe to all topics by default
	}

	if cfg.ClientID == "" {
		cfg.ClientID = fmt.Sprintf("openprio-go-%d", time.Now().Unix())
	}

	return &Client{
		broker:   cfg.Broker,
		port:     cfg.Port,
		topic:    cfg.Topic,
		useTLS:   cfg.UseTLS,
		username: cfg.Username,
		password: cfg.Password,
	}, nil
}

// Connect establishes the connection to the MQTT broker
func (c *Client) Connect() error {
	// Build the broker URL with /mqtt path
	protocol := "ws"
	if c.useTLS {
		protocol = "wss"
	}
	brokerURL := fmt.Sprintf("%s://%s:%d/mqtt", protocol, c.broker, c.port)

	opts := mqtt.NewClientOptions()
	opts.AddBroker(brokerURL)
	opts.SetClientID(fmt.Sprintf("openprio-go-%d", time.Now().Unix()))
	opts.SetAutoReconnect(true)
	opts.SetConnectRetry(true)
	opts.SetConnectRetryInterval(5 * time.Second)
	opts.SetMaxReconnectInterval(30 * time.Second)
	opts.SetCleanSession(false) // Keep session for QoS 1/2 messages
	opts.SetKeepAlive(60 * time.Second)
	opts.SetPingTimeout(10 * time.Second)
	opts.SetOrderMatters(false) // Allow parallel message processing

	// Set TLS configuration if using secure connection
	if c.useTLS {
		tlsConfig := &tls.Config{
			MinVersion: tls.VersionTLS12,
		}
		opts.SetTLSConfig(tlsConfig)
	}

	// Set credentials if provided
	if c.username != "" {
		opts.SetUsername(c.username)
	}
	if c.password != "" {
		opts.SetPassword(c.password)
	}

	// Message handler
	messageHandler := func(client mqtt.Client, msg mqtt.Message) {
		c.handleMessage(msg)
	}
	opts.SetDefaultPublishHandler(messageHandler)

	// Connection handlers
	opts.SetOnConnectHandler(func(client mqtt.Client) {
		log.Printf("Connected to %s", brokerURL)
		// Subscribe to topic
		if token := client.Subscribe(c.topic, 1, messageHandler); token.Wait() && token.Error() != nil {
			log.Printf("Failed to subscribe to topic %s: %v", c.topic, token.Error())
		} else {
			log.Printf("Subscribed to topic: %s", c.topic)
		}
	})

	opts.SetConnectionLostHandler(func(client mqtt.Client, err error) {
		log.Printf("Connection lost: %v", err)
	})

	opts.SetReconnectingHandler(func(client mqtt.Client, opts *mqtt.ClientOptions) {
		log.Println("Reconnecting to broker...")
	})

	c.client = mqtt.NewClient(opts)

	if token := c.client.Connect(); token.Wait() && token.Error() != nil {
		return fmt.Errorf("failed to connect: %w", token.Error())
	}

	return nil
}

// handleMessage processes incoming MQTT messages
// It attempts to parse as protobuf first, then falls back to JSON
func (c *Client) handleMessage(msg mqtt.Message) {
	payload := msg.Payload()

	// First, try to parse as protobuf (LocationMessage)
	var protoMsg pb.LocationMessage
	if err := proto.Unmarshal(payload, &protoMsg); err == nil {
		// Successfully parsed as protobuf
		fmt.Println(formatProtoMessage(&protoMsg))
		return
	}

	// Fall back to JSON parsing (legacy format)
	var jsonMsg models.OpenPrioMessage
	if err := json.Unmarshal(payload, &jsonMsg); err == nil {
		fmt.Println(jsonMsg.String())
		return
	}

	// Neither format worked
	log.Printf("Failed to parse message as protobuf or JSON")
	if len(payload) < 200 {
		log.Printf("Raw message (hex): %x", payload)
	} else {
		log.Printf("Raw message length: %d bytes", len(payload))
	}
}

// formatProtoMessage formats a protobuf LocationMessage for display
func formatProtoMessage(msg *pb.LocationMessage) string {
	timestamp := time.Unix(0, msg.Timestamp*int64(time.Millisecond)).UTC()
	
	vd := msg.GetVehicleDescriptor()
	pos := msg.GetPosition()
	
	vehicleInfo := "N/A"
	if vd != nil {
		vehicleInfo = fmt.Sprintf("Owner: %s, Vehicle: %d", vd.DataOwnerCode, vd.VehicleNumber)
	}
	
	positionInfo := "N/A"
	if pos != nil {
		positionInfo = fmt.Sprintf("%.4f, %.4f | Speed: %.1f m/s | Bearing: %.0f°",
			pos.Latitude, pos.Longitude, pos.Speed, pos.Bearing)
	}
	
	doorStatus := msg.GetDoorStatus().String()

	return fmt.Sprintf("%s | %s | Pos: %s | Door: %s",
		timestamp.Format("2006-01-02 15:04:05"),
		vehicleInfo,
		positionInfo,
		doorStatus,
	)
}

// Disconnect cleanly disconnects from the MQTT broker
func (c *Client) Disconnect() {
	if c.client != nil && c.client.IsConnected() {
		c.client.Disconnect(250) // 250ms timeout
		log.Println("Disconnected from broker")
	}
}

// WaitForSignal blocks until an interrupt signal is received
func WaitForSignal() {
	sigChan := make(chan os.Signal, 1)
	signal.Notify(sigChan, syscall.SIGINT, syscall.SIGTERM)
	<-sigChan
	log.Println("Shutdown signal received")
}
