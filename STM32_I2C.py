import time
import pyvisa as pv

class STM32_I2C:
    def __init__(self):
        self.rm = pv.ResourceManager()
        self.my_ins = self.rm.open_resource('ASRL9::INSTR')
        self.my_ins.baud_rate = 115200
        self.my_ins.write_termination = None
    
    def close(self):
        if self.my_ins is not None:
            self.my_ins.close()

    def write(self, device_addr, reg_addr, reg_data):
        # reg_data can be a string like "44" or "001F4000"
        reg_data = reg_data.upper()
        data_number = len(reg_data) // 2  # number of registers to write
        cmd_length = f"00{(data_number) * 2 + 18}"  # total command length
        delay = "00"
        # Compose the command string
        cmd = f"1{cmd_length}00000{data_number}0{device_addr}{reg_addr}{reg_data}{delay}"
        self.my_ins.write(cmd)
        # Read the 8-byte error code
        error_code = self.my_ins.read_bytes(8).decode()  
        time.sleep(0.1)
    
    def read(self, device_addr, reg_addr, data_number):
        # data_number is number of registers to read, starting from reg_addr
        # data_number should be a decimal integer between 1 and 9
        cmd_length = f"00{data_number * 2 + 18}"
        byte_length = data_number * 6
        reg_data = '00' * data_number  # Place 00 for reg_data
        delay = "00"
        # Compose the command string
        cmd = f"1{cmd_length}00000{data_number}1{device_addr}{reg_addr}{reg_data}{delay}"
        self.my_ins.write(cmd)
        # first 8 bytes are the error code
        error_code = self.my_ins.read_bytes(8).decode()
        read_item = self.my_ins.read_bytes(byte_length).decode()
        time.sleep(0.1)
        # Extract each 6-character data field
        data_read = [read_item[i*6 : (i+1)*6] for i in range(data_number)]
        return data_read

    # Example write script:
    # w e0 00 00
    # w e0 7f 8c
    # w e0 00 23
    # w e0 e4 00 1f 40 00

    # Example read script:
    # w e0 00 00
    # w e0 7f 00
    # r e0 d1 02
    # r e0 d7 02
    def send_script(self, script):
        results = []
        for idx, line in enumerate(script.splitlines(), 1):
            parts = line.strip().upper().split()
            if not parts:
                continue  # skip empty lines
            if parts[0] == "W" and len(parts) >= 4:
                device_addr = parts[1]
                reg_addr = parts[2]
                data = ''.join(parts[3:])  # Combine all remaining parts as reg_data
                self.write(device_addr, reg_addr, data)
            elif parts[0] == "R" and len(parts) == 4:
                device_addr = parts[1]
                reg_addr = parts[2]
                if not parts[3].isdigit():
                    raise ValueError(f"Error in line {idx}: '{line}' - data number must be a decimal integer (1~9)")
                data_number = int(parts[3])
                if data_number < 1 or data_number > 9:
                    raise ValueError(f"Error in line {idx}: '{line}' - data number must be between 1 and 9")
                result = self.read(device_addr, reg_addr, data_number)
                results.append(result)
            else:
                raise ValueError(
                    f"Error in line {idx}: '{line}' - format should be 'w <DEV_ADDR> <REG_ADDR> <DATA...>' or 'r <DEV_ADDR> <REG_ADDR> <DATA_NUM>'"
                )
        return results
        # r e0 d1 02
        # r e0 d7 02
        # example return value: [['E0D105', 'E0D2A4'], ['E0D305', 'E0D4FD']]
