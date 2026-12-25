#pragma once
#include <cstdint>
#include <string>
#include <vector>
using i64 = std::int64_t;
struct Lot {
    std::string id, market, sku, status;
    i64 revision, minute, units, price;
};
struct Query {
    std::string id, market, sku;
    i64 start, end;
};
struct Batch {
    std::vector<Lot> lots;
    std::vector<Query> queries;
};
inline std::vector<std::string> report(const Batch& batch) {
    (void)batch;
    return {"not_implemented"};
}
