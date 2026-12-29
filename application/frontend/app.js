// Les trois catégories affichées : le type envoyé à l'API et le titre de la carte
const TYPES = {
  temperature: "Température",
  humidity: "Humidité",
  air_quality: "Qualité de l'air",
};
const UNITS = { celsius: "°C" };   // les autres unités (%, ppm) s'affichent telles quelles
const REFRESH_MS = 30000;

// Appelle l'API. L'adresse est relative : c'est l'HTTPRoute qui envoie /api vers le service api.
async function getJson(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`${path} a répondu ${response.status}`);
  return response.json();
}

const formatDate = (m) => new Date(m.timestamp).toLocaleString("fr-FR", { dateStyle: "short", timeStyle: "medium" });
const formatValue = (m) => `${m.value.toFixed(1)} ${UNITS[m.unit] ?? m.unit}`;

// Crée une ligne de tableau. textContent évite d'injecter du HTML venant des données.
function createRow(cells, isAnomaly) {
  const row = document.createElement("tr");
  if (isAnomaly) row.className = "anomaly";
  for (const text of cells) {
    const cell = document.createElement("td");
    cell.textContent = text;
    row.append(cell);
  }
  return row;
}

// Transforme les valeurs en points "x,y" pour la courbe SVG (zone de 100 x 100)
function chartPoints(values) {
  const min = Math.min(...values);
  const range = Math.max(...values) - min || 1;
  const step = 100 / Math.max(values.length - 1, 1);
  return values.map((v, i) => `${i * step},${95 - ((v - min) / range) * 90}`).join(" ");
}

// Crée les cartes vides au chargement de la page
function createCards() {
  for (const [type, title] of Object.entries(TYPES)) {
    const card = document.createElement("section");
    card.className = "card";
    card.id = type;
    card.innerHTML = `
      <h2>${title}</h2>
      <p class="last">–</p>
      <svg viewBox="0 0 100 100" preserveAspectRatio="none" role="img" aria-label="Évolution : ${title}">
        <polyline></polyline>
      </svg>
      <table>
        <thead><tr><th>Date</th><th>Valeur</th></tr></thead>
        <tbody></tbody>
      </table>`;
    document.querySelector("#cards").append(card);
  }
}

// Remplit une carte : dernière valeur, courbe et 10 dernières mesures
function updateCard(type, measurements) {
  if (measurements.length === 0) return;
  const card = document.getElementById(type);
  const last = card.querySelector(".last");
  last.textContent = formatValue(measurements[0]);   // l'API renvoie la plus récente en premier
  last.classList.toggle("anomaly", measurements[0].anomaly);

  const oldestFirst = measurements.map((m) => m.value).reverse();
  card.querySelector("polyline").setAttribute("points", chartPoints(oldestFirst));
  card.querySelector("tbody").replaceChildren(
    ...measurements.slice(0, 10).map((m) => createRow([formatDate(m), formatValue(m)], m.anomaly))
  );
}

function updateAlerts(alerts) {
  const rows = alerts.map((m) => createRow([formatDate(m), TYPES[m.type], m.sensor_id, formatValue(m)], true));
  if (rows.length === 0) {
    const row = createRow(["Aucune valeur anormale"], false);
    row.firstChild.colSpan = 4;
    rows.push(row);
  }
  document.querySelector("#alerts").replaceChildren(...rows);
}

async function refresh() {
  const status = document.querySelector("#status");
  try {
    for (const type of Object.keys(TYPES)) {
      updateCard(type, await getJson(`/api/measurements?type=${type}&limit=60`));
    }
    updateAlerts(await getJson("/api/alerts?limit=20"));
    status.textContent = `Mis à jour à ${new Date().toLocaleTimeString("fr-FR")}`;
  } catch (error) {
    status.textContent = `API injoignable : ${error.message}`;
  }
}

createCards();
refresh();
setInterval(refresh, REFRESH_MS);
