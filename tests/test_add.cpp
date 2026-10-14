#include "add.hpp"
#include <iostream>

int main() {
    const struct { int a; int b; int expected; } cases[] = {
        {2, 3, 5}, {-2, -3, -5}, {-2, 3, 1}, {0, 0, 0}, {7, 0, 7}
    };
    for (const auto& item : cases) {
        const int actual = add(item.a, item.b);
        if (actual != item.expected) {
            std::cerr << "BasicAddition failed: add(" << item.a << ", "
                      << item.b << ") = " << actual << "; expected "
                      << item.expected << '\n';
            return 1;
        }
    }
    std::cout << "BasicAddition: 5 cases passed\n";
    return 0;
}
