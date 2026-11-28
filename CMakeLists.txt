cmake_minimum_required(VERSION 3.20)
project(hello_world LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_library(addition src/add.cpp)
target_include_directories(addition PUBLIC include)
add_executable(hello src/main.cpp)
add_executable(test_add tests/test_add.cpp)
target_link_libraries(test_add PRIVATE addition)

enable_testing()
add_test(NAME BasicAddition COMMAND test_add)
add_test(NAME HelloWorldOutput COMMAND ${CMAKE_COMMAND}
    "-DHELLO=$<TARGET_FILE:hello>"
    -P "${CMAKE_CURRENT_SOURCE_DIR}/tests/check_hello.cmake")
