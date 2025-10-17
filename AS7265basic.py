import sys
import time
from qwiic_as7265x import QwiicAS7265x

def runExample():
    print("\nQwiic Spectral Triad Example - Jetson Orin\n")
    print("Detecting I2C bus and device...")

    # Let it auto-detect the bus
    myAS7265x = QwiicAS7265x()

    if myAS7265x.is_connected() == False:
        print("❌ Device not connected. Please check:")
        print("   - I2C connections")
        print("   - Power (3.3V)")
        print("   - I2C address (should be 0x49)")
        return

    if myAS7265x.begin() == False:
        print("❌ Unable to initialize AS7265x")
        return

    print("✅ AS7265x initialized successfully!")
    print("A,B,C,D,E,F,G,H,R,I,S,J,T,U,V,W,K,L")

    try:
        while True:
            myAS7265x.take_measurements()
            print(f"{myAS7265x.get_calibrated_a()},{myAS7265x.get_calibrated_b()},{myAS7265x.get_calibrated_c()},{myAS7265x.get_calibrated_d()},{myAS7265x.get_calibrated_e()},{myAS7265x.get_calibrated_f()},", end="")
            print(f"{myAS7265x.get_calibrated_g()},{myAS7265x.get_calibrated_h()},{myAS7265x.get_calibrated_r()},{myAS7265x.get_calibrated_i()},{myAS7265x.get_calibrated_s()},{myAS7265x.get_calibrated_j()},", end="")
            print(f"{myAS7265x.get_calibrated_t()},{myAS7265x.get_calibrated_u()},{myAS7265x.get_calibrated_v()},{myAS7265x.get_calibrated_w()},{myAS7265x.get_calibrated_k()},{myAS7265x.get_calibrated_l()}")
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nEnding Example")

if __name__ == '__main__':
    runExample()