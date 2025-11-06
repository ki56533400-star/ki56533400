새롭게 구조화된 자동차 제어 코드에서 모든 주석을 제거했습니다.

🏎️ 주석이 제거된 라즈베리 파이 자동차 제어 코드
Python

import threading
import serial
import time
import RPi.GPIO as GPIO

class PinConfig:
    PWMA = 18
    AIN1 = 22
    AIN2 = 27
    PWMB = 23
    BIN1 = 24
    BIN2 = 25
    SERIAL_PORT = "/dev/ttyS0"
    BAUD_RATE = 9600

class CarController:
    
    def __init__(self, pins=PinConfig):
        self.pins = pins
        self._setup_gpio()
        self._init_pwm()

    def _setup_gpio(self):
        GPIO.setwarnings(False)
        GPIO.setmode(GPIO.BCM)
        
        GPIO.setup(self.pins.AIN1, GPIO.OUT)
        GPIO.setup(self.pins.AIN2, GPIO.OUT)
        GPIO.setup(self.pins.PWMA, GPIO.OUT)
        GPIO.setup(self.pins.BIN1, GPIO.OUT)
        GPIO.setup(self.pins.BIN2, GPIO.OUT)
        GPIO.setup(self.pins.PWMB, GPIO.OUT)

    def _init_pwm(self):
        self.L_Motor = GPIO.PWM(self.pins.PWMA, 100)
        self.R_Motor = GPIO.PWM(self.pins.PWMB, 100)
        self.L_Motor.start(0)
        self.R_Motor.start(0)

    def set_L_motor(self, speed):
        if speed > 0:
            GPIO.output(self.pins.AIN1, GPIO.LOW)
            GPIO.output(self.pins.AIN2, GPIO.HIGH)
            self.L_Motor.ChangeDutyCycle(speed)
        elif speed < 0:
            GPIO.output(self.pins.AIN1, GPIO.HIGH)
            GPIO.output(self.pins.AIN2, GPIO.LOW)
            self.L_Motor.ChangeDutyCycle(abs(speed))
        else:
            GPIO.output(self.pins.AIN1, GPIO.LOW)
            GPIO.output(self.pins.AIN2, GPIO.LOW)
            self.L_Motor.ChangeDutyCycle(0)

    def set_R_motor(self, speed):
        if speed > 0:
            GPIO.output(self.pins.BIN1, GPIO.LOW)
            GPIO.output(self.pins.BIN2, GPIO.HIGH)
            self.R_Motor.ChangeDutyCycle(speed)
        elif speed < 0:
            GPIO.output(self.pins.BIN1, GPIO.HIGH)
            GPIO.output(self.pins.BIN2, GPIO.LOW)
            self.R_Motor.ChangeDutyCycle(abs(speed))
        else:
            GPIO.output(self.pins.BIN1, GPIO.LOW)
            GPIO.output(self.pins.BIN2, GPIO.LOW)
            self.R_Motor.ChangeDutyCycle(0)

    def forward(self, speed=100):
        self.set_L_motor(speed)
        self.set_R_motor(-speed)
        print(f"Moving Forward at {speed}")

    def backward(self, speed=100):
        self.set_L_motor(-speed)
        self.set_R_motor(speed)
        print(f"Moving Backward at {speed}")

    def turn_left(self, speed=50):
        self.set_L_motor(-speed)
        self.set_R_motor(-speed)
        print(f"Turning Left at {speed}")

    def turn_right(self, speed=50):
        self.set_L_motor(speed)
        self.set_R_motor(speed)
        print(f"Turning Right at {speed}")

    def stop(self):
        self.set_L_motor(0)
        self.set_R_motor(0)
        print("Stopping Car!")
        
    def cleanup(self):
        self.L_Motor.stop()
        self.R_Motor.stop()
        GPIO.cleanup()

class BluetoothReceiver:
    
    def __init__(self, port, baudrate):
        self.serial = serial.Serial(port, baudrate=baudrate, timeout=1.0)
        self.data = ""
        self.thread = threading.Thread(target=self._serial_thread)
        self.thread.daemon = True
    
    def start(self):
        self.thread.start()
        print(f"Bluetooth Receiver started on {self.serial.port}...")

    def _serial_thread(self):
        while True:
            try:
                raw_data = self.serial.readline()
                if raw_data:
                    decoded_data = raw_data.decode().strip()
                    if decoded_data:
                        self.data = decoded_data
            except serial.SerialException as e:
                print(f"Serial Error: {e}")
                time.sleep(1)
            except Exception as e:
                print(f"An unexpected error occurred: {e}")
                break

    def get_and_clear_data(self):
        current_data = self.data
        self.data = ""
        return current_data

    def close(self):
        self.serial.close()
        print("Bluetooth Receiver closed.")

def main():
    controller = CarController()
    receiver = BluetoothReceiver(PinConfig.SERIAL_PORT, PinConfig.BAUD_RATE)
    
    receiver.start()
    
    try:
        while True:
            command = receiver.get_and_clear_data()
            
            if "go" in command:
                controller.forward()
            elif "back" in command:
                controller.backward()
            elif "left" in command:
                controller.turn_left()
            elif "right" in command:
                controller.turn_right()
            elif "stop" in command:
                controller.stop()
                
            time.sleep(0.05)

    except KeyboardInterrupt:
        print("\nProgram interrupted by user.")
    finally:
        controller.stop()
        receiver.close()
        controller.cleanup()
        print("System cleanup complete.")

if __name__ == '__main__':
    main()