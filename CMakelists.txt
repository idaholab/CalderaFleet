cmake_minimum_required(VERSION 3.5)
 
project(CalderaFleet)

set(CMAKE_POSITION_INDEPENDENT_CODE ON)

# Update submodules
find_package(Git QUIET)
if(GIT_FOUND AND EXISTS "${PROJECT_SOURCE_DIR}/.git")
    option(GIT_SUBMODULE "Check submodules during build" ON)
    if(GIT_SUBMODULE)
        message(STATUS "Submodule update")
        execute_process(COMMAND ${GIT_EXECUTABLE} submodule update --init --recursive
                        WORKING_DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}
                        RESULT_VARIABLE GIT_SUBMOD_RESULT)
        if(NOT GIT_SUBMOD_RESULT EQUAL "0")
            message(FATAL_ERROR "git submodule update --init --recursive failed with ${GIT_SUBMOD_RESULT}, please checkout submodules")
        endif()
    endif()
endif()

if(NOT EXISTS "${PROJECT_SOURCE_DIR}/extern/Caldera_ICM/CMakeLists.txt")
    message(FATAL_ERROR "The submodules were not downloaded! GIT_SUBMODULE was turned off or failed. Please update submodules and try again.")
endif()

#Find pybind11
find_package(pybind11 CONFIG)
#Find OpenMP
if(APPLE)
    if(CMAKE_C_COMPILER_ID MATCHES "Clang\$")
        set(OpenMP_C_FLAGS "-Xpreprocessor -fopenmp")
        set(OpenMP_C_LIB_NAMES "omp")
        set(OpenMP_omp_LIBRARY omp)
    endif()
    if(CMAKE_CXX_COMPILER_ID MATCHES "Clang\$")
        set(OpenMP_CXX_FLAGS "-Xpreprocessor -fopenmp")
        set(OpenMP_CXX_LIB_NAMES "omp")
        set(OpenMP_omp_LIBRARY omp)
    endif()
endif()
find_package(OpenMP REQUIRED)

# The link and include directories for OpenMP
# (assumes they're located where homebrew would install them)
if(APPLE)
    message(CMAKE_HOST_SYSTEM_PROCESSOR="${CMAKE_HOST_SYSTEM_PROCESSOR}")
    if(CMAKE_HOST_SYSTEM_PROCESSOR MATCHES "arm64")
        # On my M2 MacBook Pro the homebrew dir for libomp was this:
        # include_directories("/opt/homebrew/opt/libomp/include")
        # link_directories("/opt/homebrew/opt/libomp/lib")
        
        include_directories("/opt/homebrew/opt/libomp/include")
        link_directories("/opt/homebrew/opt/libomp/lib")
    else()
        # But on Intel it was this:
        # include_directories("/usr/local/opt/libomp/include")
        # link_directories("/usr/local/opt/libomp/lib")
        
        include_directories("/usr/local/opt/libomp/include")
        link_directories("/usr/local/opt/libomp/lib")
    endif()
endif()

# Make sure C++11 flag is set for macOS.
if(APPLE)
    if(CMAKE_CXX_COMPILER_ID MATCHES "Clang\$")
        if(USING_OSRM_ON_MAC)
            set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -std=c++17")
        else()
            set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -std=c++11")
        endif()
    endif()
endif()

############################################
### FOR OpenStreetMaps Route-Engine OSRM ###
############################################
if(USING_OSRM_ON_MAC)
    add_compile_definitions(COMPILE_OSRM_BACKEND=1)
    set(CMAKE_CXX_STANDARD 17)
    set(CMAKE_CXX_STANDARD_REQUIRED ON)
    set(CMAKE_CXX_EXTENSIONS OFF)
    list(APPEND CMAKE_MODULE_PATH "${CMAKE_CURRENT_SOURCE_DIR}/cmake")
    link_directories(${LibOSRM_LIBRARY_DIRS})
    find_package(LibOSRM REQUIRED)
    link_libraries(${LibOSRM_LIBRARIES} ${LibOSRM_DEPENDENT_LIBRARIES})
    include_directories(SYSTEM ${LibOSRM_INCLUDE_DIRS})
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${LibOSRM_CXXFLAGS}")
endif()

# Set installation dir
SET(INSTALL_DIR ${PROJECT_SOURCE_DIR}/libs)

set(CMAKE_INSTALL_PREFIX ${INSTALL_DIR})

add_subdirectory(extern/Caldera_ICM)
add_subdirectory(extern/CalderaBESS)
add_subdirectory(extern/Caldera_CDM)

install(
  DIRECTORY "${CMAKE_SOURCE_DIR}/extern/CalderaBESS/src/Helpers"
  DESTINATION "BESS"
)

install(
  DIRECTORY "${CMAKE_SOURCE_DIR}/extern/CalderaBESS/EC_bat_params"
  DESTINATION "BESS"
)