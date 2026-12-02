// Day 1: roll physics only, no controller yet.
// Writes roll.csv with time, torque, rate and angle.
#include <cstdio>

int main() {
  const double PI = 3.14159265358979;
  const double dt = 0.01;        // seconds per step (10 ms)
  const double inertia = 0.02;   // kg*m^2, made-up value for a small craft
  const double endTime = 5.0;    // seconds

  double angle = 0.0;            // radians
  double rate = 0.0;             // radians per second

  FILE* out = std::fopen("roll.csv", "w");
  if (!out) {
    std::printf("Cannot open roll.csv. Is it open in Excel?\n");
    return 1;
  }
  std::fprintf(out, "time_s,torque_Nm,rate_deg_s,angle_deg\n");

  const int steps = static_cast<int>(endTime / dt + 0.5);
  for (int i = 0; i <= steps; i++) {
    // Torque pulse from step 100 to step 119, which is 1.0 s to 1.2 s.
    double torque = (i >= 100 && i < 120) ? 0.05 : 0.0;

    std::fprintf(out, "%.2f,%.3f,%.3f,%.3f\n",
                 i * dt, torque, rate * 180.0 / PI, angle * 180.0 / PI);

    // TODO 1: torque changes the rate.
    // Angular acceleration = torque / inertia. Add acceleration * dt to rate.

    // TODO 2: the rate changes the angle. Add rate * dt to angle.
  }

  std::fclose(out);
  std::printf("Final rate:  %.2f deg/s\n", rate * 180.0 / PI);
  std::printf("Final angle: %.2f deg\n", angle * 180.0 / PI);
  return 0;
}
