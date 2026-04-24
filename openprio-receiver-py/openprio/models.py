"""OpenPrio data models."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import json

from .proto import openprio_pt_position_data_pb2


@dataclass
class Position:
    """GPS position coordinates."""
    
    latitude: float
    longitude: float
    speed: float = 0.0  # m/s
    bearing: float = 0.0  # degrees
    odometer: int = 0  # meters
    accuracy: float = 0.0  # meters
    hdop: float = 0.0  # horizontal dilution of precision
    number_of_received_satellites: int = -1
    
    def __str__(self) -> str:
        return f"{self.latitude:.4f}, {self.longitude:.4f}"


@dataclass
class VehicleDescriptor:
    """Vehicle identification information."""
    
    data_owner_code: str
    block_code: int = 0
    vehicle_number: int = 0
    driving_direction: str = "UNDEFINED"
    number_of_vehicles_coupled: int = 0
    
    def __str__(self) -> str:
        return f"{self.data_owner_code}/{self.vehicle_number or self.block_code}"


@dataclass
class OpenPrioMessage:
    """
    OpenPrio vehicle data message.
    
    This represents the data sent by vehicles every second to the OpenPrio broker.
    """
    
    timestamp: datetime
    vehicle: VehicleDescriptor
    position: Position
    door_status: str = "NO_DATA"
    stop_button_status: str = "NO_DATA"
    passage_stop_status: str = "UNKNOWN"
    
    @classmethod
    def from_protobuf(cls, location_msg: openprio_pt_position_data_pb2.LocationMessage) -> "OpenPrioMessage":
        """Parse an OpenPrio message from protobuf LocationMessage."""
        # Parse timestamp
        timestamp = datetime.fromtimestamp(location_msg.timestamp / 1000.0)
        
        # Parse vehicle descriptor
        vd = location_msg.vehicle_descriptor
        vehicle = VehicleDescriptor(
            data_owner_code=vd.data_owner_code,
            block_code=vd.block_code,
            vehicle_number=vd.vehicle_number,
            driving_direction=openprio_pt_position_data_pb2.DrivingDirection.Name(vd.driving_direction) if vd.driving_direction else "UNDEFINED",
            number_of_vehicles_coupled=vd.number_of_vehicles_coupled
        )
        
        # Parse position
        pos = location_msg.position
        position = Position(
            latitude=pos.latitude,
            longitude=pos.longitude,
            speed=pos.speed,
            bearing=pos.bearing,
            odometer=pos.odometer,
            accuracy=pos.accuracy,
            hdop=pos.hdop,
            number_of_received_satellites=pos.number_of_received_satellites
        )
        
        # Parse enums
        door_status = openprio_pt_position_data_pb2.DoorOpeningStatus.Name(location_msg.door_status) if location_msg.door_status else "NO_DATA"
        stop_button_status = openprio_pt_position_data_pb2.StopButtonStatus.Name(location_msg.stop_button_status) if location_msg.stop_button_status else "NO_DATA"
        passage_stop_status = openprio_pt_position_data_pb2.PassageStopStatus.Name(location_msg.passage_stop_status) if location_msg.passage_stop_status else "UNKNOWN"
        
        return cls(
            timestamp=timestamp,
            vehicle=vehicle,
            position=position,
            door_status=door_status,
            stop_button_status=stop_button_status,
            passage_stop_status=passage_stop_status
        )
    
    @classmethod
    def from_json(cls, data: str) -> "OpenPrioMessage":
        """Parse an OpenPrio message from JSON string (deprecated, use protobuf)."""
        parsed = json.loads(data)
        return cls.from_dict(parsed)
    
    @classmethod
    def from_dict(cls, data: dict) -> "OpenPrioMessage":
        """Parse an OpenPrio message from dictionary (deprecated, use protobuf)."""
        # Parse timestamp
        timestamp_str = data.get("timestamp", "")
        if timestamp_str:
            try:
                timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            except ValueError:
                # Try alternative formats
                try:
                    timestamp = datetime.strptime(timestamp_str, "%Y-%m-%dT%H:%M:%S.%fZ")
                except ValueError:
                    timestamp = datetime.utcnow()
        else:
            timestamp = datetime.utcnow()
        
        # Parse position
        pos_data = data.get("position", {})
        position = Position(
            latitude=float(pos_data.get("latitude", 0)),
            longitude=float(pos_data.get("longitude", 0))
        )
        
        # Create vehicle descriptor from legacy format
        vehicle = VehicleDescriptor(
            data_owner_code=data.get("operatorId", ""),
            vehicle_number=int(data.get("vehicleNumber", 0)) if data.get("vehicleNumber") else 0
        )
        
        return cls(
            timestamp=timestamp,
            vehicle=vehicle,
            position=position,
            door_status="NO_DATA",
            stop_button_status="NO_DATA",
            passage_stop_status="UNKNOWN"
        )
    
    def to_dict(self) -> dict:
        """Convert the message to a dictionary."""
        return {
            "timestamp": self.timestamp.isoformat(),
            "vehicle": {
                "dataOwnerCode": self.vehicle.data_owner_code,
                "vehicleNumber": self.vehicle.vehicle_number,
                "blockCode": self.vehicle.block_code,
                "drivingDirection": self.vehicle.driving_direction,
                "numberOfVehiclesCoupled": self.vehicle.number_of_vehicles_coupled
            },
            "position": {
                "latitude": self.position.latitude,
                "longitude": self.position.longitude,
                "speed": self.position.speed,
                "bearing": self.position.bearing,
                "odometer": self.position.odometer,
                "accuracy": self.position.accuracy,
                "hdop": self.position.hdop,
                "numberOfReceivedSatellites": self.position.number_of_received_satellites
            },
            "doorStatus": self.door_status,
            "stopButtonStatus": self.stop_button_status,
            "passageStopStatus": self.passage_stop_status
        }
    
    def __str__(self) -> str:
        """Return a human-readable representation of the message."""
        return (
            f"{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')} | "
            f"Vehicle: {self.vehicle} | "
            f"Pos: {self.position} | "
            f"Speed: {self.position.speed:.1f} m/s | "
            f"Bearing: {self.position.bearing:.0f}° | "
            f"Door: {self.door_status} | "
            f"StopBtn: {self.stop_button_status}"
        )
