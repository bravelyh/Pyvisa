import time
import pyvisa as pv


class Thermal_Stream:
    
    def __init__(self):
        self.rm = pv.ResourceManager()
        self.my_ins = self.rm.open_resource('GPIB0::9::INSTR')
        self.my_ins.write_termination = None

    def flow_on(self):
        self.my_ins.write("FLOW 1")

    def flow_off(self):
        self.my_ins.write("FLOW 0")

    def get_idn(self):
        self.my_ins.write("*IDN?")
        return self.my_ins.read()
    
    def set_setpoint(self, temp):
        if temp > 35:
            temp_zone = 0
        elif temp < 15:
            temp_zone = 2
        else:
            temp_zone = 1
        self.my_ins.write(f"SETN {temp_zone}")
        self.my_ins.write(f"SETP {temp}")

    def set_soak(self, soak_time):
        self.my_ins.write(f"SOAK {soak_time}")

    def set_accuracy(self, accuracy):
        self.my_ins.write(f"WNDW {accuracy}")

    def get_TECR(self):
        self.my_ins.write("TECR?")
        return float(self.my_ins.read())
    
    def set_temp(self, temp):
        self.set_setpoint(temp)
        self.flow_on()
        while True:
            TECR = self.get_TECR()
            if TECR == 1.0:
                break
            time.sleep(1)  # Wait 1 second before next read
