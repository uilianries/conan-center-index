#include <cstdlib>
#include <iostream>
#include <webgpu/webgpu.h>

int main() {
    WGPUInstance instance = wgpuCreateInstance(nullptr);
    wgpuInstanceRelease(instance);
    std::cout << "Dawn test package passed" << std::endl;
    return EXIT_SUCCESS;
}
