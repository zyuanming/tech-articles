#include <cstdlib>
#include <iostream>
#include <vector>
struct Item {
    static int relocations;
    int value;
    explicit Item(int x) : value(x) {}
    Item(Item&& other) noexcept : value(other.value) { ++relocations; }
    Item(const Item& other) : value(other.value) { ++relocations; }
};
int Item::relocations = 0;
void run(bool reserve_first) {
    std::vector<Item> v;
    if (reserve_first) v.reserve(32);
    Item::relocations = 0;
    for (int i=1; i<=32; ++i) {
        int before=Item::relocations;
        v.emplace_back(i);
        for (int j=0; j<i; ++j) if (v[j].value != j+1) std::abort();
        std::cout << reserve_first << ',' << v.size() << ',' << v.capacity()
                  << ',' << Item::relocations-before << ',' << Item::relocations << '\n';
    }
}
int main() {
    std::cout << "reserved,size,capacity,relocations,total\n";
    run(false);
    run(true);
}
