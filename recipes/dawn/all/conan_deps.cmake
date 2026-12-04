find_package(absl REQUIRED CONFIG)
find_package(SPIRV-Headers REQUIRED CONFIG)

# The bundled (monolithic) shared library only collects object files from Dawn's own targets,
# so imported dependencies must be linked explicitly once webgpu_dawn is defined.
if(DAWN_BUILD_MONOLITHIC_LIBRARY STREQUAL "SHARED")
    cmake_language(DEFER CALL target_link_libraries webgpu_dawn PRIVATE abseil::abseil)
endif()
