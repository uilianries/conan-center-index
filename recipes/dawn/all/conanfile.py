from conan import ConanFile
from conan.tools.build import check_min_cppstd
from conan.tools.cmake import CMake, CMakeDeps, CMakeToolchain, cmake_layout
from conan.tools.files import copy, get, rmdir
from conan.tools.system import PyEnv
import os


required_conan_version = ">=2.26"


class PackageConan(ConanFile):
    name = "dawn"
    description = "Dawn, a WebGPU implementation"
    license = "BSD-3-Clause"
    url = "https://github.com/conan-io/conan-center-index"
    homepage = "https://dawn.googlesource.com/dawn"
    topics = ("webgpu", "graphics", "gpu")
    package_type = "library"
    settings = "os", "arch", "compiler", "build_type"
    options = {"shared": [True, False], "fPIC": [True, False]}
    default_options = {"shared": False, "fPIC": True}
    implements = ["auto_shared_fpic"]

    def export_sources(self):
        copy(self, "conan_deps.cmake", self.recipe_folder, os.path.join(self.export_sources_folder, "src"))

    def layout(self):
        cmake_layout(self, src_folder="src")

    def requirements(self):
        self.requires("abseil/[>=20240722.0 <=20260817.0]")
        self.requires("spirv-headers/1.4.357.0")
        if self.settings.os == "Linux":
            self.requires("vulkan-headers/1.4.357.0")
            self.requires("vulkan-utility-libraries/1.4.357.0")
            self.requires("spirv-tools/1.4.357.0")
            self.requires("opengl-registry/20240721")

    def validate(self):
        check_min_cppstd(self, 20)

    def build_requirements(self):
        self.tool_requires("cmake/[>=3.22]")

    def source(self):
        get(self, **self.conan_data["sources"][self.version], strip_root=True)

    def generate(self):
        pyenv = PyEnv(self)
        pyenv.install(["Jinja2~=3.0", "MarkupSafe~=3.0"])
        pyenv.generate()

        tc = CMakeToolchain(self)
        tc.cache_variables["Python3_EXECUTABLE"] = pyenv.env_exe
        tc.cache_variables["DAWN_ENABLE_INSTALL"] = True
        tc.cache_variables["DAWN_BUILD_SAMPLES"] = False
        tc.cache_variables["DAWN_BUILD_TESTS"] = False
        tc.cache_variables["DAWN_ENABLE_PIC"] = self.options.get_safe("fPIC", True)
        tc.cache_variables["DAWN_BUILD_PROTOBUF"] = False
        tc.cache_variables["TINT_BUILD_TESTS"] = False
        tc.cache_variables["DAWN_USE_GLFW"] = False
        tc.cache_variables["TINT_BUILD_CMD_TOOLS"] = False
        tc.cache_variables["TINT_BUILD_GLSL_VALIDATOR"] = False
        # INFO: Dawn requires BUILD_SHARED_LIBS=OFF whenever DAWN_BUILD_MONOLITHIC_LIBRARY is SHARED or STATIC
        tc.cache_variables["BUILD_SHARED_LIBS"] = False
        tc.cache_variables["DAWN_BUILD_MONOLITHIC_LIBRARY"] = "SHARED" if self.options.shared else "STATIC"
        tc.cache_variables["CMAKE_PROJECT_Dawn_INCLUDE"] = os.path.join(self.source_folder, "conan_deps.cmake")
        tc.generate()

        deps = CMakeDeps(self)
        deps.set_property("spirv-headers", "cmake_target_aliases", ["SPIRV-Headers"])
        deps.generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def package(self):
        copy(self, "LICENSE", self.source_folder, os.path.join(self.package_folder, "licenses"))
        cmake = CMake(self)
        cmake.install()
        rmdir(self, os.path.join(self.package_folder, "lib", "cmake"))

    def package_info(self):
        self.cpp_info.set_property("cmake_file_name", "Dawn")
        self.cpp_info.set_property("cmake_target_name", "dawn::webgpu_dawn")
        self.cpp_info.libs = ["webgpu_dawn"]
        if self.settings.os == "Macos":
            self.cpp_info.frameworks = ["Foundation", "IOSurface", "QuartzCore", "Cocoa", "IOKit", "Metal"]
        elif self.settings.os in ["Linux", "FreeBSD"]:
            self.cpp_info.system_libs = ["pthread", "dl"]
