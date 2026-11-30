// Módulo de reservas de pistas (fixture de eval, código ficticio)
const DURACION_MIN = 90;

function aMinutos(hhmm) {
  const [h, m] = hhmm.split(":").map(Number);
  return h * 60 + m;
}

function haySolape(nueva, existente) {
  const ini = aMinutos(nueva.inicio);
  const fin = ini + DURACION_MIN;
  const exIni = aMinutos(existente.inicio);
  const exFin = exIni + DURACION_MIN;
  return ini <= exFin && fin >= exIni;
}

function pistaLibre(pista, nueva, reservas) {
  return reservas
    .filter((r) => r.pista === pista && r.fecha === nueva.fecha)
    .every((r) => !haySolape(nueva, r));
}

function crearReserva(pista, nueva, reservas) {
  if (!pistaLibre(pista, nueva, reservas)) {
    throw new Error("PISTA_OCUPADA");
  }
  const reserva = { ...nueva, pista, id: reservas.length + 1 };
  reservas.push(reserva);
  return reserva;
}

module.exports = { aMinutos, haySolape, pistaLibre, crearReserva };
