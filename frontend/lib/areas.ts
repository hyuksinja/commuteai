export interface Area {
  id: string;
  name: string;
  lat: number;
  lng: number;
}

export const AREAS: Area[] = [
  { id: "koramangala", name: "Koramangala", lat: 12.9352, lng: 77.6146 },
  { id: "whitefield", name: "Whitefield", lat: 12.9698, lng: 77.7500 },
  { id: "indiranagar", name: "Indiranagar", lat: 12.9719, lng: 77.6412 },
  { id: "marathahalli", name: "Marathahalli", lat: 12.9569, lng: 77.6974 },
  { id: "mg_road", name: "MG Road", lat: 12.9758, lng: 77.6045 },
  { id: "hsr_layout", name: "HSR Layout", lat: 12.9116, lng: 77.6389 },
  { id: "btm_layout", name: "BTM Layout", lat: 12.9166, lng: 77.6101 },
  { id: "jayanagar", name: "Jayanagar", lat: 12.9250, lng: 77.5938 },
  { id: "electronic_city", name: "Electronic City", lat: 12.8452, lng: 77.6602 },
  { id: "hebbal", name: "Hebbal", lat: 13.0358, lng: 77.5970 },
  { id: "yelahanka", name: "Yelahanka", lat: 13.1007, lng: 77.5963 },
  { id: "rajajinagar", name: "Rajajinagar", lat: 12.9915, lng: 77.5530 },
];

export const MODES: { id: string; label: string }[] = [
  { id: "car", label: "Car" },
  { id: "bike", label: "Bike" },
  { id: "metro", label: "Metro" },
  { id: "bus", label: "Bus" },
  { id: "walk", label: "Walking" },
  { id: "mixed", label: "Mixed" },
];
