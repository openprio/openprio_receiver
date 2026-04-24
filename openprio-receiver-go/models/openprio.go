// Package models contains the OpenPrio data structures
package models

import (
	"encoding/json"
	"fmt"
	"time"
)

// Position represents the GPS coordinates of a vehicle
type Position struct {
	Latitude  float64 `json:"latitude"`
	Longitude float64 `json:"longitude"`
}

// OpenPrioMessage represents the data structure for OpenPrio vehicle data
// This is sent by vehicles every second to the OpenPrio broker
type OpenPrioMessage struct {
	// Timestamp is the ISO 8601 timestamp of the message
	Timestamp time.Time `json:"timestamp"`

	// VehicleNumber is the unique identifier of the vehicle (grootwagennummer)
	VehicleNumber string `json:"vehicleNumber"`

	// Position contains the GPS coordinates
	Position Position `json:"position"`

	// Heading is the compass direction in degrees (0-360)
	Heading float64 `json:"heading"`

	// Speed is the vehicle speed in km/h
	Speed float64 `json:"speed"`

	// OperatorID identifies the transport operator
	OperatorID string `json:"operatorId"`
}

// UnmarshalJSON implements custom JSON unmarshaling for OpenPrioMessage
// to handle timestamp parsing and provide defaults
func (m *OpenPrioMessage) UnmarshalJSON(data []byte) error {
	type Alias OpenPrioMessage
	aux := &struct {
		Timestamp string `json:"timestamp"`
		*Alias
	}{
		Alias: (*Alias)(m),
	}

	if err := json.Unmarshal(data, &aux); err != nil {
		return err
	}

	// Parse the timestamp
	if aux.Timestamp != "" {
		t, err := time.Parse(time.RFC3339, aux.Timestamp)
		if err != nil {
			// Try alternative formats
			t, err = time.Parse("2006-01-02T15:04:05.000Z", aux.Timestamp)
			if err != nil {
				return err
			}
		}
		m.Timestamp = t
	}

	return nil
}

// String returns a human-readable representation of the message
func (m OpenPrioMessage) String() string {
	return m.Timestamp.Format("2006-01-02 15:04:05") +
		" | Vehicle: " + m.VehicleNumber +
		" | Pos: " + formatCoordinate(m.Position.Latitude) + ", " + formatCoordinate(m.Position.Longitude) +
		" | Speed: " + formatSpeed(m.Speed) +
		" | Heading: " + formatHeading(m.Heading) +
		" | Operator: " + m.OperatorID
}

func formatCoordinate(c float64) string {
	return fmt.Sprintf("%.4f", c)
}

func formatSpeed(s float64) string {
	return fmt.Sprintf("%.1f km/h", s)
}

func formatHeading(h float64) string {
	return fmt.Sprintf("%.0f°", h)
}