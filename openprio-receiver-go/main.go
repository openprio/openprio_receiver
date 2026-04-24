// main.go - Entry point for the OpenPrio MQTT receiver
package main

import (
	"fmt"
	"log"
	"os"
	"strings"

	"github.com/openprio/openprio-receiver-go/mqtt"
	"github.com/spf13/pflag"
	"github.com/spf13/viper"
)

func main() {
	// Initialize viper
	viper.SetEnvPrefix("OPENPRIO")
	viper.SetEnvKeyReplacer(strings.NewReplacer("-", "_"))
	viper.AutomaticEnv()

	// Define flags using pflag
	pflag.StringP("broker", "b", "mqtt-relay.openprio.nl", "MQTT broker address")
	pflag.IntP("port", "p", 443, "MQTT broker port (80 for ws, 443 for wss)")
	pflag.StringP("topic", "t", "/prod/pt/position/#", "MQTT topic to subscribe to")
	pflag.BoolP("secure", "s", true, "Use secure WebSocket connection (wss://)")
	pflag.StringP("username", "u", "", "Username for authentication (optional)")
	pflag.String("password", "", "Password for authentication (optional)")
	pflag.StringP("config", "c", "", "Config file path (optional)")

	// Custom usage function
	pflag.Usage = func() {
		fmt.Fprintf(os.Stderr, "Usage: %s [options]\n\n", os.Args[0])
		fmt.Fprintf(os.Stderr, "OpenPrio MQTT Receiver - Receives vehicle data from OpenPrio broker\n\n")
		fmt.Fprintf(os.Stderr, "Options:\n")
		fmt.Fprintf(os.Stderr, "  -b, --broker string    MQTT broker address (default: mqtt-relay.openprio.nl)\n")
		fmt.Fprintf(os.Stderr, "  -p, --port int         MQTT broker port (default: 443)\n")
		fmt.Fprintf(os.Stderr, "  -t, --topic string     MQTT topic to subscribe to (default: /prod/pt/position/#)\n")
		fmt.Fprintf(os.Stderr, "  -s, --secure           Use secure WebSocket connection (default: true)\n")
		fmt.Fprintf(os.Stderr, "  -u, --username string  Username for authentication\n")
		fmt.Fprintf(os.Stderr, "      --password string  Password for authentication\n")
		fmt.Fprintf(os.Stderr, "  -c, --config string    Config file path\n")
		fmt.Fprintf(os.Stderr, "  -h, --help             Show this help message\n")
		fmt.Fprintf(os.Stderr, "\nEnvironment Variables:\n")
		fmt.Fprintf(os.Stderr, "  OPENPRIO_BROKER        MQTT broker address\n")
		fmt.Fprintf(os.Stderr, "  OPENPRIO_PORT          MQTT broker port\n")
		fmt.Fprintf(os.Stderr, "  OPENPRIO_TOPIC         MQTT topic to subscribe to\n")
		fmt.Fprintf(os.Stderr, "  OPENPRIO_SECURE        Use secure WebSocket (true/false)\n")
		fmt.Fprintf(os.Stderr, "  OPENPRIO_USERNAME      Username for authentication\n")
		fmt.Fprintf(os.Stderr, "  OPENPRIO_PASSWORD      Password for authentication\n")
		fmt.Fprintf(os.Stderr, "\nExamples:\n")
		fmt.Fprintf(os.Stderr, "  # Connect with default settings (secure WebSocket on port 443)\n")
		fmt.Fprintf(os.Stderr, "  %s\n\n", os.Args[0])
		fmt.Fprintf(os.Stderr, "  # Connect without TLS on port 80\n")
		fmt.Fprintf(os.Stderr, "  %s --secure=false --port=80\n\n", os.Args[0])
		fmt.Fprintf(os.Stderr, "  # Subscribe to specific operator topic\n")
		fmt.Fprintf(os.Stderr, "  %s --topic=\"/prod/pt/position/NL/GVB/#\"\n\n", os.Args[0])
		fmt.Fprintf(os.Stderr, "  # Connect with authentication\n")
		fmt.Fprintf(os.Stderr, "  %s --username=myuser --password=mypass\n", os.Args[0])
		fmt.Fprintf(os.Stderr, "  # Use environment variables\n")
		fmt.Fprintf(os.Stderr, "  OPENPRIO_USERNAME=myuser OPENPRIO_PASSWORD=mypass %s\n", os.Args[0])
	}

	// Check for help flag before parsing
	for _, arg := range os.Args[1:] {
		if arg == "-h" || arg == "--help" {
			pflag.Usage()
			os.Exit(0)
		}
	}

	// Parse flags
	pflag.Parse()

	// Bind flags to viper
	viper.BindPFlag("broker", pflag.Lookup("broker"))
	viper.BindPFlag("port", pflag.Lookup("port"))
	viper.BindPFlag("topic", pflag.Lookup("topic"))
	viper.BindPFlag("secure", pflag.Lookup("secure"))
	viper.BindPFlag("username", pflag.Lookup("username"))
	viper.BindPFlag("password", pflag.Lookup("password"))

	// Load config file if specified
	configFile := viper.GetString("config")
	if configFile == "" {
		// Check if config flag was set
		if cf := pflag.Lookup("config"); cf != nil && cf.Changed {
			configFile = cf.Value.String()
		}
	}
	if configFile != "" {
		viper.SetConfigFile(configFile)
		if err := viper.ReadInConfig(); err != nil {
			log.Fatalf("Failed to read config file: %v", err)
		}
		log.Printf("Loaded configuration from: %s", viper.ConfigFileUsed())
	}

	// Log configuration
	log.Printf("Configuration: broker=%s, port=%d, topic=%s, secure=%v",
		viper.GetString("broker"),
		viper.GetInt("port"),
		viper.GetString("topic"),
		viper.GetBool("secure"))

	// Create configuration
	config := mqtt.Config{
		Broker:   viper.GetString("broker"),
		Port:     viper.GetInt("port"),
		Topic:    viper.GetString("topic"),
		UseTLS:   viper.GetBool("secure"),
		Username: viper.GetString("username"),
		Password: viper.GetString("password"),
	}

	// Create client
	client, err := mqtt.NewClient(config)
	if err != nil {
		log.Fatalf("Failed to create client: %v", err)
	}

	// Connect to broker
	if err := client.Connect(); err != nil {
		log.Fatalf("Failed to connect: %v", err)
	}

	// Wait for interrupt signal
	log.Println("Press Ctrl+C to exit")
	mqtt.WaitForSignal()

	// Disconnect cleanly
	client.Disconnect()
}
