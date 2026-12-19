
import { useMemo, useEffect } from "react";

import {
  MapContainer,
  TileLayer,
  Marker,
  Popup,
  Polyline,
  useMap
} from "react-leaflet";

import L from "leaflet";

import "leaflet/dist/leaflet.css";

import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

// Default marker
const defaultIcon = new L.Icon({
  iconUrl: markerIcon,
  iconRetinaUrl: markerIcon2x,
  shadowUrl: markerShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41]
});

// Selected marker
const selectedIcon = new L.Icon({
  iconUrl: markerIcon2x,
  iconRetinaUrl: markerIcon2x,
  shadowUrl: markerShadow,
  iconSize: [32, 48],
  iconAnchor: [16, 48],
  popupAnchor: [1, -40],
  shadowSize: [48, 48]
});

// Fit map to all drone positions
function FitMapBounds({ positions }) {
  const map = useMap();

  useEffect(() => {
    if (positions.length > 0) {
      const bounds = L.latLngBounds(
        positions.map((position) => [
          Number(position.latitude),
          Number(position.longitude)
        ])
      );

      map.fitBounds(bounds, {
        padding: [40, 40],
        maxZoom: 16
      });
    }
  }, [positions, map]);

  return null;
}

// Zoom to selected frame
function SelectedFrameController({
  positions,
  selectedFrameId,
  markerRefs
}) {
  const map = useMap();

  useEffect(() => {
    if (selectedFrameId == null) return;

    const selected = positions.find(
      (item) => Number(item.frame_id) === Number(selectedFrameId)
    );

    if (!selected) return;

    const position = [
      Number(selected.latitude),
      Number(selected.longitude)
    ];

    map.flyTo(position, 18, {
      animate: true,
      duration: 1.2
    });

    const marker = markerRefs.current[selectedFrameId];

    if (marker) {
      const timeoutId = setTimeout(() => {
        marker.openPopup();
      }, 1300);

      return () => clearTimeout(timeoutId);
    }
  }, [selectedFrameId, positions, map, markerRefs]);

  return null;
}

function DroneMap({
  telemetry = [],
  selectedFrameId = null,
  onSelectFrame
}) {
  const markerRefs = useMemo(() => ({ current: {} }), []);

  const positions = useMemo(() => {
    return telemetry
      .filter(
        (item) =>
          Number.isFinite(Number(item.latitude)) &&
          Number.isFinite(Number(item.longitude))
      )
      .sort(
        (a, b) => Number(a.frame_id) - Number(b.frame_id)
      );
  }, [telemetry]);

  const center = positions.length
    ? [
        Number(positions[0].latitude),
        Number(positions[0].longitude)
      ]
    : [26.1445, 91.7362];

  return (
    <div className="drone-map-container">

      <div className="drone-map-heading">
        <div>
          <h3>Drone Location Tracking</h3>
          <p>Click a marker to inspect its video frame</p>
        </div>

        <span className="map-position-count">
          {positions.length} Positions
        </span>
      </div>

      {positions.length === 0 ? (
        <div className="map-empty-state">
          No telemetry positions available. Run the Security Agent first.
        </div>
      ) : (
        <MapContainer
          center={center}
          zoom={15}
          scrollWheelZoom={true}
          className="drone-leaflet-map"
        >

          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          <FitMapBounds positions={positions} />

          <SelectedFrameController
            positions={positions}
            selectedFrameId={selectedFrameId}
            markerRefs={markerRefs}
          />

          <Polyline
            positions={positions.map((item) => [
              Number(item.latitude),
              Number(item.longitude)
            ])}
            pathOptions={{
              color: "#38bdf8",
              weight: 4,
              opacity: 0.8
            }}
          />

          {positions.map((item) => {
            const isSelected =
              Number(item.frame_id) === Number(selectedFrameId);

            return (
              <Marker
                key={item.frame_id}
                position={[
                  Number(item.latitude),
                  Number(item.longitude)
                ]}
                icon={isSelected ? selectedIcon : defaultIcon}
                ref={(ref) => {
                  if (ref) {
                    markerRefs.current[item.frame_id] = ref;
                  }
                }}
                eventHandlers={{
                  click: () => {
                    onSelectFrame?.(item.frame_id);
                  }
                }}
              >

                <Popup>
                  <div>
                    <strong>Frame #{item.frame_id}</strong>
                    <p>Drone: {item.drone_id}</p>
                    <p>Timestamp: {item.timestamp}</p>
                    <p>Latitude: {item.latitude}</p>
                    <p>Longitude: {item.longitude}</p>
                    <p>Altitude: {item.altitude} m</p>
                    <p>Speed: {item.speed} m/s</p>

                    {isSelected && (
                      <strong>Selected Frame</strong>
                    )}
                  </div>
                </Popup>

              </Marker>
            );
          })}

        </MapContainer>
      )}

    </div>
  );
}

export default DroneMap;
