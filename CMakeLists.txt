cmake_minimum_required(VERSION 3.16)
project(usdphysics_conformance NONE)
enable_testing()

# No C++ of its own: CMake is a ctest runner for the Lean proofs and the gates.
#   -DLIGHTUSD_BUILD_DIR=<LightUSD build dir>   (LightUSD replay and optional dataset reports)
#   -DSIMREADY_ASSETS=<SimReady assets dir>     (optional dataset gate)
set(LIGHTUSD_BUILD_DIR "" CACHE PATH "LightUSD build directory")
set(ORACLE_PYTHON "" CACHE STRING "Python used with the stock OpenUSD wheel (scripts/setup-oracle.sh)")
set(ORACLE_PYTHONPATH "" CACHE PATH "site-packages directory holding usd-core")
set(SIMREADY_ASSETS "" CACHE PATH "SimReady assets directory (optional)")

find_program(LAKE lake HINTS $ENV{HOME}/.elan/bin)
find_package(Python3 REQUIRED COMPONENTS Interpreter)
set(SRC ${CMAKE_CURRENT_SOURCE_DIR})

function(gate name)
  add_test(NAME ${name} COMMAND ${ARGN})
  set_tests_properties(${name} PROPERTIES LABELS "gate")
endfunction()

if(LAKE)
  add_test(NAME lean_build COMMAND ${LAKE} build WORKING_DIRECTORY ${SRC}/verif/lean)
  set_tests_properties(lean_build PROPERTIES LABELS "lean")
  add_test(NAME lean_axiom_audit COMMAND bash ${SRC}/scripts/audit-axioms.sh)
  set_tests_properties(lean_axiom_audit PROPERTIES LABELS "lean" DEPENDS lean_build)
endif()
gate(issue_tags bash ${SRC}/scripts/check-lean-issues.sh)
gate(spec_citations ${Python3_EXECUTABLE} ${SRC}/scripts/check-lean-spec-citations.py --max-unverified 0)
foreach(version 26.05 26.11)
  gate(spec_provenance_${version} sha256sum -c SHA256SUMS)
  set_tests_properties(spec_provenance_${version} PROPERTIES WORKING_DIRECTORY ${SRC}/openusd/${version})
endforeach()

if(LIGHTUSD_BUILD_DIR)
  foreach(tool lusdchecker usd-mass-props)
    if(NOT EXISTS "${LIGHTUSD_BUILD_DIR}/${tool}${CMAKE_EXECUTABLE_SUFFIX}")
      message(FATAL_ERROR "LIGHTUSD_BUILD_DIR does not contain ${tool}")
    endif()
  endforeach()
  add_test(NAME lightusd_replay
           COMMAND ${Python3_EXECUTABLE} ${SRC}/tests/lightusd_replay.py "${LIGHTUSD_BUILD_DIR}")
  set_tests_properties(lightusd_replay PROPERTIES LABELS "conformance" TIMEOUT 240)
endif()

if(LIGHTUSD_BUILD_DIR AND SIMREADY_ASSETS)
  add_test(NAME simready_physics_validate
           COMMAND ${Python3_EXECUTABLE} -I ${SRC}/scripts/simready_validate.py
                   ${SIMREADY_ASSETS} ${LIGHTUSD_BUILD_DIR}/lusdchecker 4)
  set_tests_properties(simready_physics_validate PROPERTIES LABELS "dataset" TIMEOUT 3600)
endif()

if(ORACLE_PYTHON AND ORACLE_PYTHONPATH)
  add_test(NAME reference_replay COMMAND ${ORACLE_PYTHON} ${SRC}/tests/reference_replay.py)
  set_tests_properties(reference_replay PROPERTIES LABELS "conformance" SKIP_RETURN_CODE 77
                       ENVIRONMENT "PYTHONPATH=${ORACLE_PYTHONPATH}")
endif()
