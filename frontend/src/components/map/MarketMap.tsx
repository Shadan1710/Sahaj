import { useEffect, useState } from 'react'
import { Circle, CircleMarker, MapContainer, Popup, TileLayer, useMap } from 'react-leaflet'
import type { LatLngExpression } from 'leaflet'
import type { Competitor } from '../../types'

type Props = { competitors: Competitor[]; center?: [number, number]; radiusKm?: number; onRadiusChange?: (radius: number) => void; loading?: boolean }
function Recenter({ center }: { center: [number, number] }) { const map = useMap(); useEffect(() => { map.setView(center, Math.max(map.getZoom(), 12)) }, [center, map]); return null }

export default function MarketMap({ competitors, center = [13.2443, 77.7114], radiusKm = 3, onRadiusChange, loading }: Props) {
  const mapCenter: LatLngExpression = center
  const [selected, setSelected] = useState<number | null>(null)
  return <div className="map-card live-map">
    <MapContainer center={mapCenter} zoom={12} scrollWheelZoom={false} style={{ height: '100%', minHeight: 310, width: '100%' }}>
      <TileLayer attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>' url="https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png" subdomains="abcd" />
      <Recenter center={center} />
      <Circle center={mapCenter} radius={radiusKm * 1000} pathOptions={{ color: '#14532D', fillColor: '#DCFCE7', fillOpacity: 0.22 }} />
      <CircleMarker center={mapCenter} radius={10} pathOptions={{ color: '#14532D', fillColor: '#F59E0B', fillOpacity: 1, weight: 3 }}><Popup><strong>Proposed business location</strong><br />Your selected work area</Popup></CircleMarker>
      {competitors.map((competitor, index) => <CircleMarker key={competitor.id} center={[competitor.lat, competitor.lng]} radius={selected === index ? 10 : 7} pathOptions={{ color: '#92400E', fillColor: '#F59E0B', fillOpacity: 0.95 }} eventHandlers={{ click: () => setSelected(index) }}><Popup><strong>{competitor.name}</strong><br />Category: {competitor.type}<br />Distance: {competitor.distance} km<br />Address: {competitor.address || 'Not available'}<br /><small>Source: {competitor.source || 'Live location data'}</small></Popup></CircleMarker>)}
    </MapContainer>
    <div className="map-label live-map-label">Live map · {radiusKm} km radius</div>
    <div className="map-controls" aria-label="Map radius filter"><span>Radius</span>{[1, 3, 5].map((radius) => <button key={radius} className={radiusKm === radius ? 'active' : ''} onClick={() => onRadiusChange?.(radius)}>{radius} km</button>)}</div>
    {loading && <div className="map-loading">Fetching nearby businesses…</div>}
  </div>
}
