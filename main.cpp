#include "benchmark.hpp"
#include <charconv>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <tuple>

static bool identifier(const std::string& s) {
    if (s.empty() || s.size() > 48) return false;
    for (char c : s) if (!((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
                          (c >= '0' && c <= '9') || c == '_' || c == '-')) return false;
    return true;
}
static i64 number(const std::string& s, i64 lo, i64 hi) {
    i64 n = 0;
    auto r = std::from_chars(s.data(), s.data() + s.size(), n);
    if (r.ec != std::errc{} || r.ptr != s.data() + s.size() || n < lo || n > hi)
        throw std::runtime_error("invalid number");
    return n;
}
static auto payload(const Lot& p) {
    return std::tie(p.market, p.sku, p.minute, p.units, p.price, p.status);
}
static Batch load(std::istream& in) {
    Batch b;
    std::map<std::pair<std::string, i64>, std::size_t> seen;
    std::string line;
    std::size_t line_no = 0;
    while (std::getline(in, line)) {
        ++line_no;
        std::istringstream row(line);
        std::vector<std::string> t;
        for (std::string word; row >> word;) t.push_back(word);
        if (t.empty()) continue;
        try {
            if (t[0] == "P" && t.size() == 9 && identifier(t[1]) && identifier(t[3]) && identifier(t[4])) {
                Lot p{t[1], t[3], t[4], t[8], number(t[2], 1, 1000000000),
                    number(t[5], 0, 1000000000000LL), number(t[6], 1, 1000000),
                    number(t[7], 0, 10000000)};
                if (p.status != "settled" && p.status != "pending" && p.status != "void")
                    throw std::runtime_error("invalid status");
                auto [it, fresh] = seen.emplace(std::make_pair(p.id, p.revision), b.lots.size());
                if (fresh) b.lots.push_back(p);
                else if (payload(b.lots[it->second]) != payload(p))
                    throw std::runtime_error("conflicting revision");
            } else if (t[0] == "Q" && t.size() == 6 && identifier(t[1]) && identifier(t[2]) && identifier(t[3])) {
                Query q{t[1], t[2], t[3], number(t[4], 0, 1000000000000LL), number(t[5], 0, 1000000000000LL)};
                if (q.start >= q.end) throw std::runtime_error("invalid window");
                b.queries.push_back(q);
            } else throw std::runtime_error("invalid row");
        } catch (const std::exception& e) {
            throw std::runtime_error("line " + std::to_string(line_no) + ": " + e.what());
        }
    }
    if (in.bad()) throw std::runtime_error("read failure");
    return b;
}
int main(int argc, char** argv) {
    try {
        if (argc != 2 && argc != 3) throw std::runtime_error("usage: marketlens FILE [--validate]");
        if (argc == 3 && std::string(argv[2]) != "--validate") throw std::runtime_error("unknown option");
        std::ifstream in(argv[1]);
        if (!in) throw std::runtime_error("cannot open file");
        const Batch b = load(in);
        if (argc == 3) std::cout << "lots=" << b.lots.size() << " queries=" << b.queries.size() << '\n';
        else for (const auto& line : report(b)) std::cout << line << '\n';
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
