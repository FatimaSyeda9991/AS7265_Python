import time
import struct
import smbus2
import subprocess
import os

_DEFAULT_NAME = "Qwiic AS7265x"
_AVAILABLE_I2C_ADDRESS = [0x49]

class QwiicAS7265x(object):
    def __init__(self, address=None, i2c_bus=None):
        if address in self.available_addresses:
            self.address = address
        else:
            self.address = self.available_addresses[0]

        # Auto-detect I2C bus if not specified
        if i2c_bus is None:
            i2c_bus = self.detect_i2c_bus()
        
        self._i2c = smbus2.SMBus(i2c_bus)
        self._maxWaitTime = int(255 * 2.8 * 1.5)
        print(f"Using I2C bus: {i2c_bus}")

    def detect_i2c_bus(self):
        """Auto-detect available I2C bus on Jetson"""
        # Common Jetson I2C buses to try
        possible_buses = [1, 0, 7, 8, 6, 2]
        
        for bus in possible_buses:
            try:
                # Check if bus exists and device is present
                temp_bus = smbus2.SMBus(bus)
                temp_bus.read_byte(self.address)
                temp_bus.close()
                print(f"Found device on I2C bus {bus}")
                return bus
            except (FileNotFoundError, OSError, IOError):
                try:
                    temp_bus.close()
                except:
                    pass
                continue
        
        # Fallback - try to find any available bus
        try:
            # Check /dev for i2c devices
            for i in range(0, 10):
                if os.path.exists(f"/dev/i2c-{i}"):
                    print(f"Trying fallback bus: {i}")
                    return i
        except:
            pass
            
        print("Warning: Using default I2C bus 1")
        return 1


    def begin(self):
        if not self.is_connected():
            return False

        value = self.virtual_read_register(self.kDevSelectControl)
        if value & (self.kDevSelFirstSlaveMask | value & self.kDevSelSecondSlaveMask) == 0:
            return False
        
        # [Rest of begin() method with time.sleep() instead of utime.sleep_ms()]
        self.set_bulb_current(self.kLedCurrentLimit12_5mA, self.kLedWhite)
        self.set_bulb_current(self.kLedCurrentLimit12_5mA, self.kLedIr)
        self.set_bulb_current(self.kLedCurrentLimit12_5mA, self.kLedUv)

        self.disable_bulb(self.kLedWhite)
        self.disable_bulb(self.kLedIr)
        self.disable_bulb(self.kLedUv)

        self.set_indicator_current(self.kIndicatorCurrentLimit8mA)
        self.enable_indicator()

        self.set_integration_cycles(49)
        self.set_gain(self.kGain64x)
        self.set_measurement_mode(self.kMeasurementMode6ChanOneShot)
        self.enable_interrupt()

        return True

    def take_measurements(self):
        self.set_measurement_mode(self.kMeasurementMode6ChanOneShot)

        timeWaited = 0
        while self.data_available() == False:
            if timeWaited > self._maxWaitTime:
                return
            time.sleep(self.kPollingDelay / 1000.0)
            timeWaited += self.kPollingDelay

    # [All other methods remain the same, just replace time.sleep() calls]
    
    def virtual_read_register(self, virtualAddr):
        status = self._i2c.read_byte_data(self.address, self.kStatusReg)

        if status & self.kRxValid:
            self._i2c.read_byte_data(self.address, self.kReadReg)

        timeWaited = 0
        while timeWaited <= self._maxWaitTime:
            status = self._i2c.read_byte_data(self.address, self.kStatusReg)
            if status & self.kTxValid == 0:
                break
            time.sleep(self.kPollingDelay / 1000.0)
            timeWaited += self.kPollingDelay

        self._i2c.write_byte_data(self.address, self.kWriteReg, virtualAddr)

        timeWaited = 0
        while timeWaited <= self._maxWaitTime:
            status = self._i2c.read_byte_data(self.address, self.kStatusReg)
            if status & self.kRxValid:
                break
            time.sleep(self.kPollingDelay / 1000.0)
            timeWaited += self.kPollingDelay
        
        return self._i2c.read_byte_data(self.address, self.kReadReg)
    
    def virtual_write_register(self, virtualAddr, data):
        timeWaited = 0
        while timeWaited <= self._maxWaitTime:
            status = self._i2c.read_byte_data(self.address, self.kStatusReg)
            if status & self.kTxValid == 0:
                break
            time.sleep(self.kPollingDelay / 1000.0)
            timeWaited += self.kPollingDelay
        
        self._i2c.write_byte_data(self.address, self.kWriteReg, virtualAddr | 0x80)

        timeWaited = 0
        while timeWaited <= self._maxWaitTime:
            status = self._i2c.read_byte_data(self.address, self.kStatusReg)
            if status & self.kTxValid == 0:
                break
            time.sleep(self.kPollingDelay / 1000.0)
            timeWaited += self.kPollingDelay

        self._i2c.write_byte_data(self.address, self.kWriteReg, data)

    # [All the get_calibrated_* methods remain exactly the same]