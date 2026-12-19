import { useEffect, useState } from 'react'
import { Circle, CircleMarker, MapContainer, Popup, TileLayer, useMap } from 'react-leaflet'
import type { LatLngExpression } from 'leaflet'
import type { Competitor } from '../../types'

type Props = {
  competitors: Competitor[]
  center?: [number, number]
  radiusKm?: number
  onRadiusChange?: (radius: number) => void
  loading?: boolean
  locating?: boolean
  onUseCurrentLocation?: () => void
}

function Recenter({ center }: { center: [number, number] }) {
  const map = useMap()
  useEffect(() => { map.setView(center, 16, { animate: true }) }, [center, map])
  return null
}

function MapActions({ center, locating, onUseCurrentLocation }: { center: [number, number]; locating?: boolean; onUseCurrentLocation?: () => void }) {
  const map = useMap()
  return <div className="map-actions" style={{ position: 'absolute', zIndex: 500, top: 12, right: 12, display: 'grid', gap: 6 }}>
    <button type="button" className="btn btn-secondary" style={{ padding: '7px 10px', fontSize: '.78rem' }} onClick={() => map.setView(center, 16, { animate: true })}>Recenter</button>
    {onUseCurrentLocation && <button type="button" className="btn btn-accent" style={{ padding: '7px 10px', fontSize: '.78rem' }} onClick={onUseCurrentLocation} disabled={locating}>{locating ? 'Detecting…' : 'Use My Current Location'}</button>}
  </div>
}

export default function MarketMap({ competitors, center = [13.2443, 77.7114], radiusKm = 3, onRadiusChange, loading, locating, onUseCurrentLocation }: Props) {
  const mapCenter: LatLngExpression = center
  const [selected, setSelected] = useState<number | null>(null)
  return <div className="map-card live-map">
    <MapContainer center={mapCenter} zoom={16} scrollWheelZoom dragging style={{ height: '100%', minHeight: 310, width: '100%' }}>
      <TileLayer attribution='Tiles &copy; <a href="https://www.esri.com/">Esri</a> — Source: Esri, OpenStreetMap contributors' url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}" />
      <Recenter center={center} />
      <MapActions center={center} locating={locating} onUseCurrentLocation={onUseCurrentLocation} />
      <Circle center={mapCenter} radius={radiusKm * 1000} pathOptions={{ color: '#14532D', fillColor: '#DCFCE7', fillOpacity: 0.22 }} />
      <CircleMarker center={mapCenter} radius={10} pathOptions={{ color: '#14532D', fillColor: '#F59E0B', fillOpacity: 1, weight: 3 }}><Popup><strong>Selected business location</strong><br />Competitors are searched around this coordinate.</Popup></CircleMarker>
      {competitors.map((competitor, index) => <CircleMarker key={competitor.id} center={[competitor.lat, competitor.lng]} radius={selected === index ? 10 : 7} pathOptions={{ color: '#92400E', fillColor: '#F59E0B', fillOpacity: 0.95 }} eventHandlers={{ click: () => setSelected(index) }}><Popup><strong>{competitor.name}</strong><br />Category: {competitor.type}<br />Distance: {competitor.distance} km<br />Coordinates: {competitor.lat.toFixed(6)}, {competitor.lng.toFixed(6)}<br />Address: {competitor.address || 'Not available'}<br /><small>Source: {competitor.source || 'Verified location data'}</small></Popup></CircleMarker>)}
    </MapContainer>
    <div className="map-label live-map-label">Neighbourhood map · {radiusKm} km radius</div>
    <div className="map-controls" aria-label="Map radius filter"><span>Radius</span>{[1, 3, 5].map((radius) => <button type="button" key={radius} className={radiusKm === radius ? 'active' : ''} onClick={() => onRadiusChange?.(radius)}>{radius} km</button>)}</div>
    {loading && <div className="map-loading">Fetching verified nearby businesses…</div>}
  </div>
}
