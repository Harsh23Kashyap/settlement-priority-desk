// Bounded experiment harness for the pinned GPL SPEEDEX implementation.
// This does not invoke consensus, wallets, or the published throughput workload.
#include <fstream>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <random>
#include "synthetic_data_generator/synthetic_data_gen.cc"
// Clang sees this definition before the first harness use.
#include "experiments/tatonnement_sim_setup.h"
#include "price_computation/lp_solver.h"
namespace speedex {
// The pinned definition is external but absent from its public header.
BoundsInfo get_bounds_info(Orderbook&, Price*, ApproximationParameters);
}
using namespace speedex;
int main(int argc, char** argv) {
    if (argc != 4) return 2;
    const unsigned seed = std::stoul(argv[1]);
    const unsigned assets = std::stoul(argv[2]);
    const unsigned requested = std::stoul(argv[3]);
    if (assets != 8 && assets != 10) return 3;
    GenerationOptions options;
    if (!options.parse("synthetic_data_config/cryptocoin_params.yaml")) return 4;
    options.num_assets = assets;
    options.num_accounts = 16;
    options.reserve_currency = false;
    std::minstd_rand generator(seed);
    GeneratorState state(generator, options, "", std::nullopt);
    std::vector<double> reference(assets);
    for (unsigned a = 0; a < assets; ++a) reference[a] = 1.0 + double(a) / 16.0;
    auto offers = state.make_offer_list(reference, requested);
    TatonnementExperimentData data;
    data.num_assets = assets;
    data.offers = offers;
    auto manager = load_experiment_data(data, offers.size());
    const char* export_root = std::getenv("SPEEDEX_EXPORT_ROOT");
    std::string stem = std::string(export_root ? export_root : "../../results/native") + "/s" + std::to_string(seed) + "-a" + std::to_string(assets) + "-n" + std::to_string(requested);
    std::ofstream of(stem + "-offers.csv");
    of << "sell,buy,amount,min_price_raw,owner,offer_id\n";
    for (auto const& o : offers) of << o.category.sellAsset << ',' << o.category.buyAsset << ',' << o.amount << ',' << o.minPrice << ',' << o.owner << ',' << o.offerId << '\n';
    if (!of) return 5;
    unsigned perturbations[] = {0, 1, 10, 50}; // per mille, alternating asset sign
    for (unsigned delta : perturbations) {
        std::vector<Price> prices(assets);
        std::ofstream pf(stem + "-d" + std::to_string(delta) + "-prices.csv");
        pf << "asset,price_raw\n";
        for (unsigned a = 0; a < assets; ++a) {
            prices[a] = price::from_double(reference[a] * (1.0 + (a % 2 ? -1.0 : 1.0) * delta / 1000.0));
            pf << a << ',' << prices[a] << '\n';
        }
        ApproximationParameters approx{.tax_rate = 15, .smooth_mult = 10};
        LPSolver solver(*manager);
        auto instance = solver.make_instance();
        bool feasible = solver.check_feasibility(prices.data(), instance, approx);
        std::ofstream out(stem + "-d" + std::to_string(delta) + "-bounds.csv");
        out << "idx,sell,buy,lower,upper,native_flow,native_tax,lower_feasible,status\n";
        std::vector<BoundsInfo> bounds;
        for (auto& book : manager->get_orderbooks()) bounds.push_back(get_bounds_info(book, prices.data(), approx));
        try {
            auto result = solver.solve(prices.data(), approx, true);
            for (size_t i = 0; i < bounds.size(); ++i) {
                auto const& b = bounds[i];
                out << i << ',' << b.category.sellAsset << ',' << b.category.buyAsset << ',' << b.bounds.first << ',' << b.bounds.second << ',' << std::setprecision(17) << result.orderbook_params.at(i).supply_activated.to_double() << ',' << unsigned(result.tax_rate) << ',' << feasible << ",ok\n";
            }
        } catch (std::exception const& e) {
            std::cerr << stem << " delta=" << delta << ": " << e.what() << '\n';
            for (size_t i = 0; i < bounds.size(); ++i) {
                auto const& b = bounds[i];
                out << i << ',' << b.category.sellAsset << ',' << b.category.buyAsset << ',' << b.bounds.first << ',' << b.bounds.second << ",nan,-1," << feasible << ",native_exception\n";
            }
        }
        if (!out || !pf) return 6;
    }
}
