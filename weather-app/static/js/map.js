/* static/js/map.js
 * - Lấy vị trí hiện tại của người dùng (Geolocation API của trình duyệt)
 * - Khởi tạo bản đồ tương tác Leaflet
 * - Gọi API /api/weather để lấy thời tiết tại vị trí hiện tại + lân cận
 * - Hiển thị marker + popup thời tiết trên bản đồ và danh sách ở sidebar
 *   (KHÔNG hiển thị dữ liệu mực nước ở đây, theo đúng yêu cầu)
 */

const defaultLat = parseFloat(document.getElementById("defaultLat").value);
const defaultLon = parseFloat(document.getElementById("defaultLon").value);

const mapStatusEl = document.getElementById("mapStatus");
const weatherListEl = document.getElementById("weatherList");

let map = L.map("map").setView([defaultLat, defaultLon], 12);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution: "&copy; OpenStreetMap contributors",
  maxZoom: 18,
}).addTo(map);

const weatherIcon = L.icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

const userIcon = L.icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [30, 49],
  iconAnchor: [15, 49],
});

function formatPoint(point, isCurrent) {
  const temp = point.temperature_c !== null && point.temperature_c !== undefined
    ? `${point.temperature_c.toFixed(1)}°C` : "—";
  const humidity = point.humidity_percent !== null && point.humidity_percent !== undefined
    ? `${point.humidity_percent}%` : "—";
  const wind = point.windspeed_kmh !== null && point.windspeed_kmh !== undefined
    ? `${point.windspeed_kmh.toFixed(1)} km/h` : "—";
  const precip = point.precipitation_mm !== null && point.precipitation_mm !== undefined
    ? `${point.precipitation_mm} mm` : "—";

  return `
    <div class="weather-popup">
      <strong>${isCurrent ? "📍 Vị trí hiện tại" : point.label}</strong><br>
      ${point.description || ""}<br>
      🌡️ ${temp} &nbsp; 💧 ${humidity}<br>
      💨 ${wind} &nbsp; 🌧️ ${precip}
    </div>
  `;
}

function renderSidebar(points) {
  weatherListEl.innerHTML = "";
  points.forEach((point, idx) => {
    const card = document.createElement("div");
    card.className = "weather-card";
    const temp = point.temperature_c !== null && point.temperature_c !== undefined
      ? `${point.temperature_c.toFixed(1)}°C` : "—";
    const humidity = point.humidity_percent !== null && point.humidity_percent !== undefined
      ? `${point.humidity_percent}%` : "—";
    card.innerHTML = `
      <div class="label">${idx === 0 ? "📍 Vị trí hiện tại" : point.label}</div>
      <div class="desc">${point.description || "Không có dữ liệu"}</div>
      <div class="metrics">
        <span>🌡️ ${temp}</span>
        <span>💧 ${humidity}</span>
      </div>
    `;
    weatherListEl.appendChild(card);
  });
}

function loadWeather(lat, lon) {
  mapStatusEl.textContent = "Đang tải dữ liệu thời tiết…";

  fetch(`/api/weather?lat=${lat}&lon=${lon}`)
    .then((res) => res.json())
    .then((data) => {
      if (data.error) {
        mapStatusEl.textContent = `Lỗi: ${data.error}`;
        return;
      }

      data.points.forEach((point, idx) => {
        const isCurrent = idx === 0;
        const marker = L.marker([point.lat, point.lon], {
          icon: isCurrent ? userIcon : weatherIcon,
        }).addTo(map);
        marker.bindPopup(formatPoint(point, isCurrent));
      });

      renderSidebar(data.points);
      mapStatusEl.textContent = `Cập nhật lúc ${new Date().toLocaleTimeString("vi-VN")}`;
    })
    .catch((err) => {
      mapStatusEl.textContent = "Không thể tải dữ liệu thời tiết.";
      console.error(err);
    });
}

function initWithPosition(lat, lon) {
  map.setView([lat, lon], 12);
  loadWeather(lat, lon);
}

if (navigator.geolocation) {
  navigator.geolocation.getCurrentPosition(
    (pos) => initWithPosition(pos.coords.latitude, pos.coords.longitude),
    () => {
      mapStatusEl.textContent = "Không lấy được vị trí GPS, dùng vị trí mặc định.";
      initWithPosition(defaultLat, defaultLon);
    },
    { timeout: 8000 }
  );
} else {
  initWithPosition(defaultLat, defaultLon);
}
