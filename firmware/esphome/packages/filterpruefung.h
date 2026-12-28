#pragma once
// Rechenteil der Filterprüfung (packages/filter.yaml). Ohne ESPHome-Abhängigkeiten, damit er sich am PC testen lässt.
//
// Prinzip: Der Wärmetauscher ist die Messblende. Ein voller Filter senkt bei gleicher Drehzahl den Luftstrom und damit
// den Druckverlust über den Wärmetauscher. Verglichen wird mit einer Referenz aus drei Punkten (Stufe 1, 3 und 5).
#include <algorithm>
#include <cmath>

namespace filterpruefung {

// Referenz eines Luftwegs: Druckverlust [Pa] und Drehzahl [min⁻¹] in Stufe 1, 3, 5. Alles 0 = keine Referenz.
struct Referenz {
  float dp[3];
  float n[3];
};

// Umwandlung für die gespeicherten globals (float[6]).
inline Referenz laden(const float *v) { return {{v[0], v[1], v[2]}, {v[3], v[4], v[5]}}; }
inline void speichern(const Referenz &r, float *v) {
  for (int i = 0; i < 3; i++) {
    v[i] = r.dp[i];
    v[i + 3] = r.n[i];
  }
}

// Plausibel, wenn Drehzahl und Druck von Stufe zu Stufe deutlich steigen (NaN fällt ebenfalls durch).
inline bool gueltig(const Referenz &r) {
  if (!(r.dp[0] >= 2.0f && r.n[0] >= 200.0f)) return false;
  for (int i = 1; i < 3; i++)
    if (!(r.n[i] >= r.n[i - 1] * 1.05f && r.dp[i] >= r.dp[i - 1] * 1.05f)) return false;
  return std::isfinite(r.dp[2]) && std::isfinite(r.n[2]);
}

// Druckverlust mit sauberem Filter bei dieser Drehzahl: zwischen den Referenzpunkten als Potenzfunktion
// interpoliert. NaN außerhalb des vermessenen Bereichs (±10 %) oder ohne Referenz.
inline float erwartet(const Referenz &r, float n) {
  if (!gueltig(r) || !(n >= r.n[0] * 0.9f && n <= r.n[2] * 1.1f)) return NAN;
  int i = n < r.n[1] ? 0 : 1;
  float m = std::log(r.dp[i + 1] / r.dp[i]) / std::log(r.n[i + 1] / r.n[i]);
  return r.dp[i] * std::pow(n / r.n[i], m);
}

// Laufender Vergleich eines Luftwegs, alle 10 s aufrufen.
class Luftweg {
 public:
  void zuruecksetzen() { *this = Luftweg(); }

  // messen = false: Pause (Bypass offen, Frostschutz, Anlage aus …), der letzte Wert bleibt stehen.
  void takt(const Referenz &r, float dp, float n, bool messen) {
    float soll = erwartet(r, n);
    if (!messen || std::isnan(soll) || !std::isfinite(dp)) {
      this->ruhig_ = 0;
      return;
    }
    // Nach einer Drehzahländerung 3 min warten, bis sich der Luftstrom eingestellt hat.
    if (!(std::fabs(n - this->n_bezug_) <= 0.05f * this->n_bezug_)) {
      this->n_bezug_ = n;
      this->ruhig_ = 0;
    }
    if (this->ruhig_ < 18) {
      this->ruhig_++;
      return;
    }
    // Gleitender Mittelwert über etwa 30 min gegen Windböen und offene Türen.
    if (this->anzahl_ < 180) this->anzahl_++;
    this->mittel_ += (100.0f * dp / soll - this->mittel_) / this->anzahl_;
  }

  // Druckverlust in % der Referenz; NaN, solange weniger als 5 min gemessen wurde.
  float prozent() const { return this->anzahl_ >= 30 ? this->mittel_ : NAN; }

 private:
  float n_bezug_{0}, mittel_{0};
  int ruhig_{0}, anzahl_{0};
};

// Zustand je Luftweg: [0] = Zuluftweg, [1] = Abluftweg.
inline Luftweg weg[2];
inline Referenz neu[2];  // Summen der laufenden Referenzmessung

}  // namespace filterpruefung
