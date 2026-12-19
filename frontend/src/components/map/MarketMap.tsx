import { useEffect } from 'react'
import { Circle, CircleMarker, MapContainer, Popup, TileLayer, useMap } from 'react-leaflet'
import type { LatLngExpression } from 'leaflet'
import type { Competitor } from '../../types'

type Props = { competitors: Competitor[]; center?: [number, number] }
function Recenter({ center }: { center: [number, number] }) { const map = useMap(); useEffect(() => { map.setView(center, Math.max(map.getZoom(), 12)) }, [center, map]); return null }

export default function MarketMap({ competitors, center = [13.2443, 77.7114] }: Props) {
  const mapCenter: LatLngExpression = center
  return <div className="map-card live-map"><MapContainer center={mapCenter} zoom={12} scrollWheelZoom={false} style={{ height: '100%', minHeight: 310, width: '100%' }}><TileLayer attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" /><Recenter center={center} /><Circle center={mapCenter} radius={3000} pathOptions={{ color: '#14532D', fillColor: '#DCFCE7', fillOpacity: 0.22 }} /><CircleMarker center={mapCenter} radius={8} pathOptions={{ color: '#14532D', fillColor: '#F59E0B', fillOpacity: 1 }}><Popup>Your selected work area</Popup></CircleMarker>{competitors.map((competitor) => <CircleMarker key={competitor.id} center={[competitor.lat, competitor.lng]} radius={7} pathOptions={{ color: '#92400E', fillColor: '#F59E0B', fillOpacity: 0.95 }}><Popup><strong>{competitor.name}</strong><br />{competitor.distance} km away · {competitor.type}</Popup></CircleMarker>)}</MapContainer><div className="map-label live-map-label">Live OpenStreetMap · 3 km radius</div></div>
}
