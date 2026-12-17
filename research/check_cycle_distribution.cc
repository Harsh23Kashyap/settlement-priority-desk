#include <array>
#include <iostream>
#include "synthetic_data_generator/synthetic_data_gen_options.h"
int main() {
    speedex::GenerationOptions options;
    if (!options.parse("synthetic_data_config/cryptocoin_params.yaml")) return 2;
    std::array<int, 6> counts{};
    for (int i = 0; i < 275; ++i) {
        int size = options.cycle_dist.get_size((i + 0.5) / 275.0);
        if (size < 2 || size > 7) return 3;
        counts[size - 2]++;
    }
    std::array<int, 6> expected{100, 80, 50, 30, 10, 5};
    if (counts != expected) return 4;
    if (options.cycle_dist.get_size(0.0) != 2 || options.cycle_dist.get_size(1.0) != 7) return 5;
    for (int i = 0; i < 6; ++i) std::cout << i+2 << ':' << counts[i] << '\n';
    std::cout << "All 275 stratified CDF checks and both endpoints passed.\n";
}
