import os
import time
import sys
sys.path.append(r'C:\\MPAA Validation\\Project Standard Library\\Python Library')

from STM32_I2C import *
from Thermal_Stream import *
from APx555 import *

def Low_Latency_Path(file_path, audio_path_script, low_latency_path_script, 
                     ffll_path_script, all_path_script):
    AP_Seq = APx555(APxOperatingMode.SequenceMode)
    I2C = STM32_I2C()

    path_scripts = {
        "Audio": audio_path_script,
        "LL": low_latency_path_script,
        "FFLL": ffll_path_script,
        "ALL": all_path_script
    }

    measurement = AP_Seq.apx.SteppedFrequencySweep
    AP_Seq.show_measurement("Signal Path1", "Stepped Frequency Sweep")   
    for SR in [48000, 96000]:
        AP_Seq.sample_rate(SR)
        AP_Seq.clear_data(measurement)
        for DATA_PATH, script in path_scripts.items():
            if script:  # Only process if script is not empty
                I2C.write_script(script)
                AP_Seq.start_measurement(measurement)
        AP_Seq.save_graph(file_path, measurement, [f"{SR/1000}k"])

    measurement = AP_Seq.apx.ContinuousSweep
    AP_Seq.show_measurement("Signal Path1", "Continuous Sweep")
    for SR in [48000, 96000]:
        AP_Seq.sample_rate(SR)
        AP_Seq.clear_data(measurement)
        for DATA_PATH, script in path_scripts.items():
            if script:
                I2C.write_script(script)
                AP_Seq.start_measurement(measurement)
        AP_Seq.save_graph(file_path, measurement, [f"{SR/1000}k"])

    measurement = AP_Seq.apx.DutDelay
    AP_Seq.show_measurement("Signal Path1", "DUT Delay")   
    for SR in [48000, 96000, 192000]:
        AP_Seq.sample_rate(SR)
        if SR == 192000:
            if audio_path_script:
                I2C.write_script(audio_path_script)
                AP_Seq.start_measurement(measurement)
                AP_Seq.save_graph(file_path, measurement, [f"{SR/1000}k", "Audio"])
        else:
            for DATA_PATH, script in path_scripts.items():
                if script:
                    I2C.write_script(script)
                    AP_Seq.start_measurement(measurement)
                    AP_Seq.save_graph(file_path, measurement, [f"{SR/1000}k", DATA_PATH])

            


def IV_Sense_Freq_Response(file_path):
    AP_Bench = APx555(APxOperatingMode.BenchMode)
    measurement = AP_Bench.apx.BenchMode.Measurements.SteppedSweep

    AP_Bench.start_measurement(measurement)
    AP_Bench.save_graph(file_path, measurement)

def Temp_Sensor_Sweep(file_path, temp_sensor_read_script, sweep_start, sweep_stop, sweep_step, a, b):
    I2C = STM32_I2C()
    TS = Thermal_Stream()
    TS.set_accuracy(1)
    TS.set_soak(30)

    force_temps = []
    reg_readings = []
    sense_temps = []

    for temp in range(sweep_start, sweep_stop + 1, sweep_step):
        TS.set_temp(temp)

        # Read temp sensor value using I2C.send_script
        raw = I2C.send_script(temp_sensor_read_script)  # Should return something like [['E075A1']]
        try:
            hex_str = raw[0][0]  # Get 'E075A1'
            reg_val = hex_str[-2:]  # Get 'A1'
            print(reg_val)
            D = int(reg_val, 16)
        except Exception:
            reg_val = "00"
            D = 0  # or handle error

        value = a * D + b
        force_temps.append(temp)
        reg_readings.append(reg_val)
        sense_temps.append(value)

    # Export to txt file
    output_file = os.path.join(file_path, "temp_sensor.txt")
    with open(output_file, "w") as f:
        f.write("force temp\treg reading\tsense temp\n")
        for t, r, s in zip(force_temps, reg_readings, sense_temps):
            f.write(f"{t}\t{r}\t{s:.2f}\n")


def TFB_Threshold_Test(file_path, TFB_enable_script, max_attenuation_slope_script, 
                       max_threshold_script, threshold_script, min_threshold_script, 
                       threshold, max_attenuation, slope):
    AP_Bench = APx555(APxOperatingMode.BenchMode)
    TS = Thermal_Stream()

