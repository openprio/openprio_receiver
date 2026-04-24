"""MQTT client for OpenPrio."""

import logging
import ssl
import sys
import time
from datetime import datetime
from typing import Callable, Optional

import paho.mqtt.client as mqtt

from .models import OpenPrioMessage
from .proto import openprio_pt_position_data_pb2

logger = logging.getLogger(__name__)


class OpenPrioClient:
    """
    MQTT client for receiving OpenPrio vehicle data.
    
    This client connects to the OpenPrio MQTT broker via WebSocket
    and receives real-time vehicle position, speed, and heading data
    in protobuf format.
    """
    
    def __init__(
        self,
        broker: str = "mqtt-relay.openprio.nl",
        port: int = 443,
        topic: str = "#",
        use_tls: bool = True,
        username: Optional[str] = None,
        password: Optional[str] = None,
        client_id: Optional[str] = None,
        on_message: Optional[Callable[[OpenPrioMessage], None]] = None,
    ):
        """
        Initialize the OpenPrio client.
        
        Args:
            broker: MQTT broker address
            port: MQTT broker port (80 for ws, 443 for wss)
            topic: MQTT topic to subscribe to
            use_tls: Whether to use TLS/SSL connection
            username: Optional username for authentication
            password: Optional password for authentication
            client_id: Optional client ID (auto-generated if not provided)
            on_message: Optional callback for received messages
        """
        self.broker = broker
        self.port = port
        self.topic = topic
        self.use_tls = use_tls
        self.username = username
        self.password = password
        self.on_message = on_message
        
        # Generate client ID if not provided
        if client_id is None:
            import uuid
            client_id = f"openprio-py-{uuid.uuid4().hex[:8]}"
        self.client_id = client_id
        
        # Create MQTT client
        self.client = mqtt.Client(
            client_id=self.client_id,
            transport="websockets",
        )
        
        # Set up TLS if enabled
        if self.use_tls:
            self._setup_tls()
        
        # Set credentials if provided
        if self.username:
            self.client.username_pw_set(self.username, self.password)
        
        # Set up callbacks
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
        self.client.on_subscribe = self._on_subscribe
        self.client.on_log = self._on_log

    def _setup_tls(self):
        """Set up TLS configuration."""
        tls_context = ssl.create_default_context()
        tls_context.minimum_version = ssl.TLSVersion.TLSv1_2
        tls_context.check_hostname = True
        tls_context.verify_mode = ssl.CERT_REQUIRED
        
        self.client.tls_set_context(tls_context)

    def _on_connect(self, client, userdata, flags, rc, properties=None):
        """Callback for when the client connects to the broker."""
        if rc == 0:
            logger.info(f"Connected to {self.broker}:{self.port}")
            # Subscribe to topic
            result, mid = client.subscribe(self.topic, qos=1)
            if result == mqtt.MQTT_ERR_SUCCESS:
                logger.info(f"Subscribed to topic: {self.topic}")
            else:
                logger.error(f"Failed to subscribe to topic: {result}")
        else:
            logger.error(f"Connection failed with code: {rc}")

    def _on_disconnect(self, client, userdata, rc, properties=None):
        """Callback for when the client disconnects from the broker."""
        if rc != 0:
            logger.warning(f"Unexpected disconnection (rc={rc}), will retry...")
        else:
            logger.info("Disconnected from broker")

    def _on_message(self, client, userdata, msg):
        """Callback for when a message is received from the broker."""
        try:
            # Parse the protobuf message
            location_msg = openprio_pt_position_data_pb2.LocationMessage()
            location_msg.ParseFromString(msg.payload)
            
            # Convert to OpenPrioMessage model
            message = OpenPrioMessage.from_protobuf(location_msg)
            
            # Print formatted message
            print(message)
            
            # Call optional callback if provided
            if self.on_message:
                self.on_message(message)
                
        except Exception as e:
            logger.error(f"Failed to process message: {e}")
            logger.debug(f"Raw message length: {len(msg.payload)} bytes")

    def _on_subscribe(self, client, userdata, mid, granted_qos, properties=None):
        """Callback for when the subscription is acknowledged."""
        logger.debug(f"Subscription acknowledged (mid={mid}, qos={granted_qos})")

    def _on_log(self, client, userdata, level, buf):
        """Callback for MQTT client logging."""
        logger.debug(f"MQTT [{level}]: {buf}")

    def connect(self) -> None:
        """Connect to the MQTT broker."""
        logger.info(f"Connecting to {self.broker}:{self.port}...")
        self.client.connect_async(self.broker, self.port)
        self.client.loop_start()

    def disconnect(self) -> None:
        """Disconnect from the MQTT broker."""
        logger.info("Disconnecting...")
        self.client.loop_stop()
        self.client.disconnect()

    def wait_for_signal(self) -> None:
        """Wait for interrupt signal."""
        import signal
        import threading
        
        # Create an event to wait on
        shutdown_event = threading.Event()
        
        def signal_handler(signum, frame):
            logger.info("Shutdown signal received")
            shutdown_event.set()
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Wait for shutdown signal
        shutdown_event.wait()
