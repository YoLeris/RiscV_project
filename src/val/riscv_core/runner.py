import os
import sys
import glob
import time
import shutil

from pathlib import Path

from cocotb.runner import get_runner, get_results

def get_repo_root():
    """Return the path to the root of the git repository containing this script."""
    current_path = Path(__file__).resolve()
    for parent in current_path.parents:
        if (parent / ".git").is_dir():
            return parent
    raise RuntimeError("Repository root with .git directory not found.")

def test_riscv_isa_test_runner(test_type="rv32ui", testname="rv32ui-p-simple", results_xml=None):
    # Use Icarus Verilog as the simulator
    sim = os.getenv("SIM", "verilator")

    # Get project path
    proj_path = Path(__file__).resolve().parent
    hdl_path = proj_path / "../.." / "rtl"
    bin_path = proj_path / "riscv_software_tests" / "output" / test_type
    
    # Create sim_build directory if it doesn't exist
    sim_build_dir = proj_path / "sim_build"
    sim_build_dir.mkdir(exist_ok=True)

    sim_run_dir = proj_path / "sim_run" / testname
    sim_run_dir.mkdir(parents=True, exist_ok=True)

    # Copy the test binary to the simulation run directory
    test_bin_path = bin_path / f"{testname}.bin"
    if not test_bin_path.exists():
        raise FileNotFoundError(f"Test binary {test_bin_path} does not exist. Please ensure the test is built correctly.")
    shutil.copy(test_bin_path, sim_run_dir / f"{testname}.bin")

    #Copy the test dump file to the simulation run directory
    test_dump_path = bin_path / f"{testname}.dump"
    if not test_dump_path.exists():
        raise FileNotFoundError(f"Test dump file {test_dump_path} does not exist. Please ensure the test is built correctly.")
    shutil.copy(test_dump_path, sim_run_dir / f"{testname}.dump")

    # Source files (only from hdl_path, not subfolders)
    sources = [
        os.path.join(hdl_path, f)
        for f in os.listdir(hdl_path)
        if os.path.isfile(os.path.join(hdl_path, f)) and os.path.splitext(f)[1] in [".sv", ".svh"]
    ]
    sources.insert(0, hdl_path / "common" / "riscv_definition.sv")

    
    # sources.append(hdl_path / "common/riscv_definition.sv")

    # Create runner
    runner = get_runner(sim)
    
    # Set environment variables to control waveform dumping
    os.environ["COCOTB_DUMP_WAVE_FORMAT"] = "fst"  # Use FST format
    os.environ["VERILATOR_TRACE"] = "1"          # Tell Verilator to generate trace files
    
    # Build the simulation
    runner.build(
        sources=sources,
        hdl_toplevel="riscv_core_wrapper",
        waves=True  # This tells cocotb to generate the wave dumping module
    )

    # Run the test with FST format
    xml_result = runner.test(
        hdl_toplevel="riscv_core_wrapper", 
        test_module="single_file_test",  # The test module to run
        waves=True,  # Enable wave dumping
        test_dir=sim_run_dir,
        extra_env={"TESTNAME": "rv32ui-p-simple", "TEST_PATH": f"{bin_path}/{testname}.bin"},
        plusargs=["--trace-fst --trace-structs --timing"],  # Use FST format for waves
        # results_xml=results_xml,  # Path to the results XML file
        log_file=f"{sim_run_dir}/sim.log"  # Log file for the run
    )
    # Check if the test passed
    return get_results(xml_result)  # This will return the results of the test run


if __name__ == "__main__":
    start = time.time()
    top_path = get_repo_root()  # Get the repo root
    bin_output_path = top_path / "riscv_software_tests" / "output" / "rv32ui"
    if not bin_output_path.exists():
        os.system(f"make -C {top_path} rv_tests")
        if not bin_output_path.exists():
            raise RuntimeError("Failed to build the RISC-V tests. Please check the Makefile and ensure the tests are built correctly.")
    if len(sys.argv) > 1:
        testname = sys.argv[1]
        testlist = [f"rv32ui-p-{testname}"]
    else:
        testlist = [os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(bin_output_path / "*.bin"))]
    test_results = {}
    num_passed = 0
    for test in testlist:
        result = test_riscv_isa_test_runner("rv32ui", test, results_xml=top_path / "src" / "val" / "riscv_core" / "results.xml")
        if result[0] != 1:
            raise ValueError(f"Unexpected number of test ran : {result[0]}. Expected 1.")
        if result[1] == 0:
            num_passed += 1
        test_results[test] = "PASS" if result[1] == 0 else "FAIL"
    print("Test results:")
    for test, status in test_results.items():
        print(f"{test}: {status}")
    print(f"Total tests passed: {num_passed}/{len(testlist)}")
    print(f"Time taken: {time.time() - start:.2f} seconds")