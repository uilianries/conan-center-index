find_package(absl REQUIRED CONFIG)
find_package(SPIRV-Headers REQUIRED CONFIG)
find_package(VulkanHeaders REQUIRED CONFIG)
find_package(VulkanUtilityLibraries REQUIRED CONFIG)
find_package(SPIRV-Tools REQUIRED CONFIG)
find_package(opengl-registry REQUIRED CONFIG)

# The bundled (monolithic) shared library only collects object files from Dawn's own targets,
# so imported dependencies must be linked explicitly once webgpu_dawn is defined.
if(DAWN_BUILD_MONOLITHIC_LIBRARY STREQUAL "SHARED")
    cmake_language(DEFER CALL target_link_libraries webgpu_dawn PRIVATE abseil::abseil spirv-tools::spirv-tools)
endif()
