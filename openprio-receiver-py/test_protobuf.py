#!/usr/bin/env python3
"""Test script to verify OpenPrio protobuf parsing works correctly."""

import sys
sys.path.insert(0, '/home/sven/Documenten/projects/openprio/openprio-mqtt-receiver/openprio-receiver-py')

from openprio.proto import openprio_pt_position_data_pb2
from openprio.models import OpenPrioMessage, Position, VehicleDescriptor
from datetime import datetime


def test_protobuf_parsing():
    """Test creating and parsing a protobuf message."""
    print("Testing OpenPrio Protobuf parsing...")
    
    # Create a protobuf message
    proto_msg = openprio_pt_position_data_pb2.LocationMessage()
    proto_msg.timestamp = int(datetime.now().timestamp() * 1000)
    
    # Set vehicle descriptor
    proto_msg.vehicle_descriptor.data_owner_code = "TEST"
    proto_msg.vehicle_descriptor.vehicle_number = 1234
    proto_msg.vehicle_descriptor.block_code = 5678
    proto_msg.vehicle_descriptor.driving_direction = openprio_pt_position_data_pb2.DrivingDirection.A_SIDE
    proto_msg.vehicle_descriptor.number_of_vehicles_coupled = 1
    
    # Set position
    proto_msg.position.latitude = 52.3676
    proto_msg.position.longitude = 4.9041
    proto_msg.position.speed = 15.5
    proto_msg.position.bearing = 90.0
    proto_msg.position.odometer = 10000
    proto_msg.position.accuracy = 5.0
    proto_msg.position.hdop = 1.2
    proto_msg.position.number_of_received_satellites = 8
    
    # Set enums
    proto_msg.door_status = openprio_pt_position_data_pb2.DoorOpeningStatus.DOOR_OPENING_STATUS_CLOSED
    proto_msg.stop_button_status = openprio_pt_position_data_pb2.StopButtonStatus.STOP_BUTTON_STATUS_NOT_ACTIVATED
    proto_msg.passage_stop_status = openprio_pt_position_data_pb2.PassageStopStatus.PASSAGE_STOP_STATUS_FALSE
    
    # Serialize to bytes
    serialized = proto_msg.SerializeToString()
    print(f"Serialized message size: {len(serialized)} bytes")
    
    # Parse from bytes
    parsed_msg = openprio_pt_position_data_pb2.LocationMessage()
    parsed_msg.ParseFromString(serialized)
    
    print(f"Parsed timestamp: {parsed_msg.timestamp}")
    print(f"Vehicle: {parsed_msg.vehicle_descriptor.data_owner_code}/{parsed_msg.vehicle_descriptor.vehicle_number}")
    print(f"Position: {parsed_msg.position.latitude}, {parsed_msg.position.longitude}")
    print(f"Speed: {parsed_msg.position.speed} m/s")
    print(f"Bearing: {parsed_msg.position.bearing}°")
    print(f"Door status: {openprio_pt_position_data_pb2.DoorOpeningStatus.Name(parsed_msg.door_status)}")
    print(f"Stop button status: {openprio_pt_position_data_pb2.StopButtonStatus.Name(parsed_msg.stop_button_status)}")
    
    # Test conversion to OpenPrioMessage model
    print("\n--- Testing OpenPrioMessage model conversion ---")
    openprio_msg = OpenPrioMessage.from_protobuf(parsed_msg)
    print(openprio_msg)
    print(f"\nTo dict: {openprio_msg.to_dict()}")
    
    print("\nAll tests passed!")
    return True


if __name__ == "__main__":
    try:
        test_protobuf_parsing()
    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