def TFB_Timing_Test(file_path, TFB_enable_script, max_attenuation_slope_script, 
                       max_threshold_script, min_threshold_script, attack_script, release_script, 
                       hold_script, hold_disable_script, threshold, max_attenuation, attack, release, hold):
    AP_Bench = APx555(APxOperatingMode.BenchMode)
    I2C = STM32_I2C()
    TS = Thermal_Stream()
    measurement = AP_Bench.apx.BenchMode.Measurements.Fft

    # Enable TFB and set max attenuation
    I2C.write_script(TFB_enable_script)
    I2C.write_script(max_attenuation_slope_script)

    # Force Temp
    TS.set_accuracy(3)
    TS.set_soak(1)
    TS.set_temp(threshold)

    # Attack
    # Setup acquisition length and x-axis range base on max attenuation and attack time
    acq_length = max_attenuation / attack / 1000 + 0.5  # e.g. 12dB, 0.01dB/ms, need 1.2s
    if acq_length < 2.001:  # at least 2.001s for 96000 FFT length
        acq_length = 2.001
    measurement.AcquisitionSeconds = acq_length
    AP_Bench.set_x_axis_range(measurement.Scope, 0, acq_length)
    # Setup attack time
    I2C.write_script(attack_script)
    # Release TFB
    I2C.write_script(max_threshold_script)
    AP_Bench.start_measurement_non_blocking(measurement)
    time.sleep(0.5)
    # Trigger TFB
    I2C.write_script(min_threshold_script)
    while measurement.IsStarted:
        pass
    AP_Bench.save_graph(file_path, measurement, [f"Max Attenuation={max_attenuation}dB", f"Attack={attack}dBms"])

    # Release
    # Setup acquisition length and x-axis range base on max attenuation and release time
    acq_length = max_attenuation / release / 1000 + 0.5  # e.g. 12dB, 0.01dB/ms, need 1.2s
    if acq_length < 2.001:  # at least 2.001 for 96000 FFT length
        acq_length = 2.001
    measurement.AcquisitionSeconds = acq_length
    AP_Bench.set_x_axis_range(measurement.Scope, 0, acq_length)
    # Setup release time, hold time = 0ms
    I2C.write_script(hold_disable_script)
    I2C.write_script(release_script)
    # Trigger TFB
    I2C.write_script(min_threshold_script)
    AP_Bench.start_measurement_non_blocking(measurement)
    time.sleep(0.5)
    # Release TFB
    I2C.write_script(max_threshold_script)
    while measurement.IsStarted:
        pass
    AP_Bench.save_graph(file_path, measurement, [f"Max Attenuation={max_attenuation}dB", f"Release={release}dBms"])

    # Hold
    # Setup acquisition length and x-axis range base on hold time
    acq_length = hold/1000 + max_attenuation/release/1000 + 0.5
    if acq_length < 2.001:  # at least 2.001s for 96000 FFT length
        acq_length = 2.001
    measurement.AcquisitionSeconds = acq_length
    AP_Bench.set_x_axis_range(measurement.Scope, 0, acq_length)

    # Hold = 0ms
    I2C.write_script(hold_disable_script)
    # Trigger TFB
    I2C.write_script(min_threshold_script)
    time.sleep(2)   # Wait for max attenuation
    AP_Bench.start_measurement_non_blocking(measurement)
    time.sleep(0.5)
    # Release TFB
    I2C.write_script(max_threshold_script)
    while measurement.IsStarted:
        pass
    AP_Bench.save_graph(file_path, measurement, [f"Max Attenuation={max_attenuation}dB", f"Hold={0}ms"])

    # Hold = specified time
    I2C.write_script(hold_script)
    # Trigger TFB
    I2C.write_script(min_threshold_script)
    time.sleep(2)   # Wait for max attenuation
    AP_Bench.start_measurement_non_blocking(measurement)
    time.sleep(0.5)
    # Release TFB
    I2C.write_script(max_threshold_script)
    while measurement.IsStarted:
        pass
    AP_Bench.save_graph(file_path, measurement, [f"Max Attenuation={max_attenuation}dB", f"Hold={hold}ms"])
